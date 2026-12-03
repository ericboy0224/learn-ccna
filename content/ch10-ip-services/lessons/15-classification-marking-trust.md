---
id: ch10-l15
title: 分類與標記：Voice VLAN、CoS、IP Precedence、DSCP 與信任邊界
days: [46, 47]
videos: [kGX76QNIjsE, 4vurfhVjcMM]
exam: [4.7]
xp: 10
---

# 分類與標記：Voice VLAN、CoS、IP Precedence、DSCP 與信任邊界

╔═ 第 10 章 · IP 服務中心 ═╗

## 故事鉤子

Rooty 說：「要讓語音插隊，路由器得先知道『哪些封包是語音』。」他拿起一張貼滿標籤的包裹：「快遞員不會一個個拆包裹看內容，他看的是**標籤**。」你問：「那誰負責貼標籤？」他挑眉：「問得好。這也是下一個大問題：**誰的標籤可以信？**」

## 比喻

叮！Switchy 說：這一課像「機場行李條」。**分類（classification）**是行李員看包裹決定「這是頭等艙」；**標記（marking）**是在行李貼上顏色標籤；沿路的每個工作人員只看標籤、不再重新鑑定。**信任邊界（trust boundary）**則像安檢口：在口子之外有人自己貼了「VIP」標籤，你可不能照單全收。

> 比喻在此為止：行李條貼在實體包裹上一路都在；但 CoS 在 802.1Q 標籤裡，離開 trunk／電話埠就不見了，DSCP 雖在 IP 標頭，途中任何一跳（例如 ISP）也可能依政策改寫。標記本身只是「請求」，不會自動帶來優先待遇。

> 小鉤子：如果每個員工都自己在電腦上把封包標成最高優先級，會怎麼樣？

## 正式說明

### 1. 先讓電話走自己的 VLAN：Voice VLAN

建議把**語音**與**資料**放在不同 VLAN，這樣 QoS 才容易針對語音封包。一個交換器埠可以同時有：

- **Data VLAN**（`switchport access vlan 10`）：PC 的流量，**不加標籤（untagged）**。
- **Voice VLAN**（`switchport voice vlan 20`）：IP 電話的流量，**加 802.1Q 標籤**。

交換器用 **CDP**（Cisco 電話；其他廠牌用 LLDP-MED）告訴電話：「你要把自己的封包貼 VLAN 20 的標籤。」所以這個埠雖然同時處理兩個 VLAN，它**仍然是 access port**，不是 trunk。

### 2. Layer 2 的標記：CoS / PCP

802.1Q 標籤裡有一個 3 bit 的欄位：**PCP（Priority Code Point）**，也叫 **CoS（Class of Service）**，由 IEEE 802.1p 定義。3 bit → 0–7 共 8 個值。

| CoS | 用途 |
|---|---|
| **0** | **Best effort**（預設，一般資料，不保證） |
| 1 / 2 | 1＝Background（比 0 還低）、2＝Excellent effort（不用背） |
| **3** | **Critical applications**；IP 電話的**呼叫信令**（要撥號/掛斷的控制訊息） |
| **4** | **Video**（視訊） |
| **5** | **Voice**（通話本身的音訊封包） |
| 6 / 7 | 6＝Internetwork control、7＝Network control（路由協定等） |

**限制很大：** PCP 只存在於有 802.1Q 標籤的訊框，也就是 **trunk 鏈路**（native VLAN 的流量不帶標籤，所以也沒有 PCP），或 **access 埠 + voice VLAN** 的電話。路由器之間的 Layer 3 連線、通往 Internet 的鏈路，**都沒有 802.1Q 標籤，所以無法用 CoS 分類**。

### 3. Layer 3 的標記：IP Precedence → DSCP

IPv4 標頭有一個 **ToS（Type of Service）位元組**（IPv6 叫 **Traffic Class**）。

```
舊用法：  [ IPP 3 bit ][ 其他 5 bit（幾乎沒用） ]
新用法：  [   DSCP 6 bit   ][ ECN 2 bit ]
```

- **IPP（IP Precedence）**：舊制，3 bit，0–7；5＝語音、4＝視訊、3＝語音信令、6/7＝網路控制、0＝best effort。
- **DSCP（Differentiated Services Code Point，區分服務代碼點）**：新制，**6 bit，0–63**，由 RFC 2474 定義。
- **ECN（Explicit Congestion Notification）**：剩下 2 bit，用來通知壅塞。

DSCP 有四組標準值，**這是 4.7 的重點**：

| 名稱 | 全名 | 值 | 用途 |
|---|---|---|---|
| **DF** | Default Forwarding | **0**（000000） | Best effort，一般資料 |
| **EF** | Expedited Forwarding | **46**（101110） | **語音**：低遺失、低延遲、低 jitter |
| **AF** | Assured Forwarding | 12 個值（見下） | 4 個等級 × 3 個丟棄優先度 |
| **CS** | Class Selector | 8 個值：**8 × n** | 與舊 IPP 相容 |

**AF 怎麼讀？** `AFxy`：**x＝等級（class，1–4，越大越好）**，**y＝丟棄優先度（drop precedence，1–3，越大越先被丟）**。

DSCP 6 bit 的結構：`[ x(3 bit) ][ y(2 bit) ][ 0 ]`，所以：

> **DSCP 值 = 8x + 2y**

| | y=1（低丟棄） | y=2（中） | y=3（高丟棄） |
|---|---|---|---|
| x=1 | AF11 = 10 | AF12 = 12 | AF13 = 14 |
| x=2 | AF21 = 18 | AF22 = 20 | AF23 = 22 |
| x=3 | AF31 = 26 | AF32 = 28 | AF33 = 30 |
| x=4 | AF41 = 34 | AF42 = 36 | AF43 = 38 |

- **最好的 AF 是 AF41**（最高等級 + 最低丟棄）；**最差的是 AF13**。
- 沒有 AF5x、AF6x；EF 與 CS 是另外兩組。
- **CS**：CS0=0、CS1=8、CS2=16、CS3=24、CS4=32、CS5=40、CS6=48、CS7=56（CS0 就是 DF）。

常見建議（**RFC 4594**）：語音＝**EF（46）**、互動視訊（multimedia conferencing）＝**AF4x**、串流視訊＝**AF3x**、高優先資料（low-latency data）＝**AF2x**、一般資料＝**DF（0）**、網路控制＝**CS6（48）**。補充細節：呼叫信令（Call Signaling）在 **RFC 4594** 建議標記為 **CS5（40）**，但 **Cisco Enterprise QoS SRND** 與傳統 Cisco 企業設計常將 Call Signaling 標記為 **CS3（24）**——兩者都是常見考點或實務寫法，認得差異即可。**真正用什麼值，由設計 QoS 的工程師決定**，這些只是業界慣例。

> 與 ToS 位元組的換算：ToS 位元組 = DSCP 左移 2 bit（× 4，ECN 為 0 時）。EF＝46×4＝**184（0xB8）**；AF41＝34×4＝136（0x88）。抓封包時 Wireshark 看到 `0xb8` 就是 EF。

### 4. 信任邊界（Trust Boundary）

**信任邊界**：從這個點開始，設備才**相信**收到封包上的標記；邊界外的標記不可信，會被**改寫**成政策規定的值。

- **信任** = 照原標記轉送，不改。
- **不信任** = 依設定的政策重寫標記（例如一律改成 DF／CoS 0）。

最佳實務：**信任 IP 電話的標記，不信任 PC 的標記。** 把信任邊界「推」到電話：交換器的埠連到電話，信任電話送出的 EF/CoS5；PC 如果自己標 EF 想搶頻寬，交換器會把它改成 DF。（設定是做在交換器的埠上，不是做在電話上。）

## 指令與輸出

**Voice VLAN（Lab：兩台 PC 各接一支 IP 電話，電話接 SW1）：**

```
SW1(config)# interface range g1/0/2 - 3
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# switchport access vlan 10
SW1(config-if-range)# switchport voice vlan 20
SW1(config-if-range)# exit
SW1(config)# interface g1/0/1
SW1(config-if)# switchport trunk encapsulation dot1q
SW1(config-if)# switchport mode trunk
SW1(config-if)# switchport trunk allowed vlan 10,20
```

> `switchport trunk encapsulation dot1q` 只有支援 ISL 的舊款平台才需要（新款會報錯，可略過）。其餘 R1 的 router-on-a-stick 子介面（`encapsulation dot1q 10`／`20`）在 VLAN 章節已經學過，電話的撥號設定不在 CCNA 範圍。

驗證：**它是 access 埠，不是 trunk**：

```
SW1# show interfaces g1/0/2 switchport
Name: Gi1/0/2
Switchport: Enabled
Administrative Mode: static access
Operational Mode: static access
Access Mode VLAN: 10 (DATA)
Voice VLAN: 20 (VOICE)
 
SW1# show interfaces trunk
Port        Mode             Encapsulation  Status        Native vlan
Gi1/0/1     on               802.1q         trunking      1
```

只有 `Gi1/0/1` 出現在 trunk 清單；電話埠沒有。抓封包觀察：**PC 的訊框沒有 802.1Q 標籤，電話的訊框有標籤，VLAN ID 20**（TCI 欄位低 12 bit 是 VLAN ID：十六進位 `0014` ＝ 十進位 20；若電話把語音標成 CoS 5，整個 TCI 會是 `A014`，因為最高 3 bit 是 PCP）。

**信任邊界（舊款 Catalyst 3560/3750 風格；CCNA 不考設定，平台不同指令也不同）：**

```
SW1(config)# mls qos
SW1(config)# interface g1/0/2
SW1(config-if)# mls qos trust device cisco-phone
SW1(config-if)# mls qos trust cos
```

意思：只有偵測到 Cisco 電話時才信任它送來的 CoS；偵測不到（接的是 PC）就不信任。

## 考試會怎麼考

1. **CoS 慣例**：0＝best effort、3＝critical/信令、4＝video、5＝voice。
2. **EF 的位元與值**：`101110`＝46。
3. **AF 換算**：`AF23`＝8×2+2×3＝**22**；看到二進位 `011 100`＝x=3、y=2＝**AF32＝28**。
4. **哪個 AF 最好**：AF41；AF51 / AF61 根本不存在。
5. **Voice VLAN 埠的類型**：`switchport mode access` + `switchport voice vlan` → 仍是 **access 埠**，`show interfaces trunk` 看不到它。
6. **信任邊界**：信任 IP 電話、不信任 PC。
7. 陷阱：**CoS（802.1Q 內的 PCP）≠ QoS**；而且**路由器之間的鏈路沒有 CoS**，只能靠 DSCP。
8. 陷阱：「標成 EF」本身**不會讓封包變快**，還要設定佇列/排程工具（下一堂）才會有優先待遇。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| classification | 分類 | Identifying which traffic class a packet belongs to so it can be treated accordingly. |
| marking | 標記 | Setting a value in a Layer 2 or Layer 3 header field (CoS/PCP, IPP, DSCP) for later classification. |
| voice VLAN | 語音 VLAN | A VLAN configured with switchport voice vlan so that IP phone traffic is tagged while PC traffic stays untagged. |
| PCP / CoS | 優先權代碼點 / 服務類別 | The 3-bit field in the 802.1Q tag (IEEE 802.1p) that carries Layer 2 priority, values 0 to 7. |
| IP Precedence (IPP) | IP 優先權 | The old 3-bit priority field in the ToS byte, values 0 to 7. |
| DSCP | 區分服務代碼點 | The 6-bit field in the IP header (RFC 2474) used for Layer 3 marking, values 0 to 63. |
| EF (Expedited Forwarding) | 加速轉送 | DSCP 46 (101110), used for traffic that needs low loss, low latency and low jitter, usually voice. |
| AF (Assured Forwarding) | 保證轉送 | 12 DSCP values AFxy: x is the class (1 to 4), y is the drop precedence (1 to 3); DSCP = 8x + 2y. |
| CS (Class Selector) | 類別選擇器 | 8 DSCP values (8 x n) that provide backward compatibility with IP Precedence. |
| trust boundary | 信任邊界 | The point in the network where devices stop trusting the received QoS markings and rewrite them by policy. |

## 記憶口訣

- 電話三碼：**0-3-4-5**＝「**一般、信令、視訊、語音**」。
- **EF＝46（二進位 101110，前三位 101＝舊制 IPP 5＝語音）**；DF＝0；CS＝8 的倍數；AF＝**8x+2y**。
- 信任口訣：**「電話可信、PC 不信」**。

## Check-in

**Q1.** A switch port is configured with `switchport mode access`, `switchport access vlan 10`, and `switchport voice vlan 20`. Which statement is true about frames on this port?
- A. Both PC and IP phone frames are sent untagged, and the port operates as a trunk
- B. PC frames are untagged (VLAN 10), IP phone frames carry an 802.1Q tag (VLAN 20), and the port remains an access port
- C. PC frames carry an 802.1Q tag (VLAN 10), and IP phone frames are untagged
- D. The port appears in the output of `show interfaces trunk`

**Q2.** What are the decimal and 6-bit binary DSCP values for `AF32`?
- A. Decimal `26`, binary `011010`
- B. Decimal `28`, binary `011100`
- C. Decimal `30`, binary `011110`
- D. Decimal `34`, binary `100010`

**Q3.** Which QoS marking field can be preserved across Layer 3 routed links between an enterprise router and an ISP, and why?
- A. CoS (PCP), because every Layer 3 WAN link carries an 802.1Q header
- B. DSCP, because it resides in the IP header rather than the Layer 2 802.1Q tag
- C. CoS (PCP), because routers never inspect Layer 3 headers
- D. Neither CoS nor DSCP can cross a router

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：交換器埠設了 `switchport mode access`、`access vlan 10`、`voice vlan 20`，關於此埠訊框與模式的敘述何者正確？
PC 流量不帶標籤（untagged，屬 VLAN 10），IP 電話流量帶 802.1Q 標籤（VLAN 20），且該埠的 Operational Mode 仍是 **static access**，不會出現在 `show interfaces trunk`。

**Q2 答案：B。**
中文大意：`AF32` 的 DSCP 十進位與 6-bit 二進位值為何？
套公式 `8x + 2y`：`8×3 + 2×2 = 28`；二進位為 `x=3 (011)` + `y=2 (10)` + `0` = `011100`。（A 是 AF31=26；C 是 AF33=30；D 是 AF41=34。）

**Q3 答案：B。**
中文大意：哪個 QoS 標記欄位能跨過企業路由器與 ISP 之間的 Layer 3 路由鏈路，原因為何？
**DSCP** 位於 IP 標頭內，跨 Layer 3 鏈路不會像 Layer 2 的 802.1Q 標籤（CoS/PCP）被剝除（雖然沿途 ISP 仍可能依政策重寫）。

**答錯引導：** Q2 若算錯，帶玩家重套 `[ x(3 bit) ][ y(2 bit) ][ 0 ]` 與 `8x + 2y`。
<!-- /AI-ONLY -->

## 來源

- RFC 2474 — Definition of the Differentiated Services Field (DS Field) in the IPv4 and IPv6 Headers：https://datatracker.ietf.org/doc/html/rfc2474
- RFC 2597 — Assured Forwarding PHB Group (AFxy)：https://datatracker.ietf.org/doc/html/rfc2597
- RFC 4594 — Configuration Guidelines for DiffServ Service Classes（Call Signaling = CS5）：https://datatracker.ietf.org/doc/html/rfc4594
- Cisco Enterprise QoS Solution Reference Network Design (SRND) Guide（Call Signaling = CS3）：https://www.cisco.com/c/en/us/td/docs/solutions/Enterprise/WAN_and_MAN/QoS_SRND/QoS-SRND-Book.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 4.7）：https://learningnetwork.cisco.com/s/ccna-exam-topics
