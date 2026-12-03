---
id: ch11-l08
title: DAI 概念：ARP 中毒與驗證 ARP 訊息
days: [51]
videos: [HwbTKaIvL6s]
exam: [5.7]
xp: 10
---

# DAI 概念：ARP 中毒與驗證 ARP 訊息

## 故事鉤子

DHCP 櫃檯被你守住了，Hex 轉進下一個戰場：他在區域網路裡大喊「我就是閘道 192.168.10.1！」，所有 PC 都信了，把往外的流量乖乖交給他。Rooty 看著 ARP 表，臉色一沉：「ARP 這個協定，天生就是個『誰喊就信誰』的老實人。」

## 比喻

叮！ARP 像教室裡的點名：「誰是 10.1？」「我是！我的座位在這！」。老實的學生（PC）會把座位表（ARP table）記下來，而且就算沒人點名，只要有人突然大喊「我是班長！」（gratuitous ARP），大家也會更新座位表。DAI 是風紀股長，手上有一份「正式座位名冊」（DHCP snooping binding table），看到喊話的人跟名冊對不上，就把他的紙條沒收。比喻在此為止：真實裝置收到 GARP 後是否更新 ARP 表依作業系統實作而異，DAI 檢查的是 ARP 欄位對照 binding table，不是認臉。

## 正式說明

**ARP 回顧**：ARP（Address Resolution Protocol）用已知的 IP 查對方的 MAC。流程是廣播的 ARP request，加上單播的 ARP reply。ARP 訊息直接放在 Ethernet frame 裡，**沒有 IP 標頭**，它的欄位有：**sender MAC / sender IP / target MAC / target IP**。

**Gratuitous ARP（GARP，免費 ARP）**：沒有人問、自己主動送出的 ARP reply，目的地是廣播 MAC（全 F）。其他裝置收到就可能更新 ARP 表（是否更新依作業系統實作而異）。有些裝置在介面啟用或位址變更時會自動送。

**ARP poisoning／spoofing（ARP 中毒）**：攻擊者用偽造的 GARP（或搶答 reply），宣稱「閘道的 IP＝我的 MAC」。其他裝置更新 ARP 表後，往外的流量就先送給攻擊者，攻擊者可偷看、竄改再轉給真閘道，成為 **MITM（中間人）**。受害者通常毫無感覺。注意：閘道自己不會被改，因為那是它自己的 IP。

**DAI（Dynamic ARP Inspection，動態 ARP 檢查）**：
- 只過濾 **ARP 訊息**，其他流量不受影響。
- 與 DHCP snooping 一樣：所有介面**預設 untrusted**，要手動指定 trusted；連到交換器、路由器的介面通常設 trusted，連終端主機的介面保持 untrusted。
- **Trusted 口收到的 ARP 不檢查**，直接轉送。
- **Untrusted 口收到的 ARP**：檢查訊息裡的 **sender MAC + sender IP** 是否在 **DHCP snooping binding table** 中有對應條目。有 → 轉送；沒有 → **丟棄**。
- 沒有使用 DHCP 的主機（靜態 IP）在 binding table 沒有條目，ARP 會被丟掉，要用 **ARP ACL**（手動的 IP ↔ MAC 對照）放行。
- 支援 **rate limiting**：因為 ARP 與 DHCP snooping 都要耗用交換器 CPU，攻擊者灌 ARP 就算被擋也會讓 CPU 變慢；超速就把介面 err-disabled。

**重要觀念：DAI 依賴 DHCP snooping 的 binding table。** 所以兩者要一起規劃：先有 DHCP snooping，DAI 才有名冊可查。

## 考試會怎麼考

1. **DAI 檢查什麼**：untrusted 口的 ARP，用 sender MAC/IP 對照 DHCP snooping binding table（或 ARP ACL）。
2. **預設**：所有口 untrusted；Trusted 口不檢查。
3. 陷阱：ARP 訊息裡**沒有 IP 標頭**，所謂 source/destination IP 指的是 ARP 欄位 sender/target IP。
4. 靜態 IP 的伺服器放在 DAI 保護的 VLAN，卻沒有 binding 條目 → ARP 被丟 → 要 ARP ACL。
5. ARP 中毒的結果是 **MITM**，破壞 C 和 I。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| ARP (Address Resolution Protocol) | 位址解析協定 | Used to learn the MAC address of a device with a known IP address (request, then reply). |
| Gratuitous ARP | 免費 ARP | An ARP reply sent without receiving a request, to the broadcast MAC address. |
| ARP poisoning | ARP 中毒 | An attacker manipulates targets' ARP tables so traffic is sent to the attacker (MITM). |
| Dynamic ARP Inspection (DAI) | 動態 ARP 檢查 | A switch security feature that filters ARP messages received on untrusted ports. |
| Trusted / untrusted port (DAI) | DAI 信任／不信任介面 | All ports are untrusted by default; ARP messages on trusted ports are not inspected. |
| Sender MAC / sender IP | ARP 傳送端欄位 | ARP fields that DAI checks against the DHCP snooping binding table. |
| DHCP snooping binding table | 綁定表 | The database DAI uses to decide whether an ARP message is valid. |
| ARP ACL | ARP 存取清單 | A manual IP-to-MAC mapping DAI can check, for hosts that do not use DHCP. |
| ARP rate limiting | ARP 限速 | Err-disables an interface if ARP messages are received faster than the configured rate; protects the switch CPU. |
| Man-in-the-middle (MITM) | 中間人攻擊 | The attack that ARP poisoning enables; it compromises confidentiality and integrity. |

## 記憶口訣

「**喊話要對名冊**」：ARP 的 sender MAC/IP 要在 binding table 找得到。
DAI 與 DHCP snooping 是連體嬰：**snooping 建名冊，DAI 查名冊**。

## Check-in

**Q1.** When Dynamic ARP Inspection (DAI) is enabled on a VLAN, which switch interfaces are **trusted** by default?
A. All trunk interfaces
B. All interfaces connected to routers
C. None — all interfaces are untrusted by default
D. All interfaces with PortFast enabled

**Q2.** A server with a **static IP address** is connected to an untrusted port in a VLAN protected by DAI, and its ARP packets are being dropped. What is the best solution?
A. Disable DHCP snooping globally
B. Configure an ARP ACL mapping the server's IP and MAC address and apply it to the VLAN with `ip arp inspection filter` (or assign a DHCP reservation)
C. Change the server's subnet mask to `/32`
D. Enable `switchport port-security violation protect`

**Q3.** What database does DAI use by default to validate the sender MAC and sender IP of ARP packets arriving on untrusted ports?
A. The STP topology table
B. The DHCP snooping binding table (plus any configured ARP ACLs)
C. The OSPF link-state database
D. The local username table

<!-- AI-ONLY -->
**Q1 答案：C。** 中文大意：VLAN 啟用 DAI 時預設哪些介面是 trusted？沒有；預設全部介面皆為 untrusted，必須在連往交換器／路由器的上行口手動設 `ip arp inspection trust`。
**Q2 答案：B。** 中文大意：靜態 IP 伺服器在 DAI 保護的 VLAN 裡 ARP 被丟，最佳解法是什麼？因為靜態主機不在 DHCP snooping binding table 中，應建立 **ARP ACL** 並以 `ip arp inspection filter` 套用到該 VLAN（或改用 DHCP reservation 讓它進入 binding table）。
**Q3 答案：B。** 中文大意：DAI 預設拿哪張資料庫比對 untrusted 口收到的 ARP？拿 **DHCP snooping binding table**（以及管理者手動套用的 ARP ACL）比對 ARP 的 sender MAC 與 sender IP。
<!-- /AI-ONLY -->

## 來源

- CCNA 200-301 v1.1 考綱 5.7（Configure Layer 2 security features: dynamic ARP inspection）— https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）
- Cisco Dynamic ARP Inspection 運作原理（untrusted 預設、sender MAC/IP 比對 DHCP snooping binding table、ARP ACL、rate limiting）— https://www.cisco.com/ （經 WebSearch 摘要確認，原文未直接開啟）。
