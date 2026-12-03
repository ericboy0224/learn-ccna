---
id: ch09-c01
title: 守衛的暗號：Wildcard 速算
type: calc
xp: 30
topics: [wildcard-mask, acl-matching, summarization]
---

## 任務

**English task:** Complete five consecutive wildcard mask and ACL matching calculations without lookup tables—converting prefixes to wildcard masks, determining true matched ranges (including unaligned start addresses), summarizing ranges with minimum ACEs, and tracing top-down ACL packet matches.

Rooty 把一疊「守衛交接單」拍在桌上：「每張單子上寫的暗號（wildcard mask）都有一個錯，你要在不查表的情況下，把它們全算對。五題連對才算過關。」

挑戰分三種題型輪流出（共 5 題，由 AI 依下方 AI-ONLY 規則出題）：

1. **給網段，求 wildcard 與涵蓋範圍**
2. **給 `位址 + wildcard`，求實際涵蓋的位址範圍**（含起點沒對齊的陷阱）
3. **給一段連續位址，用「最少 ACE」涵蓋它**，寫出每條 ACE 的位址與 wildcard

另有加分題：給一份 ACL 與封包，判斷 permit 還是 deny、命中第幾條。

## 拓樸

無實體拓樸，只有 ACL 的比對邏輯：

```
 封包來源 ──▶ [ACL: ACE10 ▶ ACE20 ▶ ACE30 ▶ implicit deny] ──▶ permit / deny
```

## 驗收條件

**English check:** Answer 5 consecutive wildcard/ACL questions accurately while showing calculation steps (such as `255.255.255.255 - mask` and bit-alignment zeroing) and citing the exact matching ACE sequence number or implicit deny.

- 連續答對 5 題（每題要同時給出 wildcard 與範圍／ACE 數，只猜一半不算）。
- 計算要寫出過程（例如 `255.255.255.255 − 255.255.252.0 = 0.0.3.255`），不是只報答案。
- 判斷封包題要說明命中**第幾條 ACE**或是 **implicit deny**。

## 提示

- **L1（方向）**：wildcard 的 0 代表「要對上」，1 代表「不管」。先找出有變動的那個八位元，區塊大小是多少？
- **L2（公式）**：wildcard = `255.255.255.255 −` 子網遮罩；起點先把「不管」的 bit 歸零，得到真正的起點。
- **L3（骨架）**：用最少 ACE 時，先找起點開始最大的對齊區塊（大小是 2 的次方，起點是它的倍數），涵蓋後剩下的再重複。

## AI-ONLY

<!-- AI-ONLY -->

### 題目產生規則

- **型 A（網段 → wildcard / 範圍）**：隨機選前綴長度 /8 到 /30，選一個「網路位址」使其為區塊大小的倍數。答案：wildcard = `255.255.255.255 −` mask；範圍 = 網路位址 ~ 廣播位址。
- **型 B（位址+wildcard → 範圍）**：wildcard 取 `0.0.(2^k − 1).255` 或 `0.0.0.(2^k − 1)`，**一半題故意讓起點不對齊**。答案：起點 = 位址 AND (NOT wildcard)；終點 = 起點 OR wildcard。
- **型 C（最少 ACE）**：給 `起點 ~ 終點`，終點必須是某區塊的最後一個位址。答案：用最大對齊區塊貪心切割；ACE 數 = 區塊數。
- **型 D（ACL 判斷）**：給 3–4 條 ACE 與 3–5 個封包，依 top-down 與 implicit deny 判斷。
- 每題給出前，先用 `python3 -I` 或心算雙重驗算：網路位址必為區塊大小的倍數。

### 已驗算範例（均經 `python3 -I` 驗證）

| # | 型 | 題目 | 答案 |
|---|---|---|---|
| 1 | A | `10.20.30.0/26` | wildcard `0.0.0.63`；範圍 `10.20.30.0 – 10.20.30.63` |
| 2 | A | `172.20.64.0/18` | wildcard `0.0.63.255`；範圍 `172.20.64.0 – 172.20.127.255` |
| 3 | A | `192.168.100.128/25` | wildcard `0.0.0.127`；範圍 `192.168.100.128 – 192.168.100.255` |
| 4 | A | `10.8.0.0/13` | wildcard `0.7.255.255`；範圍 `10.8.0.0 – 10.15.255.255` |
| 5 | B | `172.16.20.0 0.0.3.255` | `172.16.20.0 – 172.16.23.255`（對齊，/22） |
| 6 | B | `10.10.5.0 0.0.3.255` | 起點被歸零：`10.10.4.0 – 10.10.7.255` |
| 7 | C | `192.168.8.0 – 192.168.15.255` | **1 條**：`192.168.8.0 0.0.7.255`（/21） |
| 8 | C | `10.1.4.0 – 10.1.11.255` | **2 條**：`10.1.4.0 0.0.3.255` 與 `10.1.8.0 0.0.3.255` |
| 9 | C | `172.16.0.0 – 172.16.31.255` | **1 條**：`172.16.0.0 0.0.31.255`（/19） |

### 型 D 範例（Standard ACL）

```
10 permit 192.168.10.0 0.0.0.127
20 deny   192.168.10.0 0.0.0.255
30 permit any
```

| 來源 | 結果 |
|---|---|
| 192.168.10.100 | permit（10） |
| 192.168.10.127 | permit（10，/25 的最後一個位址） |
| 192.168.10.128 | deny（20） |
| 192.168.10.200 | deny（20） |
| 192.168.11.5 | permit（30） |

### 型 D 範例（Extended ACL）

```
10 deny   tcp 10.1.0.0 0.0.255.255 host 172.16.0.10 eq 22
20 permit tcp 10.1.0.0 0.0.255.255 172.16.0.0 0.0.0.255 range 20 25
30 deny   icmp any 172.16.0.0 0.0.0.255
40 permit ip any any
```

| 封包 | 結果 |
|---|---|
| TCP 10.1.5.5:40000 → 172.16.0.10:22 | deny（10） |
| TCP 10.1.5.5:40000 → 172.16.0.11:22 | permit（20，port 22 在 20–25 內） |
| TCP 10.1.5.5:40000 → 172.16.0.11:80 | permit（40，沒命中 10/20/30） |
| ICMP 10.2.2.2 → 172.16.0.50 | deny（30） |
| ICMP 10.2.2.2 → 172.16.9.50 | permit（40） |
| TCP 10.2.2.2:40000 → 172.16.0.11:22 | permit（40，來源不在 10.1.0.0/16） |

### 常見錯誤

- 把 /26 寫成 `0.0.0.26`：忘了 wildcard = 區塊大小 − 1 = 63。
- 範例 6 沒歸零起點，直接說涵蓋 `10.10.5.0 – 10.10.8.255`。
- 範例 8 想用一條 `10.1.4.0 0.0.7.255`：`10.1.4.0` 不是 8 的倍數，起點被歸零成 `10.1.0.0`，實際涵蓋 `10.1.0.0 – 10.1.7.255`，不是題目要的範圍。
- 以為 ACL 會先比對「最精確」的規則。

<!-- /AI-ONLY -->
