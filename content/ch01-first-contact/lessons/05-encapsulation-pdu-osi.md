---
id: ch01-l05
title: 打包與拆包：Encapsulation、PDU 與 OSI 七層
days: [3]
videos: [yM-XNq9ADlI, 7nmYoL0t2tU]
exam: [1.1]
xp: 10
---

## 故事鉤子

機房角落有台打包機，Rooty 指著它說：「資料要出門，每一層都要幫它加一個標籤，到了目的地再一層層拆掉。」叮！Switchy 拿著剪刀：「我最喜歡拆禮物了！」

## 比喻

叮！像寄國際包裹：

- 先把禮物裝進盒子（Application 的資料）。
- 貼上「收件人是誰」的標籤（Layer 4 header）。
- 裝進大紙箱並貼「收件住址」（Layer 3 header）。
- 最後綁上「這一趟貨車的運單」（Layer 2 header + trailer）。
- 對方收到後，從最外層往內一層層拆：這就是 **decapsulation**。

> 比喻在此為止：包裹的標籤是人類貼的，網路的 header 是協定規定的欄位（如 port、IP、MAC）；且 Layer 2 的 header 與 trailer 在每一跳都會被拆掉、重做，包裹的外層卻不會。

## 正式說明

**Encapsulation（封裝）**：資料往下走過每一層，每層加上自己的 header。

```
Application   [      Data      ]
Transport     [L4 hdr][ Data ]                      → Segment（TCP）或 Datagram（UDP）
Internet      [L3 hdr][L4 hdr][ Data ]               → Packet
Local Network [L2 hdr][L3 hdr][L4 hdr][ Data ][L2 trailer] → Frame
Physical      010110101…（位元，以電／光／無線電傳出）
```

- Layer 2 除了 header 還有 **trailer**，讓接收方檢查傳輸有無出錯。
- 先送出 L2 header，最後送出 L2 trailer。
- **Decapsulation（解封裝）**：接收方從 Layer 1 收位元，L2 檢查並拿掉 header+trailer，再交 L3、L4，最後把資料交給應用程式。

**PDU（Protocol Data Unit，協定資料單元）名稱**

| 層 | PDU 名稱 | 說明 |
|---|---|---|
| 4 | **Segment**（TCP）／**Datagram**（UDP） | L4 header + 資料 |
| 3 | **Packet** | L3 header + segment/datagram |
| 2 | **Frame** | L2 header + packet + L2 trailer，**真正在線路上跑的是它** |

- **Payload（酬載）**：PDU 裡面被包住的內容，不含該層自己的 header/trailer。例如 frame 的 payload 是 packet。
- 日常會把所有訊息都叫 packet，但嚴格說只有 Layer 3 那一段叫 packet。

**兩種互動**

- **Adjacent-layer interaction（相鄰層互動）**：每層為上一層提供服務、依賴下一層。L4 用 port 把資料交給對的程式；L3 用 IP 送到對的主機；L2 用 MAC 送到下一跳；L1 負責送訊號。
- **Same-layer interaction（同層互動）**：兩台設備的同一層彼此「對話」。Segment 寫著對方的 port，packet 寫著對方的 IP，frame 寫著下一跳的 MAC。

**OSI 七層模型**

| OSI 層 | 名稱 | 對應 TCP/IP 五層 |
|---|---|---|
| 7 | Application | |
| 6 | Presentation | ← 三層合為 TCP/IP 的 Application |
| 5 | Session | |
| 4 | Transport | Transport |
| 3 | Network | Internet |
| 2 | Data Link | Local Network |
| 1 | Physical | Physical |

- **OSI（Open Systems Interconnection）** 是 ISO（International Organization for Standardization）在 1970~80 年代設計的 7 層模型與配套協定，原本想取代 TCP/IP，但太晚、太複雜。**真正在跑的是 TCP/IP**；OSI 留下來當教學參考與「大家共通的講法」。
- 因此你聽到的 **Layer 7＝Application**、**Layer 3＝Network**、**Layer 2＝Data Link** 都是借用 OSI 編號。
- Packet Tracer 的 Simulation mode 展開一個 PDU 會看到 OSI 7 層。STP 這類 L2 訊息只有 L1、L2 有資料；OSPF 有到 L3；PC 的 DHCP 訊息則有到 L7，但 L5、L6 空白，因為它們併入 TCP/IP 的 Application。

## 指令與輸出

這一節用 Packet Tracer 觀察（不是 IOS 指令）：

1. 右下角切到 **Simulation** 模式，按 Play。
2. 點事件清單的任一封包，會跳出 PDU 資訊，分頁 OSI Model 顯示每層內容。
3. 在 PC 桌面的 Command Prompt 輸入：

```
C:\> ipconfig /release
C:\> ipconfig /renew
```

可觸發 DHCP 流量，在 Simulation 裡看到包含 Layer 7 的 PDU。

## 考試會怎麼考

1. **PDU 名稱配對**：L4 TCP＝segment、UDP＝datagram、L3＝packet、L2＝frame。
2. **封裝順序**：從上往下，加 L4 header → L3 header → L2 header＋trailer。
3. **誰有 trailer**：只有 Layer 2 的 frame（有 FCS 供檢錯）。
4. **Router 與 Switch 各拆到哪一層**：Switch 看到 L2、Router 看到 L3；兩者不會去解讀 Application 資料。
5. **Packet Tracer 的小陷阱**：Simulation 模式裡 DHCP 訊息的 Layer 4 會顯示「UDP segment」；課程影片的口語如此，但嚴格說 UDP 的 L4 PDU 叫 datagram，考試答案以 datagram 為準。
6. **OSI 對 TCP/IP**：OSI 的 5、6、7 合起來等於 TCP/IP 的 Application。陷阱：OSI 與 TCP/IP 的 Layer 1、2、3、4 一一對應，只有最上面合併。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| Encapsulation | 封裝 | The sending host adds headers (and a trailer at Layer 2) to data as it moves down the stack. |
| Decapsulation | 解封裝 | The receiving host removes headers and trailer layer by layer until the data is reached. |
| PDU (Protocol Data Unit) | 協定資料單元 | The name of a message at a given layer: segment/datagram (L4), packet (L3), frame (L2). |
| Segment / Datagram | 區段／資料報 | The Layer 4 PDU: a segment when using TCP, a datagram when using UDP. |
| Packet | 封包 | The Layer 3 PDU: an IP header plus a segment or datagram. |
| Frame | 訊框 | The Layer 2 PDU: header + packet + trailer; what is actually sent over the wire. |
| Payload | 酬載 | The contents of a PDU, not including that layer's own header or trailer. |
| Adjacent-layer interaction | 相鄰層互動 | Each layer provides a service to the layer above it and is serviced by the layer below it. |
| Same-layer interaction | 同層互動 | A layer on one device communicates with the same layer on another device. |
| OSI model | OSI 模型 | A 7-layer reference model designed by ISO; TCP/IP is what networks actually use. |

## 記憶口訣

OSI 由上往下：「**All People Seem To Need Data Processing**」（Application、Presentation、Session、Transport、Network、Data Link、Physical）。PDU：「**S-P-F**」＝Segment、Packet、Frame，由 4 到 2。

## Check-in

**Q1.** A PC sends data using UDP. What is the PDU called at Layer 4, and what is it called at Layer 2?
A. Segment / Packet　B. Datagram / Frame　C. Packet / Frame　D. Datagram / Bit

**Q2.** True or False: Both segments and packets travel directly on the cable as they are.

**Q3.** The OSI Session, Presentation and Application layers (Layers 5, 6, 7) map to which layer of the TCP/IP five-layer model?
A. Transport　B. Internet (Network)　C. Application　D. Data Link

<!-- AI-ONLY -->
**Q1** 答案：B。中文大意：PC 用 UDP 傳資料，Layer 4 與 Layer 2 的 PDU 各叫什麼？Layer 4 UDP 的 PDU 是 datagram（TCP 才叫 segment）；Layer 2 是 frame。

**Q2** 答案：False。中文大意：segment 與 packet 都會原樣直接在網路線上傳輸，對嗎？線路上實際傳的是以 bit 表示的 frame，segment 與 packet 都被包在 frame 裡面。

**Q3** 答案：C。中文大意：OSI 的 Layer 5、6、7 對應到 TCP/IP 五層模型的哪一層？對應到 Application 層。
<!-- /AI-ONLY -->
