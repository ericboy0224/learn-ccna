---
id: ch01-c02
type: scenario
xp: 30
topics: [cabling, utp, straight-through, crossover, fiber, distance]
---

## 任務

Rooty：「這個機房有 17 條線要接，工讀生把線全部混在一起了。你來決定每一條要用哪種線。」

規則：

- 為了考你，假設**所有設備的 Auto MDI-X 都關閉或不支援**。
- 可選：**straight-through**（直通）、**crossover**（交叉）、**single-mode fiber (SMF)**、**multimode fiber (MMF)**。
- 銅線最長 100 m；MMF 以最長 550 m 計；更遠就要 SMF。
- 光纖題請寫出你選哪一種及原因；不用管 SFP 型號。

*Task: For each of the 17 links, choose the correct cable type (straight-through, crossover, rollover, multimode fiber, or single-mode fiber) and justify the choice.*

## 拓樸

```
 PC1─SW3─SW1──┐                                  ┌──SW5─SW7─PC3
              ├─R2 ──50m── R1 ──3 km── R3 ──250m── R4
 PC2─SW4─SW2──┘                                  └──SW6─SW8─SRV1
 （SW1—SW2 互連；SW5—SW6 互連；SW1、SW2 各接 R2；SW5、SW6 各接 R4）
```

連線表如下（除了標明的長距離，其他都在同一層樓，約 10~30 m）：

| # | 連線 | 距離 |
|---|---|---|
| 1 | PC1 — SW3 | 10 m |
| 2 | PC2 — SW4 | 10 m |
| 3 | PC3 — SW7 | 10 m |
| 4 | SRV1 — SW8 | 10 m |
| 5 | SW3 — SW1 | 30 m |
| 6 | SW1 — SW2 | 20 m |
| 7 | SW4 — SW2 | 30 m |
| 8 | SW7 — SW5 | 30 m |
| 9 | SW5 — SW6 | 20 m |
| 10 | SW8 — SW6 | 30 m |
| 11 | SW1 — R2 | 20 m |
| 12 | SW2 — R2 | 20 m |
| 13 | SW5 — R4 | 20 m |
| 14 | SW6 — R4 | 20 m |
| 15 | R2 — R1 | 50 m |
| 16 | R1 — R3 | 3 km |
| 17 | R3 — R4 | 250 m |

## 驗收條件

1. 17 條連線全部選對。
2. 對每個「選 crossover」的連線，說出原因（兩端是同一類設備，都用 1、2 腳位傳送或都用 1、2 腳位接收）。
3. 對兩條光纖，說出為什麼選 SMF 或 MMF，以及為何不選 UTP。
4. 統計：直通線幾條、交叉線幾條、光纖幾條？

## 提示

- **L1**：先分類每一端是「Switch」還是「其他（PC、Server、Router）」。
- **L2**：兩端分類**不同**用直通，**相同**用交叉；距離超過 100 m 就換光纖。
- **L3**：只有第 16、17 條是光纖。其中一條要超過 550 m。直通線共 8 條。

## AI-ONLY

**標準答案**（已用 `python3 -I` 腳本依規則逐條驗算）

| # | 答案 |
|---|---|
| 1~4 | straight-through（PC/Server 對 Switch） |
| 5~10 | crossover（Switch 對 Switch） |
| 11~14 | straight-through（Switch 對 Router） |
| 15 | crossover（Router 對 Router，50 m 銅線可行） |
| 16 | single-mode fiber（3 km，MMF 撐不到） |
| 17 | multimode fiber（250 m 超過 UTP 的 100 m，但不需要較貴的 SMF） |

統計：straight-through 8 條、crossover 7 條、fiber 2 條（SMF 1、MMF 1）。合計 17。

**常見錯誤與反應**

- 第 15 條選直通：問「兩台 Router 各從哪組腳位傳送？」
- 第 15 條選光纖：50 m 在 UTP 範圍內，銅線便宜，不需要光纖。
- 第 17 條選 SMF：引導成本觀點，250 m MMF 即可。
- 第 16 條選 MMF：MMF 標準（如 1000BASE-LX 在 MMF 上最長 550 m）撐不到 3 km。
- 玩家問「真實世界也要選嗎？」：回答現代設備有 Auto MDI-X，所以直通線接 Switch 對 Switch 通常也通；光纖距離與單模／多模仍然要選對。

**驗收**：玩家給出對應表；用上述表格逐項核對。第 4 題統計 8/7/2。
