---
id: ch05-l01
title: 為什麼需要 VLAN：LAN、廣播域與「隔牆不隔音」
days: [16]
videos: [cjFzOnm6u1g]
exam: [1.13, 2.1]
xp: 10
---

## 故事鉤子

封包城新蓋的「住宅區」一棟大樓住了工程部、人資部、業務部。結果工程部有人喊一聲「誰有 10.0.0.5？」，整棟樓的電腦全被吵醒，人資部連薪資系統都開始卡。Rooty 一臉無奈：「他們共用同一個走廊，什麼都聽得到。」叮！Switchy 舉手：「那我們幫每個部門砌一道『看不見的牆』吧！」

## 比喻

把交換器想成一間**大通鋪宿舍**：有人在走廊大喊（廣播），全宿舍都聽到。VLAN 就是在宿舍裡用**隔音布幕**把房間分成三區——喊話只在自己那一區傳開。人還是睡同一棟樓（同一台實體交換器），但聲音不再亂竄。

## 正式說明

先釐清兩個詞：

- **LAN（Local Area Network，區域網路）**：精確定義是「**一個廣播域（broadcast domain）**」。
- **廣播域**：一個裝置送出廣播 frame（目的 MAC 為 `FFFF.FFFF.FFFF`）後，所有會收到它的裝置集合。

判斷方式很簡單：

- **交換器**收到廣播 → 從**除了進來那個以外的所有埠**洪水式轉發（flood）。
- **路由器**收到廣播 → 不轉發。所以**路由器的每個介面各自是一個廣播域的邊界**。

```
 PC1 ─┐                      PC3 ─┐
 PC2 ─┴─ SW1 ──┐             PC4 ─┼─ SW2 ──┐
              R1 ───────────────────────────┘   (R1 左右各一隻腳)
   [廣播域 A]        [廣播域 B]
 R1 ═══ R2 之間的點對點連線：[廣播域 C]（只有兩台設備，也算）
```

（影片的例子：一台路由器的每個介面，連同它後面接的所有設備，各自構成一個廣播域；兩台路由器之間的連線也算一個。）

**為什麼不能全部塞在同一個 LAN？**

1. **效能**：廣播與「未知單播」（unknown unicast，交換器不知道目的 MAC 在哪個埠，只好 flood）會打擾所有人。
2. **安全**：同一個 LAN 的 PC 可以**直接**互通，不經路由器，你在路由器上設再多安全策略都沒用。

**只切子網（IP 層）夠嗎？** 不夠。就算把工程/人資/業務切成三個子網，只要它們接在同一台沒設 VLAN 的交換器上，廣播還是會洪水式到處跑——因為**交換器只看 Layer 2（MAC），根本不知道你有切子網**。

**VLAN（Virtual LAN，虛擬區域網路）** 的解法：在交換器上，**以「介面」為單位**指定 VLAN。

- 同一個 VLAN 的埠 = 一個獨立的廣播域。
- 廣播與未知單播只會在**同 VLAN 的埠**之間轉發。
- 交換器**絕不會**直接把 frame 從 VLAN 10 轉到 VLAN 30，即使兩台 PC 在同一個子網也一樣。
- 不同 VLAN 要互通，**必須經過路由器（或 Layer 3 交換器）**，這叫 **inter-VLAN routing**（後面 lesson 會教）。

典型規劃：一個 VLAN 對應一個子網，例如：

| VLAN | 部門 | 子網 | 閘道（最後一個可用 IP） |
|---|---|---|---|
| 10 | ENGINEERING | 10.0.0.0/26 | 10.0.0.62 |
| 20 | HR | 10.0.0.64/26 | 10.0.0.126 |
| 30 | SALES | 10.0.0.128/26 | 10.0.0.190 |

## 考試會怎麼考

1. 「LAN 的精確定義」＝一個廣播域；數圖中有幾個廣播域（路由器每個介面、每個 VLAN 各算一個，兩台路由器之間的連線也算一個）。
2. VLAN 的兩大目的：**效能（減少廣播）** 與 **安全（隔離流量）**。
3. 陷阱：**切了子網 ≠ 切了廣播域**。沒有 VLAN，同一台交換器上的三個子網仍是同一個 Layer 2 廣播域。
4. 陷阱：交換器**不會**在不同 VLAN 之間轉發 frame；VLAN 之間一定要靠 Layer 3 設備。
5. VLAN 是「**以介面為單位**」設定在交換器上的，不是設在 PC 上。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| broadcast domain | 廣播域 | The group of devices that receive a broadcast frame sent by any one member. |
| LAN (Local Area Network) | 區域網路 | A single broadcast domain. |
| VLAN (Virtual LAN) | 虛擬區域網路 | A logical Layer 2 broadcast domain created on switch interfaces. |
| flood | 洪水式轉發 | A switch sends a frame out all ports except the one it arrived on. |
| unknown unicast | 未知單播 | A unicast frame whose destination MAC is not in the MAC address table, so it is flooded. |
| inter-VLAN routing | VLAN 間路由 | Forwarding traffic between different VLANs using a Layer 3 device. |

## 記憶口訣

**「路由器擋廣播，VLAN 切廣播。」** —— 一條 VLAN = 一個廣播域 = 一個子網。

## Check-in

**Q1.** 一台交換器的 12 個埠，分成 VLAN 10（4 個埠）、VLAN 20（4 個）、VLAN 30（4 個），沒有其他裝置。VLAN 20 的 PC 送出廣播，最多有幾個**埠**會收到（不含送出的那個埠）？

**Q2.** 判斷對錯並說明：「我已經把工程部和業務部設成不同子網，所以兩個部門的廣播不會互相干擾。」

**Q3.（選兩個）** 下列哪兩項是使用 VLAN 的主要好處？
A. 讓交換器可以做路由器的工作　B. 減少不必要的廣播流量　C. 隔離不同部門的流量以提升安全　D. 讓 MAC 位址表變小

<!-- AI-ONLY -->
**Q1 答案**：3 個。VLAN 20 共 4 個埠，扣掉送出者自己的埠 = 3 個。其他 VLAN 的埠不會收到。
**Q2 答案**：錯。子網是 Layer 3 的切割；交換器只看 Layer 2，沒有 VLAN 時三個子網仍在同一個廣播域，廣播照樣洪水式轉發到所有埠。要用 VLAN 才能切開 Layer 2 廣播域。
**Q3 答案**：B、C。A 錯（交換器不會因為有 VLAN 就能跨 VLAN 路由，需要 Layer 3）；D 無關，VLAN 反而是每個 VLAN 各有自己的 MAC 學習。
答錯補救：先問「廣播 frame 的目的 MAC 是什麼？交換器看得懂 IP 嗎？」再用「通鋪宿舍加隔音布幕」重講。
<!-- /AI-ONLY -->
