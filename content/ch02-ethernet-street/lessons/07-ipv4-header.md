---
id: ch02-l07
title: IPv4 標頭：封包的「貨運單」
days: [10]
videos: [aQB22y4liXA]
exam: [1.6]
xp: 10
---

## 故事鉤子

乙太街的盡頭是一座貨運站。每個要出城的包裹都貼著一張複雜的貨運單，路由器只看這張單子決定包裹往哪走。Rooty 彈了一下單子：「別背整張表，但每一欄是幹嘛的，你得講得出來。」

## 比喻

叮！IPv4 header 就是**宅配貨運單**：

- Version：這是哪一版的單子格式（4）。
- Total Length：整個包裹多重（含單子本身）。
- TTL：包裹的「壽命點數」，每過一個轉運站（router）扣 1 點，扣到 0 就銷毀，避免包裹在城裡繞圈圈繞到天荒地老。
- Protocol：包裹裡裝的是 TCP、UDP 還是 ICMP。
- Source / Destination IP：寄件與收件地址。
- 太大塞不進貨車（MTU）就要拆成好幾箱，Identification / Flags / Fragment offset 就是「拆箱編號單」。

## 正式說明

IPv4 header 在 Layer 3，包住 Layer 4 的 segment，變成 packet。最小長度 **20 bytes（160 bits）**。

| 欄位 | 大小 | 重點 |
|---|---|---|
| Version | 4 bits | IPv4 固定 `0100`（4）；IPv6 是 `0110`（6） |
| IHL（Internet Header Length，標頭長度） | 4 bits | 單位是 **4 bytes**；最小 5 ＝ 20 bytes，最大 15 ＝ 60 bytes（>5 代表有 Options） |
| DSCP（Differentiated Services Code Point） | 6 bits | QoS，標記流量優先權（如語音、視訊） |
| ECN（Explicit Congestion Notification） | 2 bits | 不丟封包也能通知壅塞（需兩端與網路都支援，選用） |
| Total Length | 16 bits | 標頭＋資料的總長度，單位 **bytes**；最大 65,535 |
| Identification | 16 bits | 分片時，同一個原始封包的所有分片值相同 |
| Flags | 3 bits | 第 0 位保留（恆為 0）；第 1 位 **DF**（Don't Fragment，不可分片）；第 2 位 **MF**（More Fragments，後面還有分片） |
| Fragment offset | 13 bits | 此分片在原封包中的位置，接收端靠它排序重組 |
| TTL（Time To Live） | 8 bits | 每經過一台 router 減 1，變 0 就丟棄；防止迴圈 |
| Protocol | 8 bits | L4 協定編號：**1 = ICMP、6 = TCP、17 = UDP、89 = OSPF** |
| Header checksum | 16 bits | 只檢查**標頭**有沒有出錯；錯了 router 就丟棄 |
| Source IP | 32 bits | 寄件者 |
| Destination IP | 32 bits | 收件者 |
| Options | 0–320 bits（最多 40 bytes） | 很少用；**唯一不固定長度的欄位** |

位元加總：4 + 4 + 6 + 2 + 16 + 16 + 3 + 13 + 8 + 8 + 16 + 32 + 32 = **160 bits = 20 bytes**。

**分片（Fragmentation）**：MTU（Maximum Transmission Unit，最大傳輸單位）通常是 1500 bytes（對應 Ethernet payload 上限）。封包比 MTU 大且 DF = 0 → 被拆成多片；每片都有自己的 IPv4 標頭，**由接收端主機**重組。若 DF = 1 又太大 → 無法傳送，被丟棄。

補充（影片沒細講，但是重要的計算）：Fragment offset 的單位是 **8 bytes**。例如 10000-byte 的封包（含 20-byte 標頭）在 MTU 1500 下拆成 7 片：前 6 片每片 total length 1500（資料 1480 bytes）、offset 依序為 0、185、370、555、740、925，MF = 1；最後一片 total length 1120、offset 1110、MF = 0。

**錯誤偵測各司其職**：IPv4 checksum 只管標頭；封裝資料（segment）的錯誤由 TCP／UDP 的 checksum 檢查；Ethernet 的 FCS 則管整個 frame。

## 指令與輸出

用 ping 的 `size` 與 `df-bit` 選項可以觀察分片（R1 對 192.168.1.2，Cisco 預設 100 bytes，不分片）：

```
R1#ping 192.168.1.2 size 10000
R1#ping 192.168.1.2 size 1600 df-bit
```

第一個指令的 packet 大於 MTU 1500，會被分片；用 Wireshark 抓可看到多個 IP 分片（每片 Identification 相同、MF = 1，最後一片 MF = 0）。第二個指令封包超過 MTU 又不許分片，ping 失敗（成功率 0 percent；可能顯示 `.` 或 `M`，`M` 表示收到「需要分片但 DF 已設」的 ICMP 回報）。

Wireshark 中預設 100-byte 的 ping，會看到：Version 4、Header Length 20 bytes（IHL = 5）、Total Length 100、Flags 全是 0、TTL 255（Cisco 設備）、Protocol ICMP (1)。

## 考試會怎麼考

1. **「TTL 變 0 會怎樣？」** 封包被 router 丟棄；TTL 是每經一台 router 減 1。
2. **Protocol 編號**：ICMP 1、TCP 6、UDP 17、OSPF 89。
3. **「哪一個欄位長度不固定？」** Options。IHL 與 Total Length 雖然在表示長度，但欄位本身是固定大小。
4. **「分片時，哪個 bit 在除了最後一片以外的所有分片都是 1？」** MF（More Fragments）。DF 是「禁止分片」。
5. 陷阱：IHL 的單位是 4 bytes（值 5 ＝ 20 bytes）；Total Length 的單位是 bytes。Header checksum 不保護資料。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| IPv4 header | IPv4 標頭 | The Layer 3 header, 20 bytes minimum and 60 bytes maximum. |
| IHL | 標頭長度欄位 | Header length in 4-byte units; the minimum value is 5 (20 bytes). |
| TTL | 存活時間 | An 8-bit counter decremented by each router; the packet is dropped at 0. |
| Protocol field | 協定欄位 | Identifies the Layer 4 protocol: 1 ICMP, 6 TCP, 17 UDP, 89 OSPF. |
| Header checksum | 標頭檢查碼 | Detects errors in the IPv4 header only, not in the data. |
| MTU | 最大傳輸單位 | The largest packet an interface can send without fragmenting; usually 1500 bytes. |
| Fragmentation (DF / MF / offset) | 分片 | Splitting a large packet; DF forbids it, MF marks that more fragments follow, offset gives the position. |
| DSCP / ECN | 差異化服務碼／明確壅塞通知 | Fields used for QoS marking and congestion signalling without dropping packets. |

## 記憶口訣

欄位順序用白話記：**版本、標頭長、優先權、總長、編號／旗標／位移（分片三兄弟）、壽命、協定、檢查碼、來、去**。
Protocol 編號：「**1 ping、6 TCP、17 UDP、89 OSPF**」，先背這四個就夠。
TTL：「**過一台，減一點，歸零就消失**」。

## Check-in

**Q1.** The IHL field of an IPv4 header contains the value 5. What is the header length in bytes? What is the maximum header length when IHL is 15?

**Q2.** A packet carries a UDP segment. What is the value of the Protocol field?
A. 1　B. 6　C. 17　D. 89

**Q3.** A router drops a packet whose IPv4 header checksum is wrong. Does this checksum also protect the payload data? Explain.

<!-- AI-ONLY -->
**Q1** 答案：5 × 4 = 20 bytes；15 × 4 = 60 bytes（Options 最多 40 bytes）。
中文大意：IHL 值為 5 時標頭多長？IHL 最大 15 時呢？
**Q2** 答案：C（17；TCP = 6、ICMP = 1、OSPF = 89）。
中文大意：封包內裝 UDP segment，Protocol 欄位值是多少？
**Q3** 答案：不能。標頭若出錯，位址、TTL 等資訊不可信，轉發會出事，所以丟棄；checksum 只覆蓋 IPv4 標頭，資料的錯誤由 TCP／UDP 自己的 checksum 檢查。
中文大意：header checksum 錯誤時 router 為何丟封包？它能保護 payload 嗎？
<!-- /AI-ONLY -->

## 來源

- Fragment offset 以 8 bytes 為單位（逐字稿沒有，外部補充）：RFC 791 §3.1 — https://www.rfc-editor.org/rfc/rfc791
- 分片範例數字（1480／185／1110 等）以 `python3 -I` 腳本驗算。
