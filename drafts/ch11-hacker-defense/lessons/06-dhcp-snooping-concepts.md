---
id: ch11-l06
title: DHCP Snooping 概念：信任口與不信任口
days: [50]
videos: [qYYeg2kz1yE]
exam: [5.7]
xp: 10
---

# DHCP Snooping 概念：信任口與不信任口

## 故事鉤子

隔天，Hex 換招了。員工 PC 一開機，拿到的「預設閘道」竟然是一個陌生的位址，所有上網流量都先繞去一個不認識的人手上。Switchy 倒抽一口氣：「有人在城裡開了一間冒牌的 DHCP 櫃檯！」Rooty：「交換器要學會分辨：哪一扇門後面才可以有 DHCP 伺服器。」

## 比喻

叮！DHCP snooping 像大樓的「櫃檯驗證」。住戶（PC）只能「提問」（Discover、Request），不能「發放鑰匙」（Offer、ACK）。如果有人在住戶樓層擺了一張桌子假裝發鑰匙，保全（交換器）會當場把他的單據沒收。只有通往管理處的走廊（trusted port）才允許發鑰匙。比喻在此為止：交換器看的是介面的 trust 設定與 DHCP 訊息類型，不是認人。

## 正式說明

**DHCP snooping** 是交換器功能，**只過濾 DHCP 訊息**，其他流量不受影響，用來防禦利用 DHCP 的攻擊。

**Trusted / Untrusted：**
- 所有介面**預設都是 untrusted**，要自己指定哪些是 trusted。
- **Uplink**（朝向網路設備、DHCP 伺服器或 relay agent 的上行介面）→ **trusted**，訊息不檢查，正常轉送。
- **Downlink**（朝向終端使用者的介面）→ **untrusted**，因為管理者無法控制使用者的裝置。

**兩種 DHCP 攻擊：**
1. **DHCP exhaustion／starvation（耗盡）**：攻擊者用偽造 MAC 大量送 Discover，把伺服器位址池吃光，其他人拿不到 IP（DoS）。
2. **DHCP poisoning（中毒）／spurious DHCP server（冒牌伺服器）**：攻擊者自己跑 DHCP 伺服器，搶先回 Offer，讓用戶端把**攻擊者當成預設閘道**，變成中間人（MITM）。若合法伺服器在遠端網路（透過 relay），冒牌者在本地，Offer 幾乎一定搶先到達。

**DHCP 訊息誰發的：**

| 伺服器送出 | 用戶端送出 |
|---|---|
| OFFER、ACK、NAK | DISCOVER、REQUEST、RELEASE、DECLINE |

（NAK 與 ACK 相反，用來拒絕用戶端的 REQUEST；DECLINE 是用戶端告訴伺服器「這個位址我不能用」，依 RFC 2131 例如位址已被使用。逐字稿的說法較簡化。）

**DHCP snooping 的判斷流程：**
1. 在 **trusted** 介面收到 → 直接轉送，不檢查。
2. 在 **untrusted** 介面收到 →
   - 是**伺服器訊息**（OFFER / ACK / NAK）→ **直接丟棄**。
   - 是 **DISCOVER / REQUEST** → 檢查 **frame 的來源 MAC** 是否等於 DHCP 訊息內的 **CHADDR（Client Hardware Address，用戶端硬體位址）** 欄位；相符才轉送。
   - 是 **RELEASE / DECLINE** → 檢查封包的**來源 IP 與收到的介面**是否符合 **binding table** 的紀錄；相符才轉送。

> 為什麼需要 CHADDR？當 DHCP 伺服器在遠端、經過 relay 轉送時，伺服器看到的 frame 來源 MAC 已經不是用戶端的，所以訊息裡要另外帶用戶端的 MAC。

**DHCP snooping binding table（綁定表）**：用戶端成功取得租約後，交換器新增一筆紀錄：MAC、IP、租約時間、VLAN、介面。**它不含預設閘道。** 後面 DAI 就靠這張表。

## 考試會怎麼考

1. **Untrusted 口收到 OFFER/ACK/NAK 一律丟棄**（常出「選三個」）。
2. DISCOVER 檢查的是「來源 MAC 與 CHADDR」；陷阱：攻擊者可同時偽造兩者，所以光靠這項擋不住耗盡，要靠 rate limit（下一課）。
3. 預設所有介面 untrusted；通往 DHCP 伺服器／relay 的方向要設 trusted。
4. Binding table 欄位：MAC、IP、lease、type、VLAN、interface，**沒有 default gateway**。
5. Snooping 只管 DHCP 訊息，不影響其他流量；trusted 口的訊息不會被丟棄。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| DHCP snooping | DHCP 窺探 | A switch security feature that filters DHCP messages received on untrusted ports. |
| Trusted port | 信任介面 | A port on which DHCP messages are forwarded without inspection; typically an uplink toward the DHCP server. |
| Untrusted port | 不信任介面 | A port on which DHCP messages are inspected; the default state of every port. |
| DHCP snooping binding table | 綁定表 | Stores the MAC address, IP address, lease time, VLAN and interface of clients that leased an address; it does not include the default gateway. |
| DHCP starvation (exhaustion) | DHCP 耗盡攻擊 | Flooding DISCOVER messages with spoofed MAC addresses to use up the DHCP pool. |
| DHCP poisoning (spurious DHCP server) | DHCP 中毒／冒牌伺服器 | An illegitimate DHCP server that hands out its own address as the default gateway to perform a MITM attack. |
| CHADDR | 用戶端硬體位址欄位 | Client hardware address: a field inside the DHCP message that identifies the client's MAC address. |
| DHCP server messages | 伺服器訊息 | OFFER, ACK and NAK; always discarded when received on an untrusted port. |
| DHCP client messages | 用戶端訊息 | DISCOVER, REQUEST, RELEASE and DECLINE; inspected when received on an untrusted port. |

## 記憶口訣

「**上行信、下行不信；伺服器訊息只能從信任口來**」。
**S**erver 說的（**O**ffer / **A**CK / **N**AK）→ Snooping 在 untrusted 看到就 **S**crap。

## Check-in

**Q1.** 在 untrusted 介面收到 DHCP OFFER，交換器怎麼處理？

**Q2.** 交換器預設有幾個 trusted 介面？

**Q3.** 冒牌 DHCP 伺服器最終想達成什麼效果（至少說一個）？

<!-- AI-ONLY -->
**Q1**：直接丟棄（不做進一步檢查），因為 OFFER 是伺服器訊息。
**Q2**：0 個，所有介面預設 untrusted。
**Q3**：讓用戶端把攻擊者當成預設閘道（或 DNS），形成 MITM，可偷看／竄改流量。（耗盡攻擊則是 DoS。）
<!-- /AI-ONLY -->

## 來源

- https://www.rfc-editor.org/rfc/rfc2131
