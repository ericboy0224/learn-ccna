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
| **R**equest | client -> server | **初次 DORA 必為 broadcast**（續約 T1 時改為 unicast） | 「我要接受 X 的 offer」。**初次取得 IP 時用 broadcast 是因為網路上可能有多台 server**，要讓沒被選中的 server 也知道，並用 option 54 指明選的是哪一台；拿到租約後，租期過半（**T1 = 50%**）續約時會改用 **unicast** 直接問原 server，若無回應到了 **T2 = 87.5%**（rebinding）才改回 broadcast |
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

R1 轉發時，會在 DHCP 訊息裡的 **giaddr**（Gateway IP Address）欄位填入自己面向 client 那個介面的 IP；server 就是看 giaddr 決定要從**哪個 pool** 發位址，回覆也單播回 giaddr。

## 指令與輸出（Windows 端）

```
C:\> ipconfig /release
C:\> ipconfig /renew        <-- 這會送出 DHCP Discover
C:\> ipconfig /all          <-- 看 DHCP Enabled、租約取得與到期時間、DHCP server、DNS
```

## 考試會怎麼考

1. **順序**：Discover -> Offer -> Request -> Ack（DORA）。
2. **DORA 初次租約中哪兩個訊息必為廣播？** Discover 與初次 Request（注意：若題目特別問到**續約 T1 = 50%**，那時的 Request 是 **unicast**，直到 **T2 = 87.5%** 沒回應才改回 broadcast；但 CCNA 談 DORA 初始流程時，Request 是 broadcast）。
3. **哪個可以 unicast？** Offer、Ack、Release，以及 T1 續約時的 Request。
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

**Q1.** During the initial DHCP DORA exchange, which two messages are always sent as broadcasts by the client? (Choose two.)
- A. DHCP Discover
- B. DHCP Offer
- C. DHCP Request
- D. DHCP Ack
- E. DHCP Release

**Q2.** Which UDP ports are used by the DHCP server and DHCP client, respectively?
- A. Server UDP 68, Client UDP 67
- B. Server UDP 67, Client UDP 68
- C. Server TCP 67, Client TCP 68
- D. Server UDP 53, Client UDP 68

**Q3.** After booting up, a Windows PC displays the IPv4 address `169.254.37.8/16`. What does this most likely indicate?
- A. The PC successfully renewed its DHCP lease at T1
- B. The PC could not reach a DHCP server and self-assigned an APIPA address
- C. The DHCP server assigned a public IPv4 address from a backup pool
- D. The router configured `ip helper-address` twice on the same interface

<!-- AI-ONLY -->
**Q1 答案：A、C。**
中文大意：在初次 DHCP DORA 交換過程中，client 哪兩個訊息一定以廣播送出？（複選兩項）
初次 DORA 時 Discover 與 Request 一定廣播（Request 需用 option 54 通知未被選中的 server）；Offer/Ack 視 broadcast flag 而定；Release 是 unicast。（補充：租約過半 T1 = 50% 續約時的 Request 會改用 unicast。）

**Q2 答案：B。**
中文大意：DHCP server 與 DHCP client 分別使用哪個 UDP port？
DHCP server 監聽 UDP 67，DHCP client 使用 UDP 68。

**Q3 答案：B。**
中文大意：Windows PC 開機後顯示 `169.254.37.8/16`，最可能代表什麼？
`169.254.0.0/16` 是 APIPA（Automatic Private IP Addressing），代表 PC 找不到 DHCP server；應檢查 DHCP server 狀態、是否缺少 relay（`ip helper-address`）、連線或 VLAN 設定。

**答錯引導：** Q1 若選 B/D，問玩家「這時候 PC 已經有 IP 了嗎？server 怎麼決定用 unicast 還是 broadcast？」引導他回想 broadcast flag。
<!-- /AI-ONLY -->

## 來源

- RFC 2131 — Dynamic Host Configuration Protocol：https://datatracker.ietf.org/doc/html/rfc2131
- RFC 3927 — Dynamic Configuration of IPv4 Link-Local Addresses (169.254.0.0/16)：https://datatracker.ietf.org/doc/html/rfc3927
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 4.3, 4.6）：https://learningnetwork.cisco.com/s/ccna-exam-topics
