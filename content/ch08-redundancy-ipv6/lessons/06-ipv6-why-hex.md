---
id: ch08-l06
title: 為什麼需要 IPv6？先把十六進位練熟
days: [31]
videos: [ZNuXyOXae5U]
exam: [1.8]
xp: 10
---

# 為什麼需要 IPv6？先把十六進位練熟

## 故事鉤子

叮！封包城的地政局又來了：「IPv4 的地址，快發完了。」Rooty 指著牆上的告示：「過去我們靠切小塊、私有位址、NAT 撐著，那是 OK 繃，不是手術。今天開始學手術：IPv6。但第一步，先學會看十六進位。」

## 比喻

IPv4 像「門牌號碼只有 32 個位元」：只能編約 43 億間房。IPv6 把門牌號碼加長到 128 位元，多到幾乎用不完。

> **比喻在此為止：** 「門牌變長」只解釋了位址數量。IPv6 還有自己的 header 格式、位址類型與 NDP，不是單純把 IPv4 位址加長；而且兩者彼此不相容，才需要 dual-stack 並行過渡（後面課程會學）。

十六進位（hexadecimal）就像一種「更緊湊的寫法」：一個字元就能代表 4 個 bit，所以 128 個 bit 只要 32 個字元就寫得完。

## 正式說明

**為什麼是 IPv6：** IPv4 是 32 bit，總共 2^32 = 4,294,967,296 個地址，不夠整個世界用。IANA（Internet Assigned Numbers Authority）把位址發給各地的 RIR（Regional Internet Registry，區域網際網路註冊機構，例如 ARIN、APNIC、RIPE NCC、LACNIC、AFRINIC），RIR 再發給 ISP 和公司。這些 RIR 的 IPv4 池幾乎都見底了。

短期補丁：VLSM、私有 IPv4 位址、NAT（後面章節會學）。長期解法：IPv6。

實例：ARIN 於 2015 年 9 月宣布一般 IPv4 位址池耗盡；其他 RIR 也陸續進入「最後一段（soft-landing）」配發階段（例如 AFRINIC 目前仍在 soft-landing 階段，並非完全枯竭）。各 RIR 的確切時程以其官方公告為準。

**IPv6 位址是 128 bit。** 注意：不是 IPv4 的 4 倍，而是 2^96 倍，因為每多一個 bit，位址數就翻倍。2^128 = 340,282,366,920,938,463,463,374,607,431,768,211,456（約 3.4 × 10^38）。不用背，只要知道「多到用不完」。

> 小彩蛋：那 IPv5 呢？1970 年代的 Internet Stream Protocol 用掉了 IP header 版本欄位的值 5，但從沒正式叫 IPv5，所以下一代直接叫 IPv6（版本欄位 = 6）。

**三種進位制：**

| 進位 | 名稱 | 前綴 | 可用符號 |
|---|---|---|---|
| 2 | binary | `0b` | 0, 1 |
| 10 | decimal | `0d` | 0-9 |
| 16 | hexadecimal | `0x` | 0-9, A-F |

十進位 10-15 對應 hex：**10=A, 11=B, 12=C, 13=D, 14=E, 15=F**。

**二進位 ↔ 十六進位：每 4 個 bit 一組，對應一個 hex 字元。**

```
1101 1011 → 1101=13=D, 1011=11=B → DB
EC → E=14=1110, C=12=1100 → 1110 1100
```

> 小抄：4 bit 最大值 1111 = 15 = F。

## 考試會怎麼考

- IPv6 位址長度：**128 bit**，寫成 **8 組、每組 4 個 hex 字元（quartet）**，用冒號分隔。
- 為什麼要 IPv6：**IPv4 位址耗盡**（主因）。
- 每多 1 bit 位址數翻倍，所以 128 bit 不是 32 bit 的 4 倍位址數。
- **陷阱**：hex 只有 0-9 與 A-F，出現 G 就是無效位址。
- **陷阱**：IPv6 不使用 dotted-decimal 子網遮罩，一律用 `/prefix-length`。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| IPv4 address exhaustion | IPv4 位址耗盡 | The shortage of available 32-bit IPv4 addresses, the main reason for adopting IPv6. |
| IPv6 address | IPv6 位址 | A 128-bit address written as 32 hexadecimal characters in eight groups. |
| Hexadecimal | 十六進位 | Base-16 numbering system in which each digit represents 4 bits. |
| Quartet / hextet | 四位一組 | One of the eight groups of four hex digits in an IPv6 address. |
| Prefix length | 前綴長度 | IPv6 uses /n notation instead of a dotted-decimal subnet mask. |
| Dual-stack | 雙協定堆疊 | Running IPv4 and IPv6 at the same time on the same device. |

## 記憶口訣

**「ABCDEF = 10 到 15」：A 是 10，F 是 15，一個 hex 吃四個 bit。**

## Check-in

**Q1.** What is the hexadecimal equivalent of the binary value `0010 1111`?
- A. `2E`
- B. `2F`
- C. `3F`
- D. `4F`

**Q2.** What is the binary equivalent of the hexadecimal value `D7`?
- A. `1100 0111`
- B. `1101 0111`
- C. `1110 0111`
- D. `1011 0111`

**Q3.** How many bits long is an IPv6 address, and how does its address space compare to IPv4?
- A. 64 bits; twice as large as IPv4
- B. 128 bits; 4 times as many addresses as IPv4
- C. 128 bits; `2^96` times as many addresses as IPv4
- D. 256 bits; 8 times as many addresses as IPv4

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：二進位 `0010 1111` 換算成十六進位是多少？
解析：`0010` = 2、`1111` = 15 = `F`，故為 `2F`。

**Q2 答案：B。**
中文大意：十六進位 `D7` 轉成二進位是多少？
解析：`D` = 13 = `1101`、`7` = `0111`，故為 `1101 0111`。

**Q3 答案：C。**
中文大意：IPv6 位址長度為幾個 bit？其位址空間是 IPv4 的幾倍？
解析：IPv6 是 **128 bit**（IPv4 是 32 bit），每多 1 bit 位址數就翻倍，因此不是 4 倍，而是 `2^(128-32) = 2^96` 倍！

**答錯引導：** Q3 若選 B（4 倍），提醒「位元數是 4 倍，但二進位每多 1 bit 數量乘 2，所以是指數成長 `2^96` 倍！」
<!-- /AI-ONLY -->

## 來源

- RFC 4291 — IP Version 6 Addressing Architecture：https://datatracker.ietf.org/doc/html/rfc4291
- ARIN / IANA IPv4 Exhaustion & IPv6 Global Unicast Allocation：https://www.iana.org/assignments/ipv6-address-space/ipv6-address-space.xhtml
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 1.8）：https://learningnetwork.cisco.com/s/ccna-exam-topics
