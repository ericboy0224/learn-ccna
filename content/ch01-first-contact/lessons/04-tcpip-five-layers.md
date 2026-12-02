---
id: ch01-l04
title: 封包的五層旅程：TCP/IP 模型與每層的工作
days: [3]
videos: [yM-XNq9ADlI]
exam: [1.1]
xp: 10
---

## 故事鉤子

機房的牆上貼著一張泛黃海報，畫著五層蛋糕，Rooty 說：「看懂這張圖，你就知道網路『壞』的時候該去哪一層找。」叮！Switchy 舉手：「這不是蛋糕，是信封！」

## 比喻

叮！寄一封信給 Bob，過程有五件事，彼此分工、互不干涉：

| 寄信 | 網路 | 負責什麼 |
|---|---|---|
| 信的內容 | Application（應用層） | 你到底要說什麼 |
| 「請交給 Bob 本人」 | Transport（傳輸層） | 這棟房子裡的哪一個人／程式 |
| 信封上的收件地址 | Internet（網際層） | 哪一棟房子（哪一台主機） |
| 汽車、卡車、飛機 | Local Network（區域網路層） | 下一站送到哪 |
| 道路、天空、海洋 | Physical（實體層） | 訊號怎麼在媒介上跑 |

你寫信時，不必管郵局用卡車還是飛機；郵局也不管信的內容。**分層的好處就是各管各的，換掉其中一層，其他層不受影響。**

> 比喻在此為止：實際的信封只有一層「地址」，網路封包卻是每一層各加一個自己的標頭（header）；而且信件中途不會換信封，封包在每一跳都會換新的 Layer 2 frame。

## 正式說明

**Protocol 與 Standard**

- **Protocol（協定）**：設備之間溝通的一套規則，就像共通語言。
- 早期各家廠商（如 IBM）有自己的專屬協定，不同廠商的設備無法互通。現在改用公開、不綁廠商的 **standard（標準）**，所以 Mac 能連 Linux 網站、Windows 能寄信給 Android。
- 兩個要認得的標準組織：
  - **IEEE**（電機電子工程師學會）：LAN 技術，如 Ethernet（802.3）、Wi-Fi（802.11）。
  - **IETF**（Internet Engineering Task Force）：Internet 協定，如 IP、TCP、UDP、HTTP、DNS，成果發表成 **RFC（Request for Comments）**，公開免費。
- **TCP/IP**（Internet Protocol Suite）是由 TCP 與 IP 為核心的一整套協定。ARPANET 在 1983 年 1 月 1 日全面改用 TCP/IP；它能勝出是因為開放標準、能跑在各種網路上。

**五層 TCP/IP 模型（本教材使用）**

| 層 | 名稱 | 白話工作 | 識別資訊 | 代表協定／設備 |
|---|---|---|---|---|
| 5（常叫 L7） | Application | 定義應用程式怎麼格式化、解讀資料 | — | HTTP、HTTPS、FTP、TFTP |
| 4 | Transport | 主機之間「程式對程式」的溝通 | **Port number（埠號）**，如 80、21 | TCP、UDP |
| 3 | Internet | 跨越多個網路「主機對主機」端到端送達 | **IP address** | IPv4、IPv6、ICMP；**Router** |
| 2 | Local Network | 在同一個 LAN 內逐跳（hop-to-hop）送達 | **MAC address** | Ethernet、Wi-Fi；**Switch** |
| 1 | Physical | 把位元變成電、光或無線電訊號 | — | UTP、光纖、Wi-Fi 無線電、NIC |

- **Hop（跳）**：路徑上從一台路由器／主機到下一台。Switch 只是延伸同一個 LAN，**不算一跳**。
- **NIC（Network Interface Card，網路卡）**：每個介面裡負責收發訊號的硬體。
- 這裡的 **Port number** 是軟體用來區分程式的數字，與 Switch 上的實體孔位（port）是完全不同的東西。
- Router 主要看 Layer 3（IP）；Layer 4 與 Layer 7 的細節通常只有兩端主機在乎（有例外，之後的章節會遇到）。

**走一遍範例**：PC1（瀏覽器）要打開 SRV1（IP 10.1.1.1）的網頁：

```
 PC1 ──SW1──R1──R2──SW2── SRV1 (10.1.1.1)
 L7  HTTP 請求（要網頁）
 L4  目的埠 80（網頁伺服器，不是 21 的檔案伺服器）
 L3  目的 IP 10.1.1.1（全程不變）
 L2  每一跳換一次 MAC：PC1→R1、R1→R2、R2→SRV1
 L1  每一段線路各自傳訊號（銅線、光纖或無線）
```

三跳：PC1→R1、R1→R2、R2→SRV1。

**分層的好處**：把 HTTP+TCP 換成 TFTP+UDP，下面的 IP 與 Ethernet 完全不用改；把有線 Ethernet 換成 Wi-Fi，上面幾層也不用改。

**模型只是工具，不是法律**：不同書有 4 層或 5 層、名稱略有不同。真實協定有時跨層，不用硬塞。

## 考試會怎麼考

1. **某某協定／設備在第幾層**：Router→L3、Switch→L2、HTTP→L7、TCP/UDP→L4、Ethernet→L2（同時也定義 L1 的線材）。
2. **識別資訊配對**：Port→L4、IP→L3、MAC→L2。
3. **Layer 4 的任務**：區分「同一台主機上的哪個程式」，不是找哪台主機。
4. **陷阱**：Switch 不算一跳；「Port」有兩種意思（實體介面 vs 傳輸層埠號），看上下文。
5. **模型沒有唯一版本**：考試不會考你層的名稱用哪一套書，常用 Layer 1~3、Layer 7 的叫法。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| Protocol | 協定 | A set of rules defining how data is communicated between devices over a network. |
| Standard | 標準 | An agreed-upon, vendor-neutral specification describing how a protocol or technology works. |
| IEEE | 電機電子工程師學會 | The organization that develops LAN standards such as Ethernet (802.3) and Wi-Fi (802.11). |
| IETF / RFC | 網際網路工程任務組／RFC 文件 | The IETF defines Internet protocols (IP, TCP, UDP, HTTP, DNS) and publishes them as RFCs. |
| Application layer (Layer 7) | 應用層 | Defines how application processes format, send, and interpret data. |
| Transport layer (Layer 4) | 傳輸層 | Provides end-to-end communication between application processes using port numbers. |
| Internet layer (Layer 3) | 網際層 | Provides end-to-end delivery between hosts across multiple networks using IP addresses and routers. |
| Local Network layer (Layer 2) | 區域網路層（資料鏈結層） | Provides hop-to-hop delivery within a local network using MAC addresses and switches. |
| Physical layer (Layer 1) | 實體層 | Sends and receives bits as electrical, optical, or radio signals over the medium. |
| Hop | 跳 | One step along the path from one router or host to the next. |

## 記憶口訣

由下往上：「**實、區、網、傳、應**」（Physical、Local Network、Internet、Transport、Application）。身份證：「**L2 MAC、L3 IP、L4 Port**」（2、3、4 往上數）。

## Check-in

**Q1.** A server runs a web service (port 80) and a file service (port 21) at the same time. Which layer's information lets the server hand an incoming packet to the correct application?
A. Layer 2 MAC address　B. Layer 3 IP address　C. Layer 4 port number　D. Layer 1 signal

**Q2.** Traffic goes PC1 → SW1 → R1 → R2 → SW2 → SRV1. How many hops (hop-to-hop steps, as counted in this lesson; switches do not count) are there?
A. 2　B. 3　C. 4　D. 5

**Q3.** Which layer's information does a router primarily use to forward a packet?
A. Layer 1　B. Layer 2　C. Layer 3　D. Layer 4

<!-- AI-ONLY -->
**Q1** 答案：C。中文大意：同一台伺服器同時跑 port 80 與 port 21 的服務，靠哪一層的什麼資訊交給正確的程式？Transport 層（Layer 4）的 port number：80 交給 Web server，21 交給檔案服務。

**Q2** 答案：B。中文大意：PC1 經 SW1、R1、R2、SW2 到 SRV1 共幾跳？本課的跳數是「逐跳（hop-to-hop）送達的步數」，Switch 不算：PC1→R1、R1→R2、R2→SRV1 共 3 跳。Switch 不算一跳。（若學員答 2，是只數了 R1、R2 兩台 Router；請對照本課 hop 的定義說明。）

**Q3** 答案：C。中文大意：Router 主要依據哪一層資訊轉送？Layer 3（Internet 層），也就是目的 IP address。
<!-- /AI-ONLY -->
