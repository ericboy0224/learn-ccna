---
id: ch01-l02
title: 銅線的祕密：RJ-45、UTP 與直通／交叉線
days: [2]
videos: [ieTH5lVhNaY]
exam: [1.3, 1.4]
xp: 10
---

## 故事鉤子

Rooty 丟給你一捆線和兩台舊交換器：「把這兩台接起來。」你插好線，燈卻死氣沉沉。叮！Switchy 笑到掉下機櫃：「恭喜你踩到網管界的新手第一坑，線選錯啦！」

## 比喻

叮！想像一條雙向兩車道的小路：

- 一條車道專門「出去」（Tx，transmit，傳送），另一條專門「進來」（Rx，receive，接收）。
- 一般 PC 的網卡從 **1、2 腳位出去**，所以對面的設備必須在 1、2 腳位**收**。
- 兩台都從 1、2 出去的設備相連，就是兩個人同時對著對方的嘴巴說話，沒人在聽。交叉線（crossover）就是把兩條車道在中途「交叉」一次，讓你的出口接到他的入口。

> 比喻在此為止：真實的線對不是「車道」而是成對絞合的銅線，訊號是電壓變化；但「出口要接到對方入口」這個邏輯完全一致。

## 正式說明

**Ethernet** 不是單一協定，而是一大套協定與標準的合稱；線材與介面的部分由 **IEEE 802.3**（Institute of Electrical and Electronics Engineers，電機電子工程師學會）定義。有標準，不同廠商的線和插孔才接得起來，這和兩個人要有共通語言才能聊天是同一個道理。

**位元與速度**

- 1 byte＝8 bits。網路速度用 **bits per second（bps）** 計算，不是 bytes。
- 1 Kbps＝1,000 bps；1 Mbps＝10^6 bps；1 Gbps＝10^9 bps；1 Tbps＝10^12 bps。
- 檔案大小用 byte（GB），線路用 bit（Gb）：1 GB＝8 Gb。所以 1 Gbps 的線理論上每秒最多傳 125 MB。

**銅線 Ethernet 標準（都是 UTP，最長 100 公尺）**

| 俗名 | 速度 | 非正式名稱 | IEEE | 使用線對 |
|---|---|---|---|---|
| Ethernet | 10 Mbps | 10BASE-T | 802.3i | 2 對（4 條線） |
| Fast Ethernet | 100 Mbps | 100BASE-T（TX） | 802.3u | 2 對（4 條線） |
| Gigabit Ethernet | 1 Gbps | 1000BASE-T | 802.3ab | 4 對（8 條線） |
| 10 Gigabit Ethernet | 10 Gbps | 10GBASE-T | 802.3an | 4 對（8 條線） |

名稱拆解：數字是速度；`BASE` 是 baseband（基頻，超出考試範圍）；`T` 是 twisted pair（雙絞線）。

**UTP（Unshielded Twisted Pair，無遮蔽雙絞線）**

- 4 對共 8 條線，兩兩絞在一起；絞線可以降低 **EMI（Electromagnetic Interference，電磁干擾）**。
- 沒有金屬遮蔽層，所以仍然怕干擾，也會向外漏出微弱訊號（理論上有被竊聽的風險）。
- 接頭是 **RJ-45**（Registered Jack 45），有 8 個腳位。

**哪些腳位用來收／發（10/100 Mbps）**

| 設備 | 從 1、2 腳位 | 從 3、6 腳位 |
|---|---|---|
| PC / Server | 傳送 Tx | 接收 Rx |
| Router | 傳送 Tx | 接收 Rx |
| Firewall | 傳送 Tx | 接收 Rx |
| **Switch** | **接收 Rx** | **傳送 Tx** |

- 收發走不同的線對，所以能 **Full-duplex（全雙工）**：兩邊同時收發，不會碰撞（collision）。
- 1000BASE-T 與 10GBASE-T 會用到 4 對，多出來的是 4、5 與 7、8 腳位，而且**每一對都是雙向的**，不再固定收或固定發。

**直通線 vs 交叉線**

| 線種 | 接法 | 用在 |
|---|---|---|
| Straight-through（直通） | 1→1、2→2、3→3、6→6 | **不同類**設備：PC↔Switch、Router↔Switch |
| Crossover（交叉） | 1↔3、2↔6 | **同類**設備：Switch↔Switch、Router↔Router、PC↔PC、PC↔Router |

**Auto MDI-X**：新設備會自動偵測對方用哪組腳位傳送並自動調整，所以現在用直通線接兩台 Switch 通常也能通。只有很老的設備才需要分直通與交叉。交換器面板上若寫「Ports are Auto-MDIX」，就代表有這個功能。

## 考試會怎麼考

1. **兩台老 Router 用直通線接起來不通**：原因是同類設備需要交叉線；兩者都從 1、2 腳位傳送，沒有人在收。
2. **Auto MDI-X 的題目**：面板標示 Auto-MDIX，拿直通線接兩台相同的 Switch 會「正常運作」，不是降速，也不是不通。
3. **記住 Switch 是「異類」**：PC、Router、Firewall 都是 1、2 發；只有 Switch 是 1、2 收。
4. **bit 與 byte 陷阱**：網速是 bits，檔案是 bytes。100 Mbps 理論上每秒傳 12.5 MB，不是 100 MB。
5. **UTP 距離**：任何銅線 UTP 標準最長都是 100 公尺，超過要改光纖或加中繼設備。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| UTP (Unshielded Twisted Pair) | 無遮蔽雙絞線 | Copper cabling with four twisted wire pairs and no metallic shield. |
| RJ-45 | RJ-45 接頭 | The 8-pin connector used on the end of copper Ethernet cables. |
| EMI (Electromagnetic Interference) | 電磁干擾 | Electrical noise that can corrupt signals; twisting the pairs helps reduce it. |
| IEEE 802.3 | IEEE 802.3 標準 | The set of standards that defines Ethernet. |
| Full-duplex | 全雙工 | Both devices send and receive at the same time without collisions. |
| Straight-through cable | 直通線 | A cable that connects pin 1 to pin 1, pin 2 to pin 2, and so on. |
| Crossover cable | 交叉線 | A cable that connects the transmit pins of one end to the receive pins of the other end. |
| Auto MDI-X | 自動 MDI-X | A feature that detects the neighbor's transmit pins and adjusts automatically. |
| Maximum UTP length | UTP 最長距離 | 100 meters for all copper Ethernet standards covered here. |

## 記憶口訣

「**PC 路火 1、2 發，交換器是反骨**」；「**異類用直通、同類用交叉**」。

## Check-in

**Q1.** How many wires (conductors) does a 100BASE-T link use to carry data, and how many does 1000BASE-T use?
A. 2 wires / 4 wires　B. 4 wires / 8 wires　C. 8 wires / 8 wires　D. 4 wires / 4 wires

**Q2.** Two older routers without Auto MDI-X must be connected directly to each other with an Ethernet cable. Which cable type should be used?
A. Straight-through　B. Crossover　C. Rollover　D. Console

**Q3.** An idealized 1 Gbps link carries a 500 MB file with no overhead. About how long does the transfer take?
A. 0.5 seconds　B. 4 seconds　C. 40 seconds　D. 500 seconds

<!-- AI-ONLY -->
**Q1** 答案：B。中文大意：100BASE-T 與 1000BASE-T 各用幾條線傳資料？100BASE-T 用 2 對共 4 條線（腳位 1、2、3、6）；1000BASE-T 用 4 對共 8 條線。

**Q2** 答案：B。中文大意：兩台沒有 Auto MDI-X 的舊 Router 直連該用哪種線？Router 的介面都在 1、2 腳位傳送、3、6 接收；直通線會變成傳送接傳送。交叉線把一端的傳送腳位接到另一端的接收腳位。Rollover 是 console 線。

**Q3** 答案：B。中文大意：1 Gbps 理想線路傳 500 MB 要多久？500 MB × 8 ＝ 4000 Mb，除以 1000 Mbps ＝ 4 秒（理想值，不含協定開銷）。陷阱：忘記乘 8 會答成 0.5 秒。
<!-- /AI-ONLY -->
