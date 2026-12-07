---
id: ch04-l04
title: VLSM：大的先放，小的見縫插針
days: [15]
videos: [z-JqCedc9EI]
exam: [1.6]
xp: 10
---

# VLSM：大的先放，小的見縫插針

## 故事鉤子

叮！封包城東京分公司與多倫多分公司要共用同一個 `192.168.1.0/24`。東京 A 區要 110 台、多倫多 B 區要 45 台...小交算了一下：如果每個子網都切一樣大，根本塞不下。路由老大 Rooty 敲敲桌子：「那就別一樣大。」

## 比喻

整理行李箱：你不會先把襪子塞進去再硬塞大外套，而是**先放最大件的（外套、鞋子），再把小東西塞進縫隙**。VLSM（Variable-Length Subnet Masks，可變長度子網路遮罩）就是這個邏輯：每個子網依需求用不同大小的 mask。

（比喻在此為止：行李箱沒有「必須對齊」的限制，子網有。）

## 正式說明

### 1. FLSM vs VLSM

- **FLSM**（Fixed-Length Subnet Masks，固定長度遮罩）：所有子網同一個 prefix，例如 `/24` 切 4 個 `/26`。簡單，但需求大小差很多時會浪費或不夠用。
- **VLSM**：不同子網用不同 prefix，更省地址。

情境：`192.168.1.0/24` 要供 5 個網路：東京 A（110 台）、東京 B（8 台）、多倫多 A（29 台）、多倫多 B（45 台），加上兩台路由器之間的點對點連線。
如果用 FLSM，5 個子網要借 3 bit → `/27`，每個只有 30 台。東京 A 與多倫多 B 塞不下。

### 2. VLSM 步驟

1. 把所有網路**依需求由大到小排序**。
2. 從位址空間的**起點**開始，第一個（最大的）先分配：找出能容納的最小 prefix（2^h − 2 ≥ 需求）。
3. 它的廣播位址 + 1 = **下一個子網的網路位址**。
4. 對下一個（第二大）重複：算 prefix、算範圍，再接下去。
5. 直到全部分配完。每一個網路位址都必須對齊該子網 block size 的倍數（照順序大到小放，自然就對齊）。

### 3. 實際演練（已用 `python3 -I` + `ipaddress` 驗算）

| 順序 | 網路 | 需求 | 主機位元 | Prefix | 網路位址 | 廣播位址 | 可用範圍 | 可用數 |
|---|---|---|---|---|---|---|---|---|
| 1 | 東京 A | 110 | 7 | /25 | 192.168.1.0 | 192.168.1.127 | .1 - .126 | 126 |
| 2 | 多倫多 B | 45 | 6 | /26 | 192.168.1.128 | 192.168.1.191 | .129 - .190 | 62 |
| 3 | 多倫多 A | 29 | 5 | /27 | 192.168.1.192 | 192.168.1.223 | .193 - .222 | 30 |
| 4 | 東京 B | 8 | 4 | /28 | 192.168.1.224 | 192.168.1.239 | .225 - .238 | 14 |
| 5 | 點對點 | 2 | 2 | /30 | 192.168.1.240 | 192.168.1.243 | .241 - .242 | 2 |

用到 `192.168.1.243` 為止，`192.168.1.244 - 255` 還有空間可以成長。

各格計算：
- 東京 B 要 8 台：`/29` 只有 6 台可用（2^3 − 2），不夠；要 `/28`（14 台）。**「8 台」不等於「8 個地址」**，要把網路與廣播位址算進去。
- 點對點：2 台設備的連線用 `/30`（2 個可用位址）。`/31`（RFC 3021）在點對點連線上技術上可行（見 lesson 01），但傳統算法與本章題目一律用 `/30`；若題目明確提到 RFC 3021 或 /31 才用 /31。

### 4. 為什麼是「大的先放」？

每個子網的網路位址必須是自己 block size 的倍數。小的先放會讓大的子網被迫跳到下一個對齊點，中間留下縫隙。以這題倒過來放（`/30` 先）：點對點放 `.0 - .3`，東京 B（`/28`）只能從 `.16` 開始，`.4 - .15` 白白空著；多倫多 A 在 `.32`、多倫多 B 在 `.64`，最後東京 A（`/25`）被擠到 `.128`。這題剛好塞得進 `/24`，但中間 12 個位址成了碎片、無法再用；需求再多一點就會塞不下。大的先放，沒用到的空間集中在尾端（`.244 - .255`），還能再切。（已驗算）

## 考試會怎麼考

1. 「依需求順序分配 VLSM 子網」：給一個 `/24` 與幾個網路的主機數，要你寫每個子網的網路位址與 prefix。
2. 「哪個分配方式是錯的？」：子網重疊、網路位址沒對齊 block size、或空間不夠。
3. 「為什麼要用 VLSM？」：更有效率地使用地址空間。
4. 陷阱：需求「8 台主機」要用 `/28`，不是 `/29`。
5. 陷阱：**從最大的子網開始分配**，不是從最小或按題目給的順序。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| VLSM (Variable-Length Subnet Masks) | 可變長度子網遮罩 | Dividing a network into subnets that use different prefix lengths. |
| FLSM (Fixed-Length Subnet Masks) | 固定長度子網遮罩 | Dividing a network into equal-size subnets with one prefix length. |
| address space | 位址空間 | The block of addresses assigned to you, from which subnets are carved. |
| largest-first allocation | 由大到小分配 | Assign the subnet with the most hosts first, at the start of the address space. |
| /30 for a point-to-point link | 點對點用 /30 | The traditional prefix for a link that needs two usable addresses. |

## 記憶口訣

「**大的先放，接著 +1**」：每個子網的廣播位址加 1 就是下一個子網的網路位址。

## Check-in

**Q1.** A VLSM design splits 172.16.5.0/24 into a 60-host LAN, a 20-host LAN and a point-to-point link (allocated largest first). Which allocation is correct?
A. 172.16.5.0/26, 172.16.5.64/27, 172.16.5.96/30　B. 172.16.5.0/25, 172.16.5.128/26, 172.16.5.192/30　C. 172.16.5.0/27, 172.16.5.32/26, 172.16.5.96/30　D. 172.16.5.0/26, 172.16.5.64/27, 172.16.5.92/30

**Q2.** A LAN needs exactly 30 usable host addresses (router interface included). Which prefix is the best fit?
A. /26　B. /27　C. /28　D. /29

**Q3.** Why should a VLSM design allocate the largest subnet first?
A. Larger subnets use a different routing protocol　B. Subnets must start on a multiple of their block size, so placing large blocks first avoids alignment gaps and overlaps　C. A router cannot route to a small subnet before a large one is defined　D. Broadcast addresses must be unique across all subnets

<!-- AI-ONLY -->
先用腳本驗算：60 台 → 2^6 − 2 = 62 → /26；20 台 → 2^5 − 2 = 30 → /27；2 台 → /30。

**Q1** 答案：A。中文大意：依 VLSM 由大到小分配 60 台、20 台、點對點，哪組正確？
1. 60 台：`172.16.5.0/26`（廣播 `.63`）
2. 20 台：`172.16.5.64/27`（廣播 `.95`）
3. 點對點：`172.16.5.96/30`（廣播 `.99`）

B 每個 prefix 都太大（浪費，不是最小）；C 的 `172.16.5.32/26` 網路位址不是 64 的倍數（腳本回報 host bits set），且與第一個子網重疊；D 的 `172.16.5.92/30`（.92–.95）與 `172.16.5.64/27`（.64–.95）重疊。

**Q2** 答案：B。中文大意：剛好 30 台可用主機該用哪個 prefix？/27 恰好 2^5 − 2 = 30，夠用；/26 太浪費；/28 只有 14 台不夠。注意這是剛好用完、沒有成長空間，但題目要求的是最小可行 prefix。

**Q3** 答案：B。中文大意：為什麼 VLSM 要從最大的子網開始？網路位址必須對齊自身 block size 的倍數；先放大的不會被對齊限制擠出縫隙或重疊，剩下的空間集中在尾端可再切。其他選項都不是技術事實。
<!-- /AI-ONLY -->


## 來源

- VLSM 計算以 `python3 -I` + `ipaddress` 逐列驗算；可變長度 prefix 屬於 CIDR 的應用，RFC 4632 — https://www.rfc-editor.org/rfc/rfc4632
- /31 點對點：RFC 3021 — https://www.rfc-editor.org/rfc/rfc3021
