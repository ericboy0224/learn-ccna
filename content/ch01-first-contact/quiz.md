# 第 1 章 · 新手村測驗

> Dot 博士：「本測驗共 15 題。單選題選一個最佳答案；標明 "Choose two." 的題目必須兩個都對才算對。通過標準 12 題（80%）。計時不重要，正確才重要。」
>
> 題目與選項為英文（模擬真實考試）；解析為繁體中文。**作答時不要翻到 AI-ONLY 區。**

---

### Q1 [network-devices] [難度 1]
A company wants to connect the 30 PCs in one department to the network. Which type of network device is appropriate?

A. Router
B. Firewall
C. Switch
D. Server

<!-- AI-ONLY -->
答案：C
解析：Switch 有大量介面，用來把終端接在同一個 LAN。Router 介面少、用途是連接不同網路；Firewall 用來依規則過濾進出流量；Server 本身就是 end host。
中文大意：公司要接 30 台 PC，該買什麼設備？
<!-- /AI-ONLY -->

---

### Q2 [client-server] [難度 1]
You are watching a video on a streaming website. What is your laptop functioning as in this exchange?

A. A server
B. A client
C. A firewall
D. A LAN

<!-- AI-ONLY -->
答案：B
解析：筆電在「使用」網站提供的服務，所以是 client（同時也是 end host，但那不是功能角色）。Server 是提供服務的一方；LAN 不是單一設備。
中文大意：你在看串流影片，你的筆電在這次互動中扮演什麼角色？
<!-- /AI-ONLY -->

---

### Q3 [firewall] [難度 2]
A company wants to replace its several-year-old network firewall with one that offers more advanced filtering, such as intrusion prevention. Which type should it purchase?

A. Host-based firewall
B. Next-generation firewall
C. Next-level firewall
D. Top-layer firewall

<!-- AI-ONLY -->
答案：B
解析：Next-generation firewall（NGFW）結合傳統過濾與 IPS 等進階功能。Host-based firewall 是裝在終端上的軟體，不是網路防火牆；next-level、top-layer 不是真實的防火牆類型。
中文大意：要買功能更進階的網路防火牆，該選哪一種？
<!-- /AI-ONLY -->

---

### Q4 [cabling] [難度 2]
Two older routers that do not support Auto MDI-X are connected with a UTP cable, but the link does not work. Which cable type must be used instead?

A. Straight-through
B. Crossover
C. Rollover
D. Coaxial

<!-- AI-ONLY -->
答案：B
解析：Router 都從 pin 1、2 傳送、從 pin 3、6 接收；同類設備相接要用 crossover，把一端的 Tx 接到另一端的 Rx。Straight-through 用於不同類設備（如 PC↔Switch、Switch↔Router）。Rollover 是給 console 用的。
中文大意：兩台沒有 Auto MDI-X 的舊 Router 連不通，該換哪種線？
<!-- /AI-ONLY -->

---

### Q5 [cabling] [難度 2]
Two switches in separate buildings are about 150 meters apart. The company wants the least expensive cabling that works. Which cable should it use?

A. UTP
B. Single-mode fiber
C. Multimode fiber
D. Rollover cable

<!-- AI-ONLY -->
答案：C
解析：UTP 最長 100 m，不夠。Single-mode fiber 也行但比 multimode 貴。Multimode fiber 支援超過 150 m 且較便宜，是最佳答案。
中文大意：兩棟樓相距約 150 公尺，要最省錢的可用線材。
<!-- /AI-ONLY -->

---

### Q6 [cabling] [難度 2]
Which two statements about UTP and fiber-optic cabling are true? (Choose two.)

A. Single-mode fiber supports longer distances than multimode fiber.
B. The maximum length of copper UTP Ethernet standards is 100 meters.
C. Fiber-optic cables leak a faint signal that can be intercepted.
D. Multimode fiber uses a narrower core than single-mode fiber.
E. 1000BASE-T uses only two of the four wire pairs.

<!-- AI-ONLY -->
答案：A、B
解析：C 錯：會漏出微弱訊號的是 UTP，光纖不會。D 錯：multimode 的核心「較寬」，single-mode 較窄。E 錯：1000BASE-T 使用全部 4 對（8 條線），10/100 Mbps 才用 2 對。
中文大意：關於 UTP 與光纖，哪兩個敘述正確？
<!-- /AI-ONLY -->

---

### Q7 [bits-bytes] [難度 2]
How long does it take, ideally and ignoring protocol overhead, to send a 250 MB file over a 1 Gbps link?

A. 0.25 seconds
B. 2 seconds
C. 25 seconds
D. 250 seconds

<!-- AI-ONLY -->
答案：B
解析：250 MB × 8 ＝ 2000 Mb，除以 1000 Mbps ＝ 2 秒（已用 python3 -I 驗算）。陷阱：忘記乘以 8（bits vs bytes）會得到 0.25 秒。
中文大意：理想 1 Gbps 線路傳 250 MB 檔案要幾秒？
<!-- /AI-ONLY -->

---

### Q8 [layers] [難度 2]
A server runs a web server (TCP port 80) and a file server (TCP port 21). Which information tells the server which service should receive an incoming message?

A. Destination MAC address
B. Destination IP address
C. Destination port number
D. Frame trailer

<!-- AI-ONLY -->
答案：C
解析：Layer 4 的 port number 用來區分同一台主機上的不同服務。IP 只負責找到那台主機；MAC 用於下一跳；trailer 用於檢查傳輸錯誤。
中文大意：伺服器同時跑網頁與檔案服務，靠什麼資訊決定交給哪個服務？
<!-- /AI-ONLY -->

---

### Q9 [pdu] [難度 2]
A host sends data using UDP. What are the PDU names at Layer 4 and Layer 2, in that order?

A. Segment, frame
B. Datagram, packet
C. Datagram, frame
D. Packet, frame

<!-- AI-ONLY -->
答案：C
解析：UDP 的 L4 PDU 叫 datagram（TCP 才叫 segment）；L2 的 PDU 叫 frame；packet 是 Layer 3。
中文大意：用 UDP 傳資料，L4 與 L2 的 PDU 名稱依序是？
<!-- /AI-ONLY -->

---

### Q10 [layers] [難度 2]
Which two items operate at Layer 2 of the TCP/IP model? (Choose two.)

A. MAC address
B. IP address
C. Port number
D. Ethernet frame header and trailer
E. Optical signal on a fiber cable

<!-- AI-ONLY -->
答案：A、D
解析：B 屬於 Layer 3；C 屬於 Layer 4；E 屬於 Layer 1。
中文大意：哪兩項屬於 Layer 2？
<!-- /AI-ONLY -->

---

### Q11 [console] [難度 2]
An engineer connects a laptop to the RJ-45 console port of a new Cisco router for the first configuration. Which cable and default serial settings apply?

A. Crossover cable; 9600 bps, 8 data bits, 1 stop bit, no parity, no flow control
B. Rollover cable; 9600 bps, 8 data bits, 1 stop bit, no parity, no flow control
C. Rollover cable; 115200 bps, 8 data bits, 2 stop bits, even parity, hardware flow control
D. Straight-through cable; 9600 bps, 7 data bits, 1 stop bit, no parity, no flow control

<!-- AI-ONLY -->
答案：B
解析：RJ-45 console 口用 rollover cable（pin 1↔8、2↔7……），不是 crossover。Cisco 預設序列參數是 9600 bps、8 data bits、1 stop bit、parity none、flow control none。
中文大意：第一次用筆電接 Router 的 RJ-45 console，要用哪種線、預設序列參數是什麼？
<!-- /AI-ONLY -->

---

### Q12 [cli-modes] [難度 1]
The prompt shows `SW1(config)#`. The engineer wants to view the running configuration without leaving this mode. What should be entered?

A. `show running-config`
B. `do show running-config`
C. `enable`
D. `exit` twice, then `show startup-config`

<!-- AI-ONLY -->
答案：B
解析：在 global configuration 模式直接下 `show` 會被拒絕（`% Invalid input detected at '^' marker.`）；加上 `do` 可以在 config 模式執行 Privileged EXEC 指令。C 是從 `>` 進入 `#` 用的；D 看的是 startup-config，不是 running-config。
中文大意：在 `(config)#` 不離開模式，怎麼看 running-config？
<!-- /AI-ONLY -->

---

### Q13 [passwords] [難度 3]
Refer to the output.

```
R1#show running-config
...
service password-encryption
!
hostname R1
!
enable secret 5 $1$Qt5x$MLCeHCHotXZEUHAcq8D0W0
enable password 7 08026F6028
```

An engineer is at the `R1>` prompt and enters `enable`. What must the engineer type at the password prompt? (The enable secret was configured as `Cisco` and the enable password as `CCNA`.)

A. 08026F6028
B. CCNA
C. CCNA first, then Cisco
D. Cisco

<!-- AI-ONLY -->
答案：D
解析：enable secret 與 enable password 並存時，只有 enable secret 有效；登入不會同時要求兩個密碼。設定檔裡的 `5 $1$…` 與 `7 0802…` 是顯示用的雜湊／編碼，不是要輸入的字。
中文大意：看設定檔輸出，進入 Privileged EXEC 要輸入哪個密碼？
<!-- /AI-ONLY -->

---

### Q14 [passwords] [難度 3]
On a router, `service password-encryption` was enabled and the configuration contains `enable password 7 08026F6028`. An engineer then enters `no service password-encryption` in global configuration mode. Which statement is true?

A. The existing type 7 password is converted back to clear text, and new passwords are encrypted.
B. The existing type 7 password stays encrypted, and passwords configured afterward are stored in clear text.
C. All passwords, old and new, remain encrypted.
D. The enable secret, if configured, becomes clear text.

<!-- AI-ONLY -->
答案：B
解析：關閉 service password-encryption 不會把已加密的字串還原；之後新設定的密碼就不再被加密。enable secret 本來就一直是加密的，不受這個指令影響（D 錯）。
中文大意：執行 `no service password-encryption` 後，新舊密碼各是什麼狀態？
<!-- /AI-ONLY -->

---

### Q15 [save-config] [難度 3]
An engineer enters the following commands on a new router, and then power is lost. After the router restarts, what is the hostname, and is the enable secret present?

```
Router>enable
Router#configure terminal
Router(config)#hostname R1
R1(config)#enable secret Cisco
R1(config)#end
R1#
```

A. Hostname R1; enable secret Cisco is present
B. Hostname Router; no enable secret
C. Hostname R1; no enable secret
D. Hostname Router; enable secret Cisco is present

<!-- AI-ONLY -->
答案：B
解析：這些變更只存在 running-config，從未存進 startup-config；重開機載入的是（不存在或舊的）startup-config，所以回到預設的 Router、沒有密碼。要保留必須用 `write`、`write memory` 或 `copy running-config startup-config` 存檔。
中文大意：改了 hostname 與 enable secret 但沒存檔就停電，重開機後狀態？
<!-- /AI-ONLY -->

---

**成績標準**：12/15 以上通過（+50 XP）。低於標準：列出弱點主題，換題重考。

**補充題庫（Dot 博士備用，不在 15 題內）**：OSI Layer 5/6/7 在 TCP/IP 五層模型中對應 Application；Auto MDI-X 的作用；Router 與 Switch 各看到哪一層的資訊。

**題型統計**：單選 13、選兩個 2（Q6、Q10）；CLI 輸出／情境判讀 4（Q12、Q13、Q14、Q15）。
