---
id: ch08-l04
title: TCP：握了手才開講的可靠派
days: [30]
videos: [LIEACBqlntY, pJKFahkqMU8]
exam: [1.5]
xp: 10
---

# TCP：握了手才開講的可靠派

## 故事鉤子

叮！封包城的「快遞站」有兩種業者。第一種每寄一件包裹都要簽收，漏了就重寄；第二種丟上卡車就走。Rooty 說：「今天先認識第一種，TCP。下載檔案不能少一頁，就靠它。」

## 比喻

TCP 像「掛號限時信」加「打電話」（兩種比喻各取一部分）：

- **先撥通、確認對方接了才說話**（connection-oriented，連線導向）。
- **每封信編號**（sequence number），對方收到會回「下一封我要第幾號」（acknowledgment）。
- 對方說「我桌上放不下了，先慢一點」（window size，流量控制）。
- 信遺失了，寄件人等不到回條就重寄（retransmission）。

> **比喻在此為止：** 打電話是「線路」被預留；TCP 的 connection 只是兩端主機記住的狀態，中間路由器並不知道，封包仍各走各的路。另外，真實 TCP 的 Ack 是 **累計式** 且常用 window 一次確認多個 segment，不是每封信單獨回條。

## 正式說明

**Layer 4（傳輸層）** 的 PDU 叫 **segment**。它負責在兩台主機之間「透明」傳資料，並用 **port number** 區分是哪個應用程式。

**TCP（Transmission Control Protocol）提供：**

| 服務 | 做法 |
|---|---|
| 連線導向 | 傳資料前先 three-way handshake |
| 可靠傳輸 + 錯誤復原 | 每個 segment 要 ACK，沒收到就重傳 |
| 排序（sequencing） | sequence number 讓接收端能排回正確順序 |
| 流量控制 | header 的 **Window Size** 欄位，sliding window 動態調整 |

**Three-way handshake（建立連線）：**

```
PC1                         SRV1
 | ---- SYN, Seq=10 ------> |
 | <--- SYN+ACK, Seq=50, Ack=11 |
 | ---- ACK, Seq=11, Ack=51 --> |
 |      連線建立，開始傳資料       |
```

**Forward acknowledgment（前向確認）：** ACK 欄位寫的是「我 **下一個** 期待收到的 sequence number」，不是剛收到的那個。在建立／結束連線時，**SYN** 與 **FIN** 旗標各自消耗 1 個序號（所以收到 `SYN Seq=10` → 回 `Ack=11`）；傳送資料時，真實 TCP（RFC 9293）是以**資料位元組（bytes）**計數（例如 `Seq=100` 帶 1460 bytes 資料 → 回 `Ack=1560`），而入門示意題常簡化為 1 byte／每段 +1（收到 `Seq=27`、長度 1 → 回 `Ack=28`）。

**Connection termination（斷線，常稱四次揮手）：** FIN → ACK → FIN → ACK。

```
PC1 --FIN--> SRV1
PC1 <--ACK-- SRV1
PC1 <--FIN-- SRV1
PC1 --ACK--> SRV1
```

**重傳：** 發出 Seq=21 後等不到 Ack=22，一段時間後會重送。

**Window size：** 一次可以送出好幾個 segment 才等一個 ACK（例如送 20、21、22，回 Ack=23）。Window Size 是接收端告知「我還能收多少」的流量控制欄位；至於遇到丟包時傳送端自行縮小傳送量，屬於另一套壅塞控制（congestion control）機制，考綱不要求細節。

> 真實世界的 sequence number 很大（可能是十億級），不會每次 +1。Wireshark 預設會顯示「相對值」（從 0 開始）方便閱讀。考試只要懂概念。

## 考試會怎麼考

- **TCP 有但 UDP 沒有**（選三個）：error recovery、flow control、sequencing。
- **兩者都有**：port number（Layer 4 addressing）、session multiplexing。
- **Forward ACK 計算**：收到 Seq=N（window 為 1）→ Ack=N+1。
- **握手 flag 順序**：SYN → SYN-ACK → ACK。
- **陷阱**：握手的前三個 segment 不帶應用資料。
- **陷阱**：Window Size 欄位是做 flow control，不是 error recovery。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| Connection-oriented | 連線導向 | Hosts establish a connection (three-way handshake) before exchanging data. |
| Three-way handshake | 三向交握 | SYN, SYN-ACK, ACK exchange that establishes a TCP connection. |
| Sequence / Acknowledgment number | 序號／確認號 | Header fields used for sequencing and reliable delivery. |
| Forward acknowledgment | 前向確認 | The ACK number states the next sequence number the receiver expects. |
| Window size | 視窗大小 | Header field used for flow control; sets how much data can be sent before an ACK is required. |
| Segment | 區段 | The Layer 4 PDU. |
| Retransmission | 重傳 | Resending a segment that was not acknowledged. |

## 記憶口訣

**「SYN 敲門，SYN-ACK 應門，ACK 進門；FIN 說再見，ACK 揮揮手。」**
TCP 的四個功能：**連、可、序、流**（連線、可靠、排序、流量）。

## Check-in

**Q1.** During a TCP three-way handshake, PC1 sends a segment with `SYN, Seq=100`. What flag(s) and Acknowledgment number does SRV1 return in the second segment?
- A. `ACK`, `Ack=100`
- B. `SYN+ACK`, `Ack=101`
- C. `SYN+ACK`, `Ack=100`
- D. `FIN+ACK`, `Ack=101`

**Q2.** What is the correct order of TCP flags during a normal three-way handshake?
- A. `SYN` → `ACK` → `SYN+ACK`
- B. `SYN` → `SYN+ACK` → `ACK`
- C. `ACK` → `SYN` → `FIN`
- D. `FIN` → `ACK` → `SYN`

**Q3.** Which TCP header field is used by the receiver to perform **flow control** (telling the sender how much data it can send before waiting for an ACK)?
- A. Sequence Number
- B. Checksum
- C. Window Size
- D. Urgent Pointer

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：TCP 三向交握中，PC1 送出 `SYN, Seq=100`，SRV1 在第二個區段回覆什麼旗標與 Ack 值？
解析：SRV1 回覆 **`SYN+ACK`**；因 SYN 旗標消耗 1 個序號且採用 forward acknowledgment（期待下一個序號），故 `Ack = 100 + 1 = 101`。

**Q2 答案：B。**
中文大意：正常 TCP 三向交握的旗標順序為何？
解析：`SYN`（敲門）→ `SYN+ACK`（應門）→ `ACK`（進門）。

**Q3 答案：C。**
中文大意：TCP 標頭中哪個欄位負責流量控制（flow control）？
解析：**Window Size**（搭配滑動視窗 sliding window 動態調整傳送量）。

**答錯引導：** Q1 若選 C（`Ack=100`），提醒「Forward acknowledgment 回報的是**下一個**期待的號碼，而且 SYN 會佔掉 1 號！」
<!-- /AI-ONLY -->

## 來源

- RFC 9293 — Transmission Control Protocol (TCP)（三向交握、位元組序號、前向確認、Window Size 流量控制與四次揮手）：https://datatracker.ietf.org/doc/html/rfc9293
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 1.5）：https://learningnetwork.cisco.com/s/ccna-exam-topics
