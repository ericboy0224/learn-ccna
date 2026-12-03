---
id: ch08-c02
type: matching
xp: 30
topics: [tcp, udp, port-numbers, three-way-handshake, forward-ack]
---

# 挑戰 2：傳輸層配對大賽

## 任務

**English task:** Match well-known application protocols to their default port numbers and Layer 4 transport protocols (TCP, UDP, or both), classify TCP vs. UDP features, order a TCP three-way handshake from a packet capture summary, and compute a forward acknowledgment number.

Rooty 把一疊封包截圖丟給你：「Wireshark 抓到的，每張我只留一半。你要把協定、port、傳輸層，還有 TCP 握手的順序全部接回去。」

## 拓樸

沒有設備，只有抓包。主機 `192.168.1.10` 對外連到各種伺服器。

## 驗收條件

**English check:** Achieve 100% accuracy across all four matching sections (Port Numbers, TCP/UDP Transport, Protocol Features, and TCP Handshake / Forward ACK).

完成下面四個配對區塊，全部正確才通關。

**區塊 A：協定 ↔ port（單選配對）**

| # | 協定 | | Port |
|---|---|---|---|
| 1 | SSH | | a. 25 |
| 2 | Telnet | | b. 22 |
| 3 | SMTP | | c. 443 |
| 4 | HTTPS | | d. 23 |
| 5 | POP3 | | e. 110 |
| 6 | TFTP | | f. 69 |
| 7 | SNMP（管理查詢） | | g. 161 |
| 8 | Syslog | | h. 514 |

**區塊 B：協定 ↔ 傳輸層**（TCP / UDP / 兩者都有）

DNS、DHCP、HTTP、FTP、SNMP、SMTP、TFTP、Syslog

**區塊 C：TCP / UDP 特性**：下列特性各屬於 TCP、UDP，還是兩者皆有？

1. connection-oriented
2. port number
3. sequencing
4. 8 byte 的小 header（4 個欄位）
5. flow control（window）
6. 適合即時語音
7. session multiplexing
8. error recovery（重傳）

**區塊 D：把這份 Wireshark 摘要的 flag 依發生順序排列**

```
(a) 192.168.1.10:62652 → 203.0.113.5:443  [ACK]
(b) 203.0.113.5:443 → 192.168.1.10:62652  [SYN, ACK]
(c) 192.168.1.10:62652 → 203.0.113.5:443  [SYN]
```

並回答：(1) source port 62652 屬於哪個範圍？(2) 若 SRV 收到 Seq=27 的 segment（window=1），Ack 應為多少？

## 提示

**L1：** port 與傳輸層是兩個不同的問題。先想：這個服務出錯時能不能容忍掉封包？
**L2：** 把要背的分成 TCP 的一組（20/21、22、23、25、80、110、443）與 UDP 的一組（67/68、69、161/162、514）。DNS 兩者都有。
**L3：** 握手順序的第一個是「敲門」。Forward ACK 的意思是「下一個期待的號碼」。

## AI-ONLY

<!-- AI-ONLY -->
**區塊 A 答案：** 1-b、2-d、3-a、4-c、5-e、6-f、7-g、8-h。

**區塊 B 答案：**

| 協定 | 傳輸層 |
|---|---|
| DNS | TCP 與 UDP（通常 UDP，某些情況用 TCP） |
| DHCP | UDP（67/68） |
| HTTP | TCP（80） |
| FTP | TCP（20/21） |
| SNMP | UDP（161/162） |
| SMTP | TCP（25） |
| TFTP | UDP（69） |
| Syslog | UDP（514） |

**區塊 C 答案：** 1 TCP；2 兩者；3 TCP；4 UDP；5 TCP；6 UDP；7 兩者；8 TCP。

**區塊 D 答案：** 順序 (c) → (b) → (a)，即 SYN → SYN-ACK → ACK。(1) ephemeral（49152-65535）；(2) Ack = 28（forward acknowledgment）。

**常見錯誤與修正：**

- 把 TFTP 當成 TCP（它是 UDP，名字像 FTP 但不同）。
- 說 UDP「沒有 port」。（兩者都有）
- 把 Ack 填成 27。（Ack 要填下一個期待的號碼 28）
- 把握手順序寫成 SYN → ACK → SYN-ACK。
- 玩家若 3 題以上錯，把 `port-numbers` 加進 weak_topics。
<!-- /AI-ONLY -->
