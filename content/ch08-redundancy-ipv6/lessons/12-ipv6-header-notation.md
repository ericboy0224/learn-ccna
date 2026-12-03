---
id: ch08-l12
title: IPv6 標準寫法與 40 byte 的簡潔 Header
days: [33]
videos: [rwkHfsWQwy8]
exam: [1.8]
xp: 10
---

# IPv6 標準寫法與 40 byte 的簡潔 Header

## 故事鉤子

叮！Rooty 今天先糾正一件事：「之前我們寫 IPv6 位址，大小寫混著用。其實有標準，叫 RFC 5952。」接著他拿出 IPv4 header 和 IPv6 header 並排：「看，哪邊比較清爽？」

## 比喻

IPv4 header 像「欄位又多又會變長的申請單」，路由器每次都要先看這張單有多長。IPv6 header 像「固定 40 格的標準信封」：欄位少，格式固定，路由器處理得更快。

> **比喻在此為止：** 信封比喻只說明「固定長度」。真實的 IPv6 還能用 extension header 串接額外功能（屬補充知識，考綱不要求細節），所以「Next Header」才可能指向 TCP/UDP 以外的東西。

## 正式說明

**RFC 5952（IPv6 位址文字表示建議）：**

- **RFC** = Request for Comments，網際網路規格文件。
- 前導零 **必須** 移除。
- `::` **必須** 用在最長的連續全 0 組；單獨一組 `0` 不要用 `::`；長度相同取最左邊。
- hex 字母 **必須** 用小寫。
- 現實中 Cisco 設備自己也輸出大寫，所以考試遇到大寫不算錯。

**IPv6 header（固定 40 bytes）：**

| 欄位 | 長度 | 用途 |
|---|---|---|
| Version | 4 bit | 固定為 6 |
| Traffic Class | 8 bit | QoS 優先權 |
| Flow Label | 20 bit | 辨識同一個 flow |
| Payload Length | 16 bit | 後面承載資料的長度（不含 40 byte header） |
| Next Header | 8 bit | 下一層協定（如 TCP/UDP），功能同 IPv4 的 Protocol |
| Hop Limit | 8 bit | 每過一台路由器減 1，到 0 丟棄；功能同 IPv4 TTL |
| Source Address | 128 bit | 來源位址 |
| Destination Address | 128 bit | 目的位址 |

驗算：4 + 8 + 20 + 16 + 8 + 8 + 128 + 128 = 320 bit = 40 bytes。

**與 IPv4 的差別：**

- IPv4 header 長度 20-60 bytes（可變），所以需要 Header Length 欄位；IPv6 固定 40 bytes，不需要。
- IPv6 base header 沒有 header checksum，也沒有 IPv4 header 內那組分段欄位：依 RFC 8200，分段（fragmentation）只由來源端處理，路徑上的路由器不做分段。
- IPv4 的 Protocol → IPv6 的 Next Header。
- IPv4 的 TTL → IPv6 的 Hop Limit。

## 考試會怎麼考

- 這一段直接被考的機率低，但可能出現「IPv6 header 的哪個欄位等於 IPv4 的 TTL？」→ Hop Limit。
- **IPv6 header 是固定長度 40 bytes。**
- **陷阱**：Payload Length 不包含 header 本身。
- 選擇正確縮寫時，RFC 5952 的規則（最長 0 組、最左）有可能是區分選項的關鍵。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| RFC 5952 | IPv6 位址文字表示建議 | Recommends lowercase hex, removing leading zeros, and compressing the longest run of zero quartets. |
| Fixed header (40 bytes) | 固定標頭 | The IPv6 header has a constant size of 40 bytes, so no header length field is needed. |
| Traffic Class | 流量類別 | 8-bit field used for QoS marking. |
| Flow Label | 流標籤 | 20-bit field that identifies a specific traffic flow. |
| Next Header | 下一個標頭 | Identifies the encapsulated protocol (for example TCP or UDP); equivalent to IPv4 Protocol. |
| Hop Limit | 躍點限制 | Decremented by each router; the packet is discarded at 0; equivalent to IPv4 TTL. |

## 記憶口訣

**「六號信封：固定 40，Hop 減一，Next 指下層。」**

## Check-in

**Q1.** Which field in the IPv6 base header serves the same loop-prevention function as IPv4's Time to Live (TTL) field?
- A. Flow Label
- B. Next Header
- C. Hop Limit
- D. Traffic Class

**Q2.** According to RFC 5952, what is the canonical compressed form of `2001:db8:0:0:1:0:0:1`?
- A. `2001:db8::1::1`
- B. `2001:db8::1:0:0:1`
- C. `2001:db8:0:0:1::1`
- D. `2001:0db8::1:0:0:1`

**Q3.** Why does the IPv6 base header omit an Internet Header Length (IHL) field?
- A. Because IPv6 headers never carry Layer 4 protocols
- B. Because the IPv6 base header is always a fixed length of 40 bytes
- C. Because Payload Length already includes the header length
- D. Because IPv6 routers do not inspect Layer 3 headers

<!-- AI-ONLY -->
**Q1 答案：C。**
中文大意：IPv6 基本標頭中哪個欄位對應 IPv4 的 TTL（防迴圈計數）？
解析：**Hop Limit**（8 bit），每過一台路由器減 1，歸零丟棄。

**Q2 答案：B。**
中文大意：依 RFC 5952，兩段等長的連續 0（`2001:db8:0:0:1:0:0:1`）應怎麼壓縮？
解析：RFC 5952 規定長度相同的連續 0 組取**最左邊**那段換成 `::`，其餘各組省略前導零，且 `::` 只能用一次，故為 `2001:db8::1:0:0:1`。

**Q3 答案：B。**
中文大意：為什麼 IPv6 基本標頭不需要 Header Length 欄位？
解析：因為 IPv6 基本標頭長度**固定為 40 bytes**（IPv4 則為 20–60 bytes 可變長度）。Payload Length 不含 40-byte 基本標頭本身。

**答錯引導：** Q2 若選 C，記得 RFC 5952 的平手決勝規則：「等長取**最左邊**！」
<!-- /AI-ONLY -->

## 來源

- RFC 5952 — A Recommendation for IPv6 Address Text Representation：https://datatracker.ietf.org/doc/html/rfc5952
- RFC 8200 — Internet Protocol, Version 6 (IPv6) Specification（固定 40-byte 基本標頭、無 header checksum、僅來源端分段）：https://datatracker.ietf.org/doc/html/rfc8200
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 1.8）：https://learningnetwork.cisco.com/s/ccna-exam-topics
