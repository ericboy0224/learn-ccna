---
id: ch01-l01
title: 機房裡的五種角色：Switch、Router、Firewall、Server、Client
days: [1]
videos: [H8W9oMNSuwo, 6Atw8oMtVTA]
exam: [1.1]
xp: 10
---

## 故事鉤子

早上 9:00，你刷卡走進封包城網路維運部的機房。整層樓的人都在喊「網路斷了！」。Rooty 把一張網路圖拍在你面前：「圖上五種符號，先認得它們，再談修理。」

叮！Switchy 從機櫃縫裡探出頭：「別怕，它們就像一間公司的五種員工，我來幫你一一介紹！」

## 比喻

叮！把一個公司網路想成「一棟辦公大樓 + 郵局」：

- **Switch**＝樓層總機：把同一層樓的分機接在一起，同樓層互打電話很方便。
- **Router**＝郵局：不同大樓（網路）之間要寄信，一定得經過它。
- **Firewall**＝大門警衛：查證件，沒獲准的不准進，也不准隨便出去。
- **Client**＝打電話點餐的客人；**Server**＝接單出餐的餐廳。同一個人今天點餐（Client），明天自己開餐廳（Server），身份看「當下做什麼」，不是看長相。

> 比喻在此為止：真實的 Switch 並不「打電話」，它轉送的是資料；Firewall 也不只看「證件」，它依你寫的規則（rule）比對流量。

## 正式說明

**網路（network）**：兩個以上的節點（node）連在一起，能分享資源。兩台 PC 用一條線接起來就已經是網路。

**節點的分類**

| 類型 | 白話 | 例子 |
|---|---|---|
| End host（終端主機，也叫 endpoint） | 網路的「使用者」或「提供者」，資料的起點與終點 | PC、手機、Server、印表機 |
| Intermediary（中間設備） | 負責把資料送到對的地方 | Switch、Router、Firewall |

**Client 與 Server**

- Client（客戶端）：**使用**服務的裝置。
- Server（伺服器）：**提供**服務的裝置。
- 角色是「情境」決定的：你用手機瀏覽器開網頁，手機是 Client、網站主機是 Server；同事的筆電若開了共用資料夾讓你下載檔案，那台筆電此刻就是 Server。同一台裝置換個情境，角色就跟著換。
- Server 不一定長得像機房裡那種機櫃設備，任何裝置只要在「提供服務」就是 Server。

**Switch（交換器）**

- 有很多介面（interface，俗稱 port，通常 24 個以上），用來接 PC、Server、印表機。
- 負責 **LAN（Local Area Network，區域網路）** 內的轉送。LAN 就是「同一個範圍內」的一群裝置，例如同一層辦公室、一個家庭。
- **不負責**連到別的 LAN 或 Internet。

**Router（路由器）**

- 負責 **LAN 與 LAN 之間** 的轉送，所以也是通往 Internet 的出口。
- 介面通常比 Switch 少很多。
- 範例流程：紐約分公司的 PC1 要抓東京分公司 SRV1 的檔案，路徑是 `PC1 → SW1 → R1 → Internet → R2 → SW2 → SRV1`，回程反向走回來。

**Firewall（防火牆）**

- 專門的資安設備，依照你設定的規則決定哪些流量可以進出（permit）、哪些要擋（deny）。
- 可以放在 Router 的「外面」（面向 Internet）或「裡面」（面向內網），有時兩邊都放。
- **Next-Generation Firewall（NGFW，次世代防火牆）**：除了傳統過濾，還有更進階的功能，例如 **IPS（Intrusion Prevention System，入侵防禦系統）**。Cisco 的例子：ASA 5500-X（傳統款，新款也有 NGFW 功能）、Firepower 2100。
- **Network firewall**（硬體，保護整個網路）vs **Host-based firewall**（軟體，裝在 PC 上保護那一台）。兩者是互補，不是二選一。

**網路圖裡的雲朵**：代表 Internet，或任何「細節不重要」的網路部分。圖上畫一朵雲，就是在說「反正資料會經過那裡，不用管裡面怎麼走」。

```
 [PC1]─┐                                         ┌─[SRV1]
       ├─[SW1]─[R1]─[FW1]─( Internet )─[R2]─[FW2]─[SW2]─┤
 [PC2]─┘                       │                  └─[SRV2]
                           [Attacker]
        紐約分公司 LAN                      東京分公司 LAN
```

**小補充（Anki 學習法）**：原課程建議用 Anki（間隔重複閃卡軟體）複習：你記得越牢，下次出現的間隔越長。本教材的 Check-in、quiz 與「複習弱點」功能就是用同樣的原理幫你排複習，不必另外下載。

## 考試會怎麼考

1. **選設備**：「要連 30 台 PC 用什麼設備？」答案是 Switch，不是 Router（介面少、用途是連網路）、不是 Firewall、更不是 Server（它本身是終端）。
2. **Client/Server 判斷**：看誰在「請求」、誰在「提供」。陷阱：選項裡的「end host」不是功能描述，Client 和 Server 都是 end host。
3. **Router vs Switch 的核心差異**：Switch＝LAN 內；Router＝LAN 之間。
4. **Firewall 的陷阱**：「next-level」「top-layer」firewall 是不存在的名詞，正確是 next-generation firewall；host-based firewall 是軟體，不是網路防火牆。
5. **「host」一詞很廣**：可指任何網路節點，不能當作「路由器」的同義詞。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| Client | 客戶端 | A device that accesses a service made available by a server. |
| Server | 伺服器 | A device that provides functions or services for clients. |
| End host (endpoint) | 終端主機 | A client or server; the source or destination of data in a network. |
| Switch | 交換器 | A device with many interfaces that forwards traffic within a LAN. |
| Router | 路由器 | A device that forwards traffic between networks (LANs) and toward the Internet. |
| Firewall | 防火牆 | A security device that monitors and controls traffic based on configured rules. |
| Next-generation firewall (NGFW) | 次世代防火牆 | A firewall that combines traditional filtering with advanced features such as IPS. |
| Host-based firewall | 主機型防火牆 | Software on an end host that filters traffic entering and leaving that host. |
| LAN (Local Area Network) | 區域網路 | A network of hosts within the same local area, such as one office floor. |

## 記憶口訣

「**交換內、路由外、火牆守大門**」：Switch 管 LAN **內**、Router 管 LAN **之間**、Firewall 管進出。

## Check-in

**Q1.** A company needs to connect 40 PCs on the same floor to the network. Which device is the most appropriate?
A. Router　B. Firewall　C. Switch　D. Server

**Q2.** You are watching a video on YouTube from your phone. Which role does your phone play?
A. Server　B. Client　C. Firewall　D. Router

**Q3.** True or False: A router forwards traffic within a single LAN, while a switch connects different LANs.

<!-- AI-ONLY -->
**Q1** 答案：C。中文大意：40 台同層電腦要接網路，選什麼設備？Switch 介面多、專門連同一個 LAN 的終端。Router 介面少且用於連接不同網路；Firewall 用於過濾進出；Server 本身是終端。

**Q2** 答案：B。中文大意：用手機看 YouTube，手機扮演什麼角色？手機是在「使用」YouTube Server 提供的服務，所以是 Client。注意：手機同時也是 end host，但那不是功能角色。

**Q3** 答案：False。中文大意：Router 在 LAN 內轉送、Switch 連接不同 LAN，對嗎？顛倒了：Switch 負責 LAN 內，Router 負責 LAN 之間。
<!-- /AI-ONLY -->
