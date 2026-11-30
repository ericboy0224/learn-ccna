---
id: ch08-l07
title: IPv6 位址縮寫、展開與前綴計算
days: [31]
videos: [ZNuXyOXae5U]
exam: [1.8]
xp: 10
---

# IPv6 位址縮寫、展開與前綴計算

## 故事鉤子

叮！128 bit 的位址寫出來有 39 個字元，同事看了都要翻白眼。Rooty 說：「縮寫有兩招，只能用對，不能亂用。這是考試送分題，也是最常被扣分的題。」

## 比喻

縮寫像寫地址：「台北市信義區某路 0001 號」可以寫成「台北市信義區某路 1 號」（省略前導零）。而「一整排都是空屋的街區」可以寫成「這邊一大段都空著」（雙冒號）。但「這邊一大段」只能用一次，否則你不知道每一段到底空了幾間。

> **比喻在此為止：** 地址縮寫是主觀的省略；IPv6 縮寫是嚴格的機械規則，且 `::` 只能取代「完整的」全 0 組，不能取代半組。

## 正式說明

**規則 1：每組（quartet）開頭的 0 可以省略。** 只能省 **前導零**（leading zeros），中間或尾端的 0 不能省。

```
2001:0db8:0001:0000:0000:0a00:0000:0001
→ 2001:db8:1:0:0:a00:0:1
```

**規則 2：連續的全 0 組可以用 `::` 取代，但整個位址只能用一次。**

```
2001:0db8:0000:0000:0000:0000:0000:0001 → 2001:db8::1
```

為什麼只能一次？若寫成 `2001::5::1`，你無法判斷兩邊各藏了幾組 0。

**兩種規則可以合用。** 若有兩段連續 0：

- 用 `::` 取代 **最長** 的那一段（RFC 5952 建議）。
- 長度相同時，取代 **最左邊** 的。
- 只有單一一組 `0` 時，不要用 `::`。

```
2001:0db8:0000:0000:1234:0000:0000:0001 → 2001:db8::1234:0:0:1
```

**展開：**

1. 每組補成 4 位（補前導零）。
2. 把 `::` 換成足夠的 `0000` 組，直到總共 8 組。

```
2001:db8:0:1::2 → 2001:0db8:0000:0001:0000:0000:0000:0002
```

**前綴（prefix）計算：** 把 host 位元全部設成 0。

- `/64`：後半 64 bit 清成 0。
- 若 prefix 長度是 **4 的倍數**，剛好落在 hex 字元邊界，直接把之後的字元變 0。
- 不是 4 的倍數時，要看二進位。

```
2001:db8:acad:1fab:2c0:ff:fe12:3456/52
52 = 13 個 hex 字元 → 保留 2001:db8:acad:1 → 之後清 0
→ 2001:db8:acad:1000::
```

```
2001:db8:acad:1:2:7b3b:cafe:1/93
前 5 組 = 80 bit，第 6 組 7b3b 取前 13 bit
7b3 = 12 bit 全保留；b = 1011，只保留第 1 bit → 1000 = 8
→ 2001:db8:acad:1:2:7b38::
```

**企業位址結構（global unicast）：** ISP 通常給 `/48`（global routing prefix），企業再用接下來 16 bit 當 subnet ID（可切 65,536 個 `/64`），最後 64 bit 是 interface ID。

> `2001:db8::/32` 是保留給文件和範例用的位址，真實網路不要使用。

## 考試會怎麼考

- **哪些是合法 IPv6？** 出現 `g`、超過 8 組、用兩次 `::` 都不合法。
- **哪個是正確縮寫？** 只能省前導零，不能省尾端零（例如 `0100` 不能變 `1`）。
- **找 network prefix**：例如 `/64`、`/48`、`/52`、`/93`。
- **陷阱**：`::` 取代的是整組 0，不是部分的 0。
- **陷阱**：`::` 只能用一次。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| Leading zeros | 前導零 | Zeros at the start of a quartet; they can be omitted. |
| Double colon (::) | 雙冒號 | Replaces one or more consecutive all-zero quartets; it can be used only once per address. |
| Network prefix | 網路前綴 | The address with all host bits set to 0, written with /prefix-length. |
| Global routing prefix | 全球路由前綴 | The /48 block typically assigned by an ISP. |
| Subnet ID | 子網 ID | The 16 bits between /48 and /64 that an enterprise uses to create subnets. |
| Interface ID | 介面 ID | The last 64 bits (host portion) of a /64 address. |

## 記憶口訣

**「前導零可省、尾端零留；雙冒號一次、長者先取。」**

## Check-in

**Q1.** `2001:0db8:0000:0001:0000:0000:0000:0002` 最短寫法？

**Q2.** `fe80::1` 展開後完整寫法？

**Q3.** `2001:db8:acad:1fab:2c0:ff:fe12:3456/56` 的 network prefix？

<!-- AI-ONLY -->
**Q1 答案：** `2001:db8:0:1::2`（最長的 0 段是後三組，以 `::` 取代；前面的單一 0 組不用 `::`）。
**Q2 答案：** `fe80:0000:0000:0000:0000:0000:0000:0001`。
**Q3 答案：** `2001:db8:acad:1f00::`（/56 = 14 個 hex 字元，保留 `2001 0db8 acad 1f`，之後清 0）。
<!-- /AI-ONLY -->
