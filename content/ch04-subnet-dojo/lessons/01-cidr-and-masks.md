---
id: ch04-l01
title: 切地皮的藝術：Class、CIDR 與 Subnet Mask
days: [13]
videos: [bQ8sdpGQu8c]
exam: [1.6]
xp: 10
---

# 切地皮的藝術：Class、CIDR 與 Subnet Mask

## 故事鉤子

叮！歡迎來到子網道場！封包城的地政局剛宣布：「城市地址不夠用了。」可是小交我翻了翻帳本，發現有人拿了一整個 `/24`（256 個地址）只為了接兩台路由器，浪費了 252 個。路由老大 Rooty 瞪著我說：「先學會怎麼把地皮切小，再來談重新規劃。」

## 比喻

想像你買下一整棟 256 戶的大樓（一個 Class C 網路），結果只有兩個人要住。整棟大樓空著 254 戶，卻沒人能搬進來，這就是「有類別（classful）」年代的浪費。

**CIDR**（Classless Inter-Domain Routing，無類別域間路由）就像允許你「把大樓切成小套房出租」：想切 4 戶、8 戶、64 戶都可以，不用再被迫買整棟。

（比喻在此為止：真實的 subnet 切法一定是 2 的次方個地址，而且每塊的起點必須對齊它自己的大小，不像大樓可以隨便切。）

## 正式說明

### 1. 先複習：二進位 ↔ 十進位

IPv4 位址是 32 個 bit，分成 4 個 octet（八位元組），每個 octet 有 8 個 bit。每個 bit 位置的「權重」是：

```
位置:   1    2    3    4    5    6    7    8
權重: 128   64   32   16    8    4    2    1
```

把「是 1 的位置」的權重加起來就是十進位。例如：

```
10110100  =  128 + 32 + 16 + 4  =  180
203       =  128 + 64 + 8 + 2 + 1  =  11001011
113       =  64 + 32 + 16 + 1      =  01110001
```

Subnet mask 只會出現這幾種 octet 值（因為 1 一定是從左邊連續排）：

| 二進位 | 十進位 |
|---|---|
| 10000000 | 128 |
| 11000000 | 192 |
| 11100000 | 224 |
| 11110000 | 240 |
| 11111000 | 248 |
| 11111100 | 252 |
| 11111110 | 254 |
| 11111111 | 255 |

### 2. IPv4 Class（地址分級）

| Class | 第一個 octet 開頭 | 第一個 octet 範圍 | 預設 prefix | 能不能分配給裝置 |
|---|---|---|---|---|
| A | `0` | 1–126（`0` 保留；`127` 是 loopback） | /8 | 可以 |
| B | `10` | 128-191 | /16 | 可以 |
| C | `110` | 192-223 | /24 | 可以 |
| D | `1110` | 224-239 | 無 | 不行（Multicast 群播用） |
| E | `1111` | 240-255 | 無 | 不行（保留／實驗用） |

- Class A：第一個 octet 1–126，只有 126 個網路，但每個網路有 2^24 = 16,777,216 個地址（與 ch02 一致：`127.0.0.0/8` 是 loopback）。
- Class B：第一個 octet 128–191，共 2^14 = 16,384 個網路，每個 2^16 = 65,536 個地址。
- Class C：約 209 萬個網路，每個只有 2^8 = 256 個地址。

**Prefix length（前綴長度）**：`/24` 的意思是「前 24 個 bit 是網路部分，剩下是主機部分」。對應的 **subnet mask（子網路遮罩）** 就是前 24 個 bit 全是 1：`255.255.255.0`。

### 3. 為什麼要 CIDR？

有類別（classful）年代，位址依組織大小整塊配發 Class A/B/C，浪費非常嚴重：


- 兩台路由器之間的 point-to-point（點對點）連線，用 `/24`：256 − 網路位址 − 廣播位址 − 兩台路由器 = **浪費 252 個**。
- 公司只要 5000 台主機：Class C 不夠，只能拿 Class B（約 65,000 個），**浪費約 6 萬個**。

1993 年 IETF 提出 CIDR（RFC 1519，後來由 RFC 4632 取代），拿掉「A 一定 /8、B 一定 /16、C 一定 /24」的限制，位址可以用任意長度的 prefix 配發與切分，切出較小的 **subnet（子網路）**。

### 4. 主機數公式：2^h − 2

`h` = 主機位元數（host bits）= 32 − prefix。

- 可用主機數 = **2^h − 2**。
- 減 2 是因為每個 subnet 的第一個位址是 **network address（網路位址）**，最後一個是 **broadcast address（廣播位址）**，兩個都不能分配給裝置。

以 `203.0.113.0` 為例，逐步縮小（已驗算）：

| Prefix | Subnet mask | 主機位元 | 總地址 | 可用主機 |
|---|---|---|---|---|
| /24 | 255.255.255.0 | 8 | 256 | 254 |
| /25 | 255.255.255.128 | 7 | 128 | 126 |
| /26 | 255.255.255.192 | 6 | 64 | 62 |
| /27 | 255.255.255.224 | 5 | 32 | 30 |
| /28 | 255.255.255.240 | 4 | 16 | 14 |
| /29 | 255.255.255.248 | 3 | 8 | 6 |
| /30 | 255.255.255.252 | 2 | 4 | 2 |
| /31 | 255.255.255.254 | 1 | 2 | 公式算出 0（見下） |
| /32 | 255.255.255.255 | 0 | 1 | 公式算出 −1（見下） |

### 5. 特例：/31 與 /32

- `/30`：剛好給點對點連線，4 個地址：網路、兩台路由器、廣播，浪費 0 個。
- `/31`：套用公式算出 0 個可用，**但** RFC 3021 規定：在**點對點連線**上，/31 的兩個位址都當成主機位址使用（沒有網路位址與廣播位址），所以可以直接給兩台路由器（`203.0.113.0` 與 `203.0.113.1`）。Cisco IOS 長期支援在點對點介面上設定 /31（版本細節見文末來源，以你使用的平台文件為準）。/31 只適用點對點連線，不能用在有多台主機的區網。
- 考試的傳統答案：題目問「兩台設備的連線要用哪個 prefix」，預設以 `/30`（2 個可用位址）計算；除非題目明確提到 RFC 3021 或 /31，否則用 /30。本章的 VLSM 題一律用 /30。
- `/32`：整個位址都是網路部分，沒有主機位元，只代表**單一位址**；之後會用在 loopback 與指向單一主機的 host route（ch03 已出現 routing table 的 `L` 路由就是 /32）。不要拿它當一般區網的 prefix。

### 6. 第一次切地皮：4 個子網各 45 台主機

手上有 `192.168.1.0/24`，要切 4 個等大的 subnet，每個至少容納 45 台主機（含路由器自己的位址）。從主機位元少的 prefix 往多的試：

- `/27`：2^5 − 2 = 30，不夠。
- `/26`：2^6 − 2 = **62**，夠了。

所以用 `/26`。4 個子網（已用 `python3 -I` 驗算）：

| Subnet | 網路位址 | 可用範圍 | 廣播位址 |
|---|---|---|---|
| 1 | 192.168.1.0/26 | .1 - .62 | 192.168.1.63 |
| 2 | 192.168.1.64/26 | .65 - .126 | 192.168.1.127 |
| 3 | 192.168.1.128/26 | .129 - .190 | 192.168.1.191 |
| 4 | 192.168.1.192/26 | .193 - .254 | 192.168.1.255 |

規律：**下一個子網的網路位址 = 上一個廣播位址 + 1**。（這個規律明天會變成速算法。）

## 考試會怎麼考

1. 給 prefix 求 subnet mask，或反過來（例如 `/27` ↔ `255.255.255.224`）。
2. 求某 prefix 的可用主機數（記得 −2）。
3. 「需要 N 台主機，最小的 prefix 是多少？」：往主機位元多的方向找第一個夠用的。
4. 陷阱：問「總地址數」還是「可用主機數」。`/26` 是 64 個地址，但只有 62 個可分配。
5. 陷阱：`/31` 在點對點連線上合法，不要因為公式算出 0 就說它不能用。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| CIDR (Classless Inter-Domain Routing) | 無類別域間路由 | A system that removes the fixed Class A/B/C prefix lengths and allows any prefix length. |
| prefix length | 前綴長度 | The number of leading bits in an IPv4 address that identify the network. |
| subnet mask | 子網路遮罩 | A 32-bit value whose 1s mark the network portion of an address. |
| network address | 網路位址 | The first address of a subnet, with all host bits set to 0; it cannot be assigned to a host. |
| broadcast address | 廣播位址 | The last address of a subnet, with all host bits set to 1; it cannot be assigned to a host. |
| usable host addresses | 可用主機位址 | 2^h − 2, where h is the number of host bits. |
| point-to-point link | 點對點連線 | A link that connects exactly two devices, such as two routers. |

## 記憶口訣

「**2 的 h 次方，扣掉頭尾**」：頭是網路位址，尾是廣播位址。
Mask 的 octet 值：**128、192、224、240、248、252、254、255**，每次多一個 1。

## Check-in

**Q1.** What is the subnet mask of a /27 network, and how many usable host addresses does each /27 subnet provide?
A. 255.255.255.192 / 62　B. 255.255.255.224 / 30　C. 255.255.255.240 / 14　D. 255.255.255.224 / 32

**Q2.** A department needs a subnet for 100 hosts. Which prefix length is the smallest subnet that satisfies the requirement?
A. /24　B. /25　C. /26　D. /27

**Q3.** Which statement explains why a /31 prefix can be used on a point-to-point link between two routers (RFC 3021) but not on a typical LAN with PCs?
A. A /31 has no usable addresses on any link　B. A point-to-point link needs no network or broadcast address, so both addresses can be host addresses　C. A /31 is reserved for loopback interfaces only　D. A LAN needs a default gateway and a /31 cannot hold one

<!-- AI-ONLY -->
**Q1** 答案：B。中文大意：/27 的 mask 與每個子網可用主機數？/27 ＝ 255.255.255.224，主機位元 5，2^5 − 2 = 30。A 是 /26（62 台）、C 是 /28（14 台）、D 把 −2 漏掉了。

**Q2** 答案：B。中文大意：100 台主機最小要用哪個 prefix？/26 只有 2^6 − 2 = 62 台不夠；/25 有 2^7 − 2 = 126 台，夠用。/24 也夠但不是「最小」。

**Q3** 答案：B。中文大意：為什麼 /31 能用在路由器之間的點對點連線、卻不能用在有 PC 的區網？LAN 需要網路位址與廣播位址（例如 ARP 廣播），/31 只有 2 個位址，扣掉就沒了；點對點連線只有兩端，RFC 3021 允許兩個位址都當主機位址。D 錯：/31 不能用在 LAN 的原因是位址數，不是 gateway 本身。
<!-- /AI-ONLY -->

## 來源

- RFC 3021《Using 31-Bit Prefixes on IPv4 Point-to-Point Links》（2000）— https://www.rfc-editor.org/rfc/rfc3021 （/31 兩個位址皆為主機位址；directed broadcast 不適用）
- RFC 4632《CIDR: The Internet Address Assignment and Aggregation Plan》（BCP 122，取代 RFC 1519）— https://www.rfc-editor.org/rfc/rfc4632 ；RFC 1519（1993）— https://www.rfc-editor.org/rfc/rfc1519
- IOS 支援 /31：Cisco Community 討論指出「IOS 長期允許點對點介面用 /31」（二手來源；"12.2(2)T" 的版本說法未能在官方文件確認，故正文不寫版本）— https://community.cisco.com/t5/switching/when-and-why-we-use-31-subnet/m-p/1642783
- Class 範圍、2^N−2、private 位址：見 ch02 lesson 04／05。計算結果以 `python3 -I` + `ipaddress` 驗算。
