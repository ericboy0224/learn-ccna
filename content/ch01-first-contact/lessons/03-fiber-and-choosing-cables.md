---
id: ch01-l03
title: 光纖登場：Single-mode、Multimode 與選線決策
days: [2]
videos: [ieTH5lVhNaY]
exam: [1.3]
xp: 10
---

## 故事鉤子

機房的兩台交換器接好了，但 Rooty 說：「下一個任務，隔壁棟 150 公尺外的倉庫也要上線。」你翻出手上的 UTP，叮！Switchy 搖搖頭：「100 公尺就是它的極限，該請光纖出場了。」

## 比喻

叮！銅線像「用電話線傳聲音」，光纖像「在長長的鏡子隧道裡打手電筒」：

- **Multimode（多模）** 像一條寬大的隧道，手電筒的光可以用很多種角度亂彈，便宜但跑不遠。
- **Single-mode（單模）** 像一條細細的針管，只讓一道雷射光筆直衝過去，跑得最遠，但雷射貴。

> 比喻在此為止：光在光纖裡靠包層反射前進，不是「亂彈」；多模的真正差別是核心較粗、允許多個入射角度（mode）。

## 正式說明

**光纖基本結構**：由內到外是 ① 玻璃纖維核心（core，光在這裡跑）② 反光的包層（cladding）③ 緩衝保護層（buffer）④ 外皮（jacket）。

**重點特徵**

- 傳的是**光**，不是電。
- 一條光纖只能單向，所以一個連線要兩條纖維：一條 Tx、一條 Rx；接法是我的 Tx 接對方的 Rx。
- 介面通常不是 RJ-45，而是 **SFP（Small Form-factor Pluggable，小型可插拔）** 收發模組，先插進設備上的孔，再接光纖線。

**單模 vs 多模**

| 項目 | Multimode fiber (MMF) | Single-mode fiber (SMF) |
|---|---|---|
| 核心 | 較粗，多個角度（mode）的光可進入 | 較細，只有單一角度的光 |
| 光源 | 常用 LED，便宜 | 雷射，貴 |
| 距離 | 比 UTP 遠，比 SMF 短 | 最遠 |
| 價格 | 較便宜 | 較貴 |

**常見光纖標準（IEEE）**

| 標準 | 速度 | IEEE | 光纖 | 最大距離 |
|---|---|---|---|---|
| 1000BASE-LX | 1 Gbps | 802.3z | MMF 或 SMF | MMF 550 m／SMF 5 km |
| 10GBASE-SR | 10 Gbps | 802.3ae | MMF | 400 m |
| 10GBASE-LR | 10 Gbps | 802.3ae | SMF | 10 km |
| 10GBASE-ER | 10 Gbps | 802.3ae | SMF | 30 km |

**UTP vs 光纖總整理**

| | UTP | 光纖 |
|---|---|---|
| 價格 | 便宜 | 較貴（SFP 也貴） |
| 距離 | 100 m | 遠得多 |
| 干擾 | 怕 EMI | 不受電磁干擾 |
| 竊聽風險 | 會漏出微弱訊號 | 不漏訊號 |
| 常見用途 | 接終端到 Switch | 樓與樓之間、長距離、Switch 之間 |

**選線決策流程**：

```
距離 ≤ 100 m 且是接終端？ ──是──> UTP（最便宜）
        │否
距離 ≲ 數百 m 且想省錢？ ──是──> Multimode fiber
        │否
距離 數公里以上？ ─────────────> Single-mode fiber
```

## 考試會怎麼考

1. **兩棟樓相距 150 m，要省錢**：答案 multimode fiber（UTP 太短、SMF 太貴）。
2. **兩個辦公室相距 3 km**：答案 single-mode fiber（MMF 的標準撐不到）。
3. **同一樓層接大量 PC**：答案 UTP，因為多數終端沒有光纖介面，Switch 也沒有那麼多 SFP。
4. **資安角度**：光纖不外漏訊號，UTP 會，這是考點。
5. **陷阱**：Multimode 的「多」是指光的多個入射角度（mode），不是指一條線裡有很多條纖維。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| Fiber-optic cable | 光纖線 | A cable that sends light over glass fibers instead of electricity over copper. |
| Multimode fiber (MMF) | 多模光纖 | Fiber with a wider core that allows multiple modes of light; cheaper, shorter distance. |
| Single-mode fiber (SMF) | 單模光纖 | Fiber with a narrow core and a single mode of light from a laser; longest distance, more expensive. |
| SFP (Small Form-factor Pluggable) | 小型可插拔模組 | A transceiver module inserted into a port to connect a fiber cable. |
| Core / Cladding | 核心／包層 | The glass center carrying light, and the layer around it that reflects light back in. |
| 10GBASE-LR | 10GBASE-LR | A 10 Gbps standard over single-mode fiber, up to 10 km. |

## 記憶口訣

「**單模貴、遠、細；多模便宜、近、粗**」。距離梯度：**UTP 100 m < 多模幾百 m < 單模幾 km**。

## Check-in

**Q1.** Two buildings are about 150 meters apart. The company wants the cheapest cable that works. Which should it choose?
A. UTP copper　B. Multimode fiber　C. Single-mode fiber　D. Rollover cable

**Q2.** Two sites are 3 kilometers apart. Which cable should be used?
A. UTP copper　B. Multimode fiber　C. Single-mode fiber　D. Crossover cable

**Q3.** True or False: UTP is harder to eavesdrop on than fiber because it has a metal shield.

<!-- AI-ONLY -->
**Q1** 答案：B。中文大意：兩棟樓相距約 150 m，要最省錢的可用線材？UTP 單段最長 100 m，超過了；Single-mode 可行但較貴；Multimode fiber 夠用且較便宜。

**Q2** 答案：C。中文大意：兩個據點相距 3 公里該選？UTP 與 Multimode 都撐不到 3 km，用 Single-mode fiber。

**Q3** 答案：False。中文大意：UTP 因為有金屬遮蔽層，比光纖更難被竊聽，對嗎？UTP 的 U 是 Unshielded（無遮蔽），會向外漏出微弱電磁訊號，有被竊聽的風險；光纖不漏電磁訊號，沒有這個風險。
<!-- /AI-ONLY -->
