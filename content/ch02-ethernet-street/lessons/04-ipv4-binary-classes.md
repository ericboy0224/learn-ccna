---
id: ch02-l04
title: IPv4 位址、二進位與 Class A/B/C
days: [7]
videos: [3ROdsfEUuhs]
exam: [1.6]
xp: 10
---

## 故事鉤子

乙太街的交換器只認 MAC，但要送到「別條街」就得靠 IP。Rooty 把一張寫著 `192.168.1.254` 的紙條拍在桌上：「這串數字，電腦其實看到的是 32 個 0 和 1。你連它怎麼切都不會，就別想當網管。」

## 比喻

叮！IP 位址像**「縣市＋門牌」**的完整地址：前半段（網路部分）是「哪條街」，後半段（主機部分）是「幾號房」。同一條街的所有人，前半段一模一樣，只有門牌不同。`/24` 就是在說：「地址前 24 個 bit 是街名，剩下的是門牌。」

二進位則像**八個燈泡的開關**：由左到右每顆燈代表 128、64、32、16、8、4、2、1，亮的就加起來。

## 正式說明

**IPv4 位址** = 32 bits = 4 個 **octet**（八位元組，每個 8 bits），寫成「點分十進位」（dotted decimal），每個 octet 範圍 0–255。

**Binary ↔ Decimal 轉換**：

| 位權 | 128 | 64 | 32 | 16 | 8 | 4 | 2 | 1 |
|---|---|---|---|---|---|---|---|---|
| 192 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| 168 | 1 | 0 | 1 | 0 | 1 | 0 | 0 | 0 |
| 254 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 0 |

- 二進位→十進位：把亮燈（1）的位權相加。`10001111` = 128 + 8 + 4 + 2 + 1 = **143**。
- 十進位→二進位：由 128 開始能扣就扣，扣得動寫 1、扣不動寫 0。例：221 → 128（剩 93）→ 64（剩 29）→ 32 不行（0）→ 16（剩 13）→ 8（剩 5）→ 4（剩 1）→ 2 不行（0）→ 1。得 `11011101`。
- 8 bits 最小是 0、最大是 255。

`192.168.1.254` = `11000000.10101000.00000001.11111110`。

**Prefix length（前綴長度）與 netmask（子網路遮罩）**：`/24` 表示前 24 bits 是網路部分；等價的寫法是遮罩 `255.255.255.0`（網路部分全 1、主機部分全 0）。Cisco 設備設定時用遮罩，文件常寫 `/24`。

**Classful 分類**（看第一個 octet 的開頭 bits）：

| Class | 開頭 bits | 第一個 octet 範圍 | 預設前綴／遮罩 | 用途 |
|---|---|---|---|---|
| A | `0` | 0–127（實用 1–126） | /8　255.0.0.0 | 少數大網路，每網約 1,677 萬個主機 |
| B | `10` | 128–191 | /16　255.255.0.0 | 中型網路，每網 65,534 台 |
| C | `110` | 192–223 | /24　255.255.255.0 | 小型網路，每網 254 台 |
| D | `1110` | 224–239 | － | Multicast（群播） |
| E | `1111` | 240–255 | － | 實驗用保留 |

- Class A 的 **127.0.0.0–127.255.255.255 是 loopback**（回送位址）：送給它的封包不出網卡，直接回到本機網路堆疊，用來測試本機。`ping 127.0.0.1` 通表示本機 TCP/IP 堆疊正常。
- 每個網路中：主機部分**全 0** = **Network address**（網路位址，代表整個網路本身）；主機部分**全 1** = **Broadcast address**（廣播位址，送給網路裡所有主機）。兩者都**不能**指派給主機，所以可用主機數 = 2^(主機位元數) − 2。Class C：2^8 − 2 = 254。
- 以 `192.168.1.0/24` 為例：網路位址 `192.168.1.0`、可用 `192.168.1.1`–`192.168.1.254`、廣播 `192.168.1.255`。
- 送到廣播 IP（如 192.168.1.255）的封包，外面的 Ethernet frame 目的 MAC 是 `FFFF.FFFF.FFFF`。
- 路由器隔開廣播：廣播不會跨過路由器；交換器則不會。

## 指令與輸出

在 PC 上測 loopback（Windows 與 Linux 輸出略有不同，觀念相同）：

```
C:\> ping 127.0.0.1

Pinging 127.0.0.1 with 32 bytes of data:
Reply from 127.0.0.1: bytes=32 time<1ms TTL=128
Reply from 127.0.0.1: bytes=32 time<1ms TTL=128
```

## 考試會怎麼考

1. **「Class A/B/C 的第一個 octet 範圍？」** 1–126 / 128–191 / 192–223；224–239 是 D（multicast）；240–255 是 E。127 不屬於一般 A 類用途。
2. **網路位址／廣播位址／可用主機**：`172.16.0.0/16` 的廣播是 `172.16.255.255`。
3. **binary↔decimal 速算題**：記住 128, 64, 32, 16, 8, 4, 2, 1，以及 `11111111`=255、`11111110`=254、`11111000`=248、`11110000`=240。
4. 陷阱：**主機數要減 2**；`/24` 的 256 個位址只有 254 個可指派。
5. 陷阱：廣播 IP 的 frame，目的 MAC 是全 F，**不是**全 0。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| Octet | 八位元組 | A group of 8 bits; an IPv4 address has four octets. |
| Dotted decimal | 點分十進位 | The human-readable notation of an IPv4 address, such as 192.168.1.254. |
| Prefix length / netmask | 前綴長度／子網路遮罩 | Indicates how many leading bits (1s) of the address are the network portion. |
| Network address | 網路位址 | The address whose host bits are all 0; it identifies the network and cannot be assigned to a host. |
| Broadcast address | 廣播位址 | The address whose host bits are all 1; packets sent to it reach all hosts in the network. |
| Loopback | 回送位址 | 127.0.0.0/8; traffic sent to it is processed by the local device's own network stack. |
| Classful addressing | 有類別定址 | Classes A, B and C use /8, /16 and /24 by default, determined by the leading bits of the first octet. |
| Multicast (Class D) | 群播（D 類） | The 224.0.0.0-239.255.255.255 range used for one-to-many traffic. |

## 記憶口訣

位權：**128 64 32 16 8 4 2 1**（每顆燈是右邊的兩倍）。
Class 邊界：**127 → 191 → 223 → 239**（A 到 127、B 到 191、C 到 223、D 到 239）。
「**全 0 是街名，全 1 是廣播**」。

## Check-in

**Q1.** Convert `10001111` to decimal and `207` to an 8-bit binary number.

**Q2.** `172.20.5.9` belongs to which address class, and what is its default mask?
A. Class A, 255.0.0.0　B. Class B, 255.255.0.0　C. Class B, 255.255.255.0　D. Class C, 255.255.255.0

**Q3.** For the classful network `192.168.1.0/24`, what are the broadcast address and the number of usable host addresses?

<!-- AI-ONLY -->
**Q1** 答案：143；207 = `11001111`（128+64+8+4+2+1）。
中文大意：把 10001111 轉十進位，把 207 轉 8 位元二進位。
**Q2** 答案：B（Class B 的第一個 octet 為 128–191，預設 /16＝255.255.0.0）。
中文大意：172.20.5.9 屬於哪個 class，預設遮罩是什麼？
**Q3** 答案：廣播位址 192.168.1.255；可用主機 254（256 − 2）。若玩家答 256，提醒網路位址與廣播位址不能指派。
中文大意：192.168.1.0/24 的廣播位址與可用主機數？
<!-- /AI-ONLY -->

## 來源

- Classful 位址與 loopback 127.0.0.0/8：RFC 791 — https://www.rfc-editor.org/rfc/rfc791；RFC 1122 §3.2.1.3 — https://www.rfc-editor.org/rfc/rfc1122
- Classful 範圍與網路／主機計算以 `python3 -I`（`ipaddress` 模組）驗算。
