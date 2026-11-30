---
id: ch10-l04
title: 自動發地址：DHCP 與 DORA 四步驟
days: [39]
videos: [hzkleGAC2_Y]
exam: [4.3, 4.6]
xp: 10
---

# 自動發地址：DHCP 與 DORA

## 故事鉤子

叮！新來的 30 位實習生同事同時開機，每人都要手動輸入 IP、遮罩、閘道、DNS，光是第 17 號同事就打錯了三次。Rooty 嘆氣：「封包城不是這樣運作的。去，讓每個人開機就自動拿到身分證。」

## 比喻

叮！**DHCP（Dynamic Host Configuration Protocol，動態主機設定協定）** 就像旅館櫃台：

- 旅客（PC）一進大廳先喊：「**有人在嗎？我需要房間！**」（Discover）
- 櫃台說：「**有，305 房給你，含早餐。**」（Offer）
- 旅客說：「**好，我就要 305！**」（Request）
- 櫃台說：「**成交，退房時間是明天中午。**」（Ack）

旅客住的是「**租約（lease）**」，不是買斷。時間到要續約，或退房（release）把房間還給櫃台。

比喻在此為止：真實網路可能有**多台** DHCP server，每台都會回一個 Offer，所以 Request 還必須廣播並指明「我選的是哪一台」；旅館只有一個櫃台，就不會有這個問題。

## 正式說明

### DHCP 能給什麼？

不只 IP 位址！一次給齊：**IP 位址、子網路遮罩、預設閘道（default gateway）、DNS server**，以及租約時間等。

- 通常**終端裝置**（PC、手機）用 DHCP；路由器、伺服器因為需要固定位址，通常手動設定。
- 家用網路：路由器自己當 DHCP server；企業：通常是專用的 Windows/Linux server。
- 租約有時限是為了回收位址：咖啡廳 Wi-Fi 若租約永久，客人走了位址也不會還，很快就發完了。
- 租約到期前，client 會自動續約。

### DORA 四步驟

```
 PC (client)                                   DHCP Server
     |  1. DHCP Discover   (broadcast)  ------>   |
     |  <------   2. DHCP Offer  (unicast 或 broadcast)
     |  3. DHCP Request    (broadcast)  ------>   |
     |  <------   4. DHCP Ack    (unicast 或 broadcast)
     |   (到這裡 client 才真正把 IP 設到介面上)
```

| 訊息 | 方向 | 傳送方式 | 重點 |
|---|---|---|---|
| **D**iscover | client -> server | **一定 broadcast** | 來源 IP `0.0.0.0`，目的 `255.255.255.255`：「有 DHCP server 嗎？」 |
| **O**ffer | server -> client | broadcast **或** unicast | 提供一個位址與其他參數 |
| **R**equest | client -> server | **一定 broadcast** | 「我要接受 X 的 offer」。**用 broadcast 是因為網路上可能有多台 server**，要讓沒被選中的 server 也知道，並用 option 54 指明選的是哪一台 |
| **A**ck | server -> client | broadcast **或** unicast | 確認，client 這時才設定 IP |
| Release | client -> server | unicast | 提前歸還位址（Windows：`ipconfig /release`） |

- Offer/Ack 要 unicast 還 broadcast，取決於 client 送出的 **broadcast flag**（有些 client 在 IP 還沒設好前收不了 unicast）。
- **UDP port：server 67、client 68。** 這與 DNS 不同：DNS 只有 server 固定埠，client 用隨機埠；DHCP 兩邊都固定。
- Client 通常接受**第一個**收到的 Offer。
- 如果找不到 DHCP server，Windows 會自己用 `169.254.x.x`（APIPA 自動私有位址）；看到這種位址，通常代表 DHCP 失敗（找不到 server）。

### DHCP Relay（中繼）

**Broadcast 不會跨過路由器。** 如果 DHCP server 集中放在機房，其他子網的 client 的 Discover 到不了它。解法：在 client 所在子網的路由器設 **DHCP relay agent**，它會把 client 的廣播改成**單播**轉給遠端 server：

```
PC1 --(Discover 廣播)--> R1 --(單播)--> SRV1 (192.168.20.10)
PC1 <--(Offer)--------- R1 <--(單播)--- SRV1
```

R1 轉發時，會把來源改成自己面向 client 那個介面的 IP；server 就是看這個位址（稱 giaddr）決定要從**哪個 pool** 發位址。

## 指令與輸出（Windows 端）

```
C:\> ipconfig /release
C:\> ipconfig /renew        <-- 這會送出 DHCP Discover
C:\> ipconfig /all          <-- 看 DHCP Enabled、租約取得與到期時間、DHCP server、DNS
```

## 考試會怎麼考

1. **順序**：Discover -> Offer -> Request -> Ack（DORA）。
2. **哪個訊息一定廣播？** Discover 與 Request。**陷阱：很多人以為 Request 是 unicast。**
3. **哪個可以 unicast？** Offer、Ack、Release。
4. **Port**：server UDP 67、client UDP 68。
5. **何時需要 relay？** 路由器**不是** DHCP server、本地子網有 DHCP client、且本地**沒有**其他 DHCP server。
6. `ipconfig /renew` 會觸發 Discover；`/release` 發的是 Release 訊息。
7. **看 Bootp flags 判斷 Offer 去向**：flag 為 unicast（0000）時 server 以 unicast 回；flag 設為 broadcast 時，Offer 的目的 IP 是 `255.255.255.255`。

## Exam Keywords

| English term | 中文 | 一句英文定義（考試措辭）|
|---|---|---|
| DHCP（Dynamic Host Configuration Protocol） | 動態主機設定協定 | Automatically assigns an IP address, subnet mask, default gateway, and DNS server to clients. |
| DORA | Discover、Offer、Request、Ack | The four-message exchange a client uses to lease an address from a DHCP server. |
| DHCP Discover | 探索訊息 | A broadcast from the client (source 0.0.0.0, destination 255.255.255.255) looking for DHCP servers. |
| DHCP Request | 請求訊息 | A broadcast from the client that accepts one server's offer; option 54 identifies the chosen server. |
| lease | 租約 | The length of time a client may use an assigned IP address before it must renew or release it. |
| UDP 67 / UDP 68 | DHCP 埠號 | The DHCP server listens on UDP port 67 and the client uses UDP port 68. |
| broadcast flag | 廣播旗標 | A field in the client's message that tells the server to send the Offer and Ack as broadcast instead of unicast. |
| DHCP relay agent | DHCP 中繼代理 | A router that forwards clients' broadcast DHCP messages to a remote DHCP server as unicast. |
| APIPA（169.254.0.0/16） | 自動私有位址 | The self-assigned address a client uses when no DHCP server responds. |

## 記憶口訣

- **DORA 探險家**：Discover、Offer、Request、Ack。
- 「**廣播的是想問、想要的人（D、R）；回答的看心情（O、A）**」。
- **server 先上場所以數字小（67），client 跟在後面（68）。**

## Check-in

**Q1.** 下列哪些 DHCP 訊息「一定」是 broadcast？（選兩個）
A. Discover　B. Offer　C. Request　D. Ack　E. Release

**Q2.** DHCP server 與 client 使用的 UDP port 分別是多少？

**Q3.** PC 開機後拿到 `169.254.37.8` 的位址，最可能代表什麼？

<!-- AI-ONLY -->
**Q1 答案：A、C。** Discover 與 Request 一定廣播；Offer/Ack 取決於 client 的 broadcast flag；Release 是 unicast。

**Q2 答案：server 為 UDP 67、client 為 UDP 68。**

**Q3 答案：** 找不到 DHCP server，PC 使用 APIPA 自動私有位址。可檢查 DHCP server 是否運作、是否需要 relay、網線/VLAN 是否正確。

**答錯引導：** Q1 若選 B/D，問「這時候 PC 已經有 IP 了嗎？server 要把訊息送到哪？」引導他理解 broadcast flag。
<!-- /AI-ONLY -->
