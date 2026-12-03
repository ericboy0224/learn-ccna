---
id: ch10-c04
type: matching
xp: 30
topics: [qos, dscp, phb, queuing, policing, shaping, 4.7]
---

# 挑戰 04：貼標籤、排隊、限速：QoS 配對賽

╔═ 第 10 章 · IP 服務中心 ═╗

## 任務

**English task:** Complete three QoS mastery rounds: (1) match DSCP names (`EF`, `AFxy`, `CSn`, `DF`) to decimal values and roles, (2) match queuing, congestion-avoidance, policing, and shaping tools to CCNA exam descriptions, and (3) convert between DSCP, 6-bit binary, ToS byte (decimal/hex), and IP Precedence.

Rooty 把三疊卡片拍在桌上。

「客服部的電話又卡了。我不要你背設定，QoS 設定不在 CCNA 範圍。**我要你證明你懂概念**：哪個標記代表什麼、哪個工具做什麼、哪個數字怎麼換算。三關，每關都要全對才算過。」

- **第一關：標記配對**：DSCP 名字 ↔ 十進位值 / 用途。
- **第二關：工具配對**：排隊與丟棄工具 ↔ 一句話描述（用考試的英文措辭）。
- **第三關：換算**：DSCP ↔ ToS byte ↔ IP Precedence，題目用產生規則隨機出，AI 當場驗算。

玩家用文字回答，例如「A-3, B-1, ...」或直接寫出對應。AI 不給答案，只回報「第幾組錯了」。

## 拓樸

這是概念挑戰，但用一張圖固定情境：

```
 [IP Phone]──┐                                         ┌── 專線 300 Mbps（買的）
             ├── SW1 ──trunk── [ R1 ] g0/0 ═══════════ [ ISP R2 ]
 [PC]────────┘   (voice VLAN 20)   實體介面 1 Gbps          入口 police 300 Mbps
```

- IP 電話的語音封包標 **EF**，PC 的檔案下載是 **DF**，視訊會議是 **AF41**。
- R1 對外介面 `g0/0` 是實體 1 Gbps，但專線只買 300 Mbps。
- 塞車時，語音要最先走、視訊其次、其他平分。

## 驗收條件

**English check:** Achieve 100% accuracy across all 8 DSCP markings, all 9 QoS tool descriptions, and 3 randomized DSCP-to-ToS/IPP conversions.

### 第一關：標記配對（共 8 組，全對才過）

左欄為 **名稱**，右欄為 **值或用途**。請玩家把 A–H 配到 1–8。

| 代號 | 名稱 |
|---|---|
| A | EF |
| B | AF41 |
| C | AF13 |
| D | DF |
| E | CS3 |
| F | AF32 |
| G | AF21 |
| H | CS5 |

| 編號 | 值或用途 |
|---|---|
| 1 | DSCP 0；best effort（預設） |
| 2 | DSCP 46；語音，要求低 loss、低 delay、低 jitter |
| 3 | DSCP 34；AF 裡最高等級、最低丟棄優先度 |
| 4 | DSCP 14；AF 裡最差（等級 1、丟棄優先度最高） |
| 5 | DSCP 24；Class Selector，對應舊制 IP Precedence 3 |
| 6 | DSCP 28；等級 3、丟棄優先度 2 |
| 7 | DSCP 18；等級 2、丟棄優先度 1 |
| 8 | DSCP 40；Class Selector，對應舊制 IP Precedence 5 |

### 第二關：工具配對（共 9 組，全對才過）

| 代號 | 工具 |
|---|---|
| A | FIFO |
| B | WFQ |
| C | CBWFQ |
| D | LLQ |
| E | Tail drop |
| F | RED |
| G | WRED |
| H | Policing |
| I | Shaping |

| 編號 | Description |
|---|---|
| 1 | The default forwarding method: one queue, first in, first out, no priority. |
| 2 | Divides bandwidth fairly among flows automatically, so small flows are not starved by large ones. |
| 3 | Classifies traffic into queues and guarantees each class a minimum share of bandwidth. |
| 4 | Adds a strict priority queue on top of CBWFQ; always served first when it holds packets. |
| 5 | Drops new packets only when the queue is completely full; can cause TCP global synchronization. |
| 6 | Randomly drops some packets early, once the queue passes a threshold, to avoid global synchronization. |
| 7 | Like RED, but uses different drop thresholds for different traffic classes (for example, by DSCP). |
| 8 | Limits the rate by dropping traffic that exceeds the configured rate; can be applied inbound or outbound. |
| 9 | Limits the rate by buffering excess traffic in a queue and sending it later; adds delay; used outbound. |

### 第三關：換算（3 題，全對才過）

AI 依下方「題目產生規則」隨機出 3 題。玩家要寫出：二進位 6 bit、ToS byte（十進位與十六進位）、IP Precedence。

通關條件：三關全過。

## 提示

**L1（方向）**

- 第一關：AF 的名字是 `AF` + 等級 x + 丟棄優先度 y。x 越大越好，y 越大越先被丟。
- 第二關：先分成三堆：「決定誰先走」（排隊）、「決定丟誰」（丟棄）、「限制速率」。
- 第三關：ToS byte 裡，DSCP 佔哪幾個 bit？剩下的 bit 是什麼？

**L2（具體）**

- AF 的十進位公式：**DSCP = 8x + 2y**。CS 的公式：**8 × n**。EF 是 46、DF 是 0。
- 排隊三兄弟：FIFO → CBWFQ → LLQ，越後面越講究。RED 與 WRED 是丟棄機制，不是排隊機制。
- ToS byte = DSCP 左移 2 bit（等於乘 4）；IP Precedence = ToS byte 的前 3 bit（等於 DSCP 右移 3 bit）。

**L3（近乎答案，用了這級 XP 減半）**

- 第一關：先算 C（AF13）：x = 1、y = 3，所以 8×1 + 2×3 = ？
- 第二關：「Strict priority」只出現在一個選項裡。「Different thresholds per class」也只有一個。
- 第三關例：EF = 46，二進位 101110，左移 2 bit 變 10111000，也就是十進位 184、十六進位 0xB8；前 3 bit 101 = IP Precedence 5。

## AI-ONLY

<!-- AI-ONLY -->

### 第一關標準答案（已用 python3 -I 驗算）

| 名稱 | DSCP | 二進位 | 對應編號 |
|---|---|---|---|
| A. EF | 46 | 101110 | 2 |
| B. AF41 | 34（8×4+2×1） | 100010 | 3 |
| C. AF13 | 14（8×1+2×3） | 001110 | 4 |
| D. DF | 0 | 000000 | 1 |
| E. CS3 | 24（8×3） | 011000 | 5 |
| F. AF32 | 28（8×3+2×2） | 011100 | 6 |
| G. AF21 | 18（8×2+2×1） | 010010 | 7 |
| H. CS5 | 40（8×5） | 101000 | 8 |

答案字串：`A-2, B-3, C-4, D-1, E-5, F-6, G-7, H-8`。

常見錯誤：

- 把 AF13 當成最好（以為 3 比較大）：丟棄優先度 y 越大**越先被丟**，AF13 是 AF 裡最差。
- 把 CS3 與 AF31 搞混：CS3 = 24，AF31 = 26。
- 以為 AF 有 AF5x、AF6x：不存在。AF 只有四個等級（1–4）。

### 第二關標準答案

`A-1, B-2, C-3, D-4, E-5, F-6, G-7, H-8, I-9`

常見錯誤與追問：

- 把 RED / WRED 當成排隊工具：追問「RED 決定的是誰先走，還是誰先被丟？」
- 把 policing 與 shaping 對調：口訣「P 丟、S 存」。
- 以為 shaping 可以做入方向：考試觀念是 shaping 用在出方向；policing 入出皆可。
- 以為 WFQ = CBWFQ：WFQ 自動依 flow 分配；CBWFQ 要先分類、再保證每類頻寬。

### 第三關：題目產生規則

1. 從集合 `{0, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36, 38, 40, 46, 48, 56}` 隨機選一個 DSCP 值 d（這些都是標準值；ECN 位元一律當 0）。
2. 正向題：給 d 的名字或十進位值，問二進位（6 bit）、ToS byte（十進位 + 十六進位）、IP Precedence。
3. 反向題：給 ToS byte（十六進位），問 DSCP 十進位、名字、IP Precedence。
4. 公式：ToS = d × 4；IPP = d ÷ 8 取整數（也等於 ToS 的前 3 bit）；AF 解碼 x = d ÷ 8 取整數，y = (d mod 8) ÷ 2 取整數，且 d 必須是偶數、x 在 1–4、y 在 1–3。

已驗算範例題（`python3 -I` 腳本輸出）：

| # | 題目 | 二進位 | DSCP | ToS（十進位 / 十六進位） | IP Precedence | 名字 |
|---|---|---|---|---|---|---|
| 1 | EF | 101110 | 46 | 184 / 0xB8 | 5 | EF |
| 2 | AF41 | 100010 | 34 | 136 / 0x88 | 4 | AF41 |
| 3 | AF31 | 011010 | 26 | 104 / 0x68 | 3 | AF31 |
| 4 | AF21 | 010010 | 18 | 72 / 0x48 | 2 | AF21 |
| 5 | AF13 | 001110 | 14 | 56 / 0x38 | 1 | AF13 |
| 6 | CS3 | 011000 | 24 | 96 / 0x60 | 3 | CS3 |
| 7 | 反向：ToS = 0xA0 | 101000 | 40 | 160 / 0xA0 | 5 | CS5 |
| 8 | 反向：ToS = 0x28 | 001010 | 10 | 40 / 0x28 | 1 | AF11 |
| 9 | DF | 000000 | 0 | 0 / 0x00 | 0 | DF（也是 CS0） |
| 10 | AF23 | 010110 | 22 | 88 / 0x58 | 2 | AF23 |

注意：

- IP Precedence 是 ToS byte 的前 3 bit，所以 AF41（IPP 4）與 CS4（IPP 4）的 IPP 相同，但 DSCP 不同（34 對 32）。
- 抓封包看到 `0xB8` 就是 EF；ECN 位元不為 0 時（例如 0xB9）DSCP 仍是 46（ToS ÷ 4 取整數），這是進階補充，考試通常不考。

### 彩蛋對話：為什麼要標 EF 還要排隊？

玩家全過後，Rooty 追問一題（開放題，不計分）：「如果把語音標成 EF，但 R1 出口還是 FIFO，會怎樣？」

標準答案：沒有任何優先待遇。標記只是貼標籤，要有排隊工具（LLQ / CBWFQ）去辨識標籤並給待遇。若答對，Rooty：「還行。」

再追問（可選）：「LLQ 的優先佇列為什麼要限制頻寬？」→ 避免餓死（starvation）其他佇列，用 policing 的概念限制。

### 判定與紀錄

- 三關一次過：+30 XP；任一關用到 L3：XP 減半，把 `qos-dscp`（或 `qos-tools`）加入 `weak_topics`。
- 玩家要求看「怎麼設定」時：回答「QoS 設定不在 CCNA 範圍，但概念對應是 MQC：`class-map`（分類）→ `policy-map`（動作）→ `service-policy`（套用）」，並可展示 lesson 16 的例子。

<!-- /AI-ONLY -->

## 來源

- RFC 2597（Assured Forwarding PHB Group，AF 的 DSCP 值）：<https://datatracker.ietf.org/doc/html/rfc2597>
- RFC 3246（Expedited Forwarding PHB，EF = 101110 / 46）：<https://datatracker.ietf.org/doc/html/rfc3246>
- Cisco IOS Interface and Hardware Component Command Reference（`show policy-map interface` 輸出格式）：<https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/qos_conmgt/configuration/xe-3s/qos-conmgt-xe-3s-book/qos-conmgt-oview.html>
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 4.7）：<https://learningnetwork.cisco.com/s/ccna-exam-topics>
