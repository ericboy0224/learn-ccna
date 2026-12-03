---
id: ch08-l05
title: UDP 與 Port 號：丟了就丟了的快手
days: [30]
videos: [LIEACBqlntY, pJKFahkqMU8]
exam: [1.5]
xp: 10
---

# UDP 與 Port 號：丟了就丟了的快手

## 故事鉤子

叮！Rooty 指著視訊會議：「畫面卡了你會要求對方『重播三秒前的畫面』嗎？」當然不會。這種場合需要的是 UDP：不握手、不確認，有多快送多快。接著他丟給我一張 port 號大表：「這張表，背。」

## 比喻

UDP 像「丟明信片進郵筒」：寫好地址就丟，不用先打電話確認對方在家，也不會收到回條。省事、輕量，但掉了你不知道。

Port 號像「大樓的分機號」：IP 位址是大樓地址，port 號是第幾室。同一台電腦同時開網頁、傳檔案，靠不同的 port 分開。

> **比喻在此為止：** 明信片比喻只對應「不確認、不重寄」。真實 UDP 仍有 checksum 檢查資料有沒有壞；而 port 比喻的限制是：房號固定，但 client 的 source port 是每次隨機挑的 ephemeral port。

## 正式說明

**UDP（User Datagram Protocol）**：connectionless（無連線）、不保證送達（best-effort）、沒有 sequencing、沒有 flow control。Header 只有 4 個欄位：source port、destination port、length、checksum。

| | TCP | UDP |
|---|---|---|
| 連線 | 導向（三向交握） | 無連線 |
| 可靠 / 重傳 | 有 | 沒有 |
| 排序 | 有 | 沒有 |
| 流量控制 | 有（window） | 沒有 |
| Header | 大（開銷高） | 小（4 欄位） |
| Port number | 有 | 有 |
| 適合 | 下載檔案、網頁、SSH | 語音、視訊、延遲敏感的服務 |

有些應用程式選 UDP，但在 **應用層自己做可靠機制**（例如 TFTP）。

**Port 號是 16 bit：** 共 2^16 = 65,536 個（0-65535）。IANA 分三區：

| 範圍 | 名稱 | 用途 |
|---|---|---|
| 0-1023 | Well-known | 主要協定（HTTP 等） |
| 1024-49151 | Registered | 需註冊的應用 |
| 49152-65535 | Ephemeral | 主機隨機挑的 **source port** |

通訊時：**destination port = 想用的服務**，**source port = 自己隨機挑一個 ephemeral**，回覆時兩者對調，主機靠這組 port 辨認是哪個 session。

**必背 port 表：**

| 協定 | Port | 傳輸層 |
|---|---|---|
| FTP | 20, 21 | TCP |
| SSH | 22 | TCP |
| Telnet | 23 | TCP |
| SMTP | 25 | TCP |
| HTTP | 80 | TCP |
| POP3 | 110 | TCP |
| HTTPS | 443 | TCP |
| DHCP | 67, 68 | UDP |
| TFTP | 69 | UDP |
| SNMP | 161, 162 | UDP |
| Syslog | 514 | UDP |
| DNS | 53 | **UDP 與 TCP** |

> DNS 說明：一般 DNS 查詢使用 **UDP 53**；當回應超過傳統 **512 bytes**（RFC 1035）或進行區域傳輸（zone transfer）時會改用 **TCP 53**，因此 DNS 同時對應 UDP 與 TCP 53。

## 指令與輸出

這不是 IOS，而是用 Wireshark 觀察的結果（通用格式，數字僅為示意）：

```
No.  Source        Destination   Protocol  Info
1    192.168.1.10  203.0.113.5   TCP       62652 → 443 [SYN] Seq=0 Win=64240 Len=0
2    203.0.113.5   192.168.1.10  TCP       443 → 62652 [SYN, ACK] Seq=0 Ack=1 Win=65535 Len=0
3    192.168.1.10  203.0.113.5   TCP       62652 → 443 [ACK] Seq=1 Ack=1 Win=64240 Len=0
...
20   192.168.1.10  198.51.100.53 DNS       54217 → 53 Standard query
```

看法：source port `62652`（ephemeral）→ dest port `443`（HTTPS），前三行是 SYN / SYN-ACK / ACK（Wireshark 的 Seq=0 是相對值）。最後一行 UDP 的 DNS query：source 是隨機 port，dest 是 53。

## 考試會怎麼考

- **port 範圍題**：1010 是 well-known（0-1023）；65000 是 ephemeral。
- **主機選 source port 要選哪區？** Ephemeral。
- **協定配 TCP/UDP**：SMTP、HTTPS、SSH → TCP；SNMP、DHCP、Syslog、TFTP → UDP；DNS → 兩者皆有。
- **陷阱**：TFTP 用 UDP（FTP 用 TCP），名字像但傳輸層不同。
- **陷阱**：Layer 4 的「port」跟交換器的實體 port 是兩回事。
- **陷阱**：port number 在 TCP 與 UDP 都有，不是 TCP 專屬。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| Connectionless | 無連線 | UDP sends data without first establishing a connection. |
| Best-effort | 盡力而為 | Delivery is attempted but not guaranteed. |
| Well-known ports | 知名埠 | Ports 0-1023, used by major application protocols. |
| Ephemeral port | 臨時埠 | Ports 49152-65535, randomly chosen by hosts as the source port. |
| Session multiplexing | 會話多工 | Using port numbers to track multiple simultaneous sessions on one host. |
| Layer 4 addressing | 第四層定址 | Port numbers identify the application protocol; both TCP and UDP provide them. |

## 記憶口訣

**UDP 的小圈圈：「D-T-S-S」= DHCP、TFTP、SNMP、Syslog（外加 DNS 常用）。**
TCP 的順序：**20/21 FTP、22 SSH、23 Telnet、25 SMTP、80 HTTP、110 POP3、443 HTTPS**，數字由小排到大，一路背下去。

## Check-in

**Q1.** Host A initiates an HTTPS connection to a web server. Which port range should Host A choose for its **source port**, and what is the **destination port**?
- A. Source port `0–1023`; destination port UDP `443`
- B. Source port `49152–65535` (ephemeral); destination port TCP `443`
- C. Source port `1024–49151`; destination port TCP `80`
- D. Source port `443`; destination port `49152–65535`

**Q2.** Which two protocols use **UDP** at Layer 4? (Choose two.)
- A. SSH (port 22)
- B. SNMP (ports 161/162)
- C. HTTPS (port 443)
- D. Syslog (port 514)

**Q3.** Why do real-time voice (VoIP) and video streaming applications typically prefer UDP over TCP?
- A. UDP guarantees zero packet loss through sliding windows
- B. UDP avoids the delay and overhead of handshakes, acknowledgments, and retransmissions
- C. UDP encrypts every datagram automatically
- D. UDP does not use port numbers

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：主機 A 發起 HTTPS 連線到網站伺服器，來源埠應落在哪個範圍、目的埠是多少？
解析：Client 隨機選用 **ephemeral port（49152–65535）** 當來源埠；HTTPS 伺服器監聽 **TCP 443**。

**Q2 答案：B、D。**
中文大意：下列哪兩個協定在 Layer 4 使用 UDP？（複選兩項）
解析：SNMP（UDP 161/162）與 Syslog（UDP 514）走 UDP；SSH（TCP 22）與 HTTPS（TCP 443）走 TCP。

**Q3 答案：B。**
中文大意：即時語音（VoIP）與串流視訊為何通常選用 UDP 而非 TCP？
解析：語音／視訊對延遲極度敏感，UDP 省去三向交握、ACK 與重傳開銷，即使偶爾掉包也不必重播舊畫面。

**答錯引導：** Q2 若誤選 A/C，複習口訣「UDP 小圈圈 D-T-S-S = DHCP、TFTP、SNMP、Syslog」。
<!-- /AI-ONLY -->

## 來源

- RFC 768 — User Datagram Protocol (UDP)：https://datatracker.ietf.org/doc/html/rfc768
- RFC 6335 & IANA Service Name and Transport Protocol Port Number Registry（Well-known 0–1023、Registered 1024–49151、Dynamic/Ephemeral 49152–65535）：https://www.iana.org/assignments/service-names-port-numbers/service-names-port-numbers.xhtml
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 1.5）：https://learningnetwork.cisco.com/s/ccna-exam-topics
