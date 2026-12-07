---
id: ch03-c05
type: scenario
xp: 30
videos: [4YrYV2io3as, bfsEqDeHbpI]
topics: [life-of-a-packet, arp, encapsulation, l2-vs-l3, default-gateway, mac-address, ttl]
---

## 任務

**Rooty：** 「封包不會迷路，迷路的是你。給你一張地圖和每個介面的 MAC 尾碼，告訴我：封包走在每一段路上時，信封（L3）和貨運單（L2）上各寫什麼。」

English task: *Identify the source and destination MAC addresses on each link and the source and destination IP addresses of a packet traveling from PC1 to PC4, and explain why only the Layer 2 addresses change at each hop.*

這是 Day 12 Lab 的紙上版（原版在 Packet Tracer 用 Simulation mode 驗證）。共三題：

1. **Q1**：PC1 pings PC4. Determine the source / destination MAC on each of links A–F, and the L3 source / destination IP.
2. **Q2**：PC1 pings PC3 (same subnet). Determine the MACs on links A and B.
3. **Q3**：Reverse it: PC4 pings PC1. Answer A–F again.

## 拓樸

```
 PC1 ──A── SW1 ──B── R1 ──C── R2 ──D── R3 ──E── SW2 ──F── PC4
  │ 1111        aaaa(g0/0)  bbbb(g0/1) cccc(g0/0) dddd(g0/1) eeee(g0/0) ffff(g0/1)      4444
 PC3 (3333) 也接在 SW1
```

| 設備 / 介面 | IP | MAC（只寫最後 4 碼） |
|---|---|---|
| PC1 | 192.168.1.1/24（gateway 192.168.1.254） | 1111 |
| PC3 | 192.168.1.3/24 | 3333 |
| R1 g0/0（接 SW1） | 192.168.1.254/24 | aaaa |
| R1 g0/1 | 192.168.12.1/24 | bbbb |
| R2 g0/0 | 192.168.12.2/24 | cccc |
| R2 g0/1 | 192.168.23.2/24 | dddd |
| R3 g0/0 | 192.168.23.3/24 | eeee |
| R3 g0/1（接 SW2） | 192.168.3.254/24 | ffff |
| PC4 | 192.168.3.1/24（gateway 192.168.3.254） | 4444 |

路由已設好（不用你設）：R1、R2 有去 192.168.3.0/24 的 static，R2、R3 有回 192.168.1.0/24 的 static，R3 直連 192.168.3.0/24。

> 真實 MAC 有 12 個十六進位字元，這裡只寫尾碼。注意：不要把 `ffff` 當成廣播 MAC（廣播是 `ffff.ffff.ffff`）。

## 驗收條件

1. Q1: all six (src MAC, dst MAC) pairs for A–F are correct, and the player states whether the L3 source and destination IPs change along the path.
2. Q2: links A and B are correct, and the player explains why the destination MAC is not the default gateway this time.
3. Q3: all six links A–F (reverse direction) are correct.
4. The player answers two follow-up questions:
   - On the first ping (all ARP tables empty), how many ARP request / reply exchanges occur along the path?
   - What TTL does the ICMP echo reply have when it arrives at PC1? (Assume PC4 is Windows with an initial TTL of 128.)

## 提示

**L1（方向）：** 先問自己：這一段的兩端，是哪兩個「介面」在交棒？L2 位址只看「這一段」兩端；L3 位址看「整趟旅程」兩端。switch 不算交棒者。

**L2（具體）：** 遠端目的地 → PC 把 frame 送給 default gateway 的 MAC。每過一台 router，source MAC 變成該 router 的出口介面，destination MAC 變成下一跳的入口介面。PC 與 switch 之間（A、B）、switch 與 router 之間（E、F）的 MAC 相同。

**L3（近乎答案）：** C 段是 (bbbb → cccc)，D 段是 (dddd → eeee)。其他段請用同樣的規則自己推。

## AI-ONLY

### Q1 標準答案（PC1 → PC4，L3 全程 src 192.168.1.1、dst 192.168.3.1，不變）

| 段 | 位置 | src MAC | dst MAC | 說明 |
|---|---|---|---|---|
| A | PC1 → SW1 | 1111 | aaaa | 目的在遠端，dst MAC = default gateway（R1 g0/0） |
| B | SW1 → R1 | 1111 | aaaa | switch 不改 frame |
| C | R1 → R2 | bbbb | cccc | R1 重新封裝，src = 出口 g0/1，dst = 下一跳 R2 g0/0 |
| D | R2 → R3 | dddd | eeee | R2 重新封裝 |
| E | R3 → SW2 | ffff | 4444 | R3 直連 192.168.3.0/24，dst MAC 直接是 PC4 |
| F | SW2 → PC4 | ffff | 4444 | switch 不改 frame |

只有 E、F 這兩段，L3 目的（PC4）與 L2 目的（PC4）是同一台設備。

### Q2 標準答案（PC1 → PC3，同一個 192.168.1.0/24）

| 段 | 位置 | src MAC | dst MAC |
|---|---|---|---|
| A | PC1 → SW1 | 1111 | 3333 |
| B | SW1 → PC3 | 1111 | 3333 |

同網段不經過 gateway，PC1 直接 ARP 問 192.168.1.3 的 MAC，R1 不參與。

### Q3 標準答案（PC4 → PC1，L3 全程 src 192.168.3.1、dst 192.168.1.1）

| 段 | src MAC | dst MAC |
|---|---|---|
| F（PC4 → SW2） | 4444 | ffff |
| E（SW2 → R3） | 4444 | ffff |
| D（R3 → R2） | eeee | dddd |
| C（R2 → R1） | cccc | bbbb |
| B（R1 → SW1） | aaaa | 1111 |
| A（SW1 → PC1） | aaaa | 1111 |

規則：回程時每一段的 src 與 dst MAC 都「對調成這一段反方向的兩端」，不是把整張表倒過來抄。

### 延伸問題答案

- **ARP 組數：** 4 組。PC1→R1（問 192.168.1.254）、R1→R2（問 192.168.12.2）、R2→R3（問 192.168.23.3）、R3→PC4（問 192.168.3.1）。ARP request 的 dst MAC 是 `FFFF.FFFF.FFFF`（broadcast），reply 是 unicast。回程若 ARP table 未過期則不需要再 ARP。
- **TTL：** 回程 echo reply 經過 R3、R2、R1 三台 router，128 − 3 = 125。（去程 echo request 到 PC4 時也是 128 − 3 = 125。）

### 如何用指令驗證（玩家想驗證時才給）

- PC（Windows）：`ipconfig /all` → Physical Address。
- Router：`show interface g0/0` → `address is ...`。若看到後面括號有 `bia ...`，那是出廠位址；實驗中 MAC 可能被 `mac-address` 指令改過。
- 看 router 學到誰的 MAC：`show ip arp`；看 switch：`show mac address-table`。

### 常見錯誤

| 玩家答 | 修正 |
|---|---|
| C 段 dst MAC = 4444 | 把最終目的當成每段的 L2 目的。ARP 問的是下一跳。 |
| B 段 src MAC = SW1 的 MAC | switch 不改 frame，也不做 ARP；src 仍是 1111。 |
| Q1 的 C 段 dst IP 是 192.168.12.2 | L3 目的全程是 PC4 192.168.3.1，只有 L2 逐跳換。 |
| Q2 的 dst MAC = aaaa | 同網段不用 gateway。 |
| 把 ffff 當成 broadcast | broadcast 是 12 個 f（ffff.ffff.ffff），這裡 ffff 只是 R3 g0/1 的 MAC 尾碼。 |

### 通關話術

「你說得出 E 段是唯一一段『信封收件人』和『貨運單收件人』是同一個人。還行。」
