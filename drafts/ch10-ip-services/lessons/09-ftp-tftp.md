---
id: ch10-l09
title: FTP 與 TFTP：設備的搬家公司
days: [43]
videos: [50hcfsoBf4Q, W9PLvA2wZ28]
exam: [4.9]
xp: 10
---

# FTP 與 TFTP：設備的搬家公司

╔═ 第 10 章 · IP 服務中心 ═╗

## 故事鉤子

R1 的作業系統（IOS）太舊，有個漏洞被點名了。Rooty 遞給你一張新版映像檔的下載單：「去，把新版放進 R1。」你左右看看，沒有 USB 孔、也沒有人可以幫你搬。「用網路搬。」他說，「問題是，用哪一台搬家公司？」

## 比喻

叮！Switchy 笑嘻嘻地擺出兩輛貨車：

- **TFTP**：小型三輪車。簡單、快、沒有門禁（不問你是誰），只會「搬一個檔案過去」或「搬一個檔案回來」，連「倉庫裡有什麼東西？」都不能問。
- **FTP**：正式貨運公司。有登入（帳號密碼）、有清單（列出檔案）、能開新資料夾、刪檔案，功能多很多。

兩個都沒把貨物加密，都是明碼，所以想要安全，要另外加料（後面會說）。

比喻在此為止：貨車是實體搬運，網路上的檔案是被「複製」過去，來源檔案仍在原處；TFTP 也不是毫無保障，它自己會用 Ack 與計時器確認每一包有沒有送到（見下一節）。

## 正式說明

兩者都是 **client-server** 的檔案傳輸協定，能把檔案從 server 複製到 client，也能反過來。網管最常用的情境：**升級 IOS**（從 server 下載新版映像檔到設備的 flash，再重開機），或**備份設定檔**。

| | FTP（File Transfer Protocol） | TFTP（Trivial File Transfer Protocol） |
|---|---|---|
| 年代 | 1971 | 1981 |
| 傳輸層 | **TCP** | **UDP** |
| 埠號 | **TCP 21（控制）＋ TCP 20（Active 模式資料）** | **UDP 69** |
| 驗證 | 帳號 + 密碼 | **沒有** |
| 加密 | 沒有（明碼） | 沒有（明碼） |
| 功能 | 複製檔案、列目錄、建/刪目錄… | 只能複製檔案 |
| 適合 | 一般檔案傳輸 | 受控環境中快速傳小檔案 |

### TFTP 怎麼在 UDP 上保持可靠

UDP 本身不重送，但 TFTP 自己在應用層補了功能：**每一個資料訊息都要有 Ack（確認）**，沒收到就靠計時器重送。這種「送一個、等確認、再送下一個」叫 **lock-step**。效率不如 TCP 的滑動視窗，但夠用。

補充（考綱外）：TFTP client 的第一個請求送往 UDP 69，之後 client 與 server 各自改用隨機 port（稱 TID）進行傳輸，所以 69 只出現在第一個封包。

### FTP 的兩條連線

- **控制連線（control）**：**TCP 21**，client 發 FTP 指令，server 回覆，整個過程一直開著。
- **資料連線（data）**：需要傳檔時才建立、傳完就關。在 **Active 模式** 下由 server 從 **TCP 20** 主動連向 client；在 **Passive 模式（`PASV`）** 下由 server 在控制連線回報一個 **臨時高埠（ephemeral port > 1023）**，再由 client 主動連向該埠（**不是**連 TCP 20）。

資料連線有兩種模式（只管資料連線，控制連線永遠是 client 主動發起連向 TCP 21）：

| 模式 | 誰發起資料連線 | 伺服器端資料埠 | 什麼時候用 |
|---|---|---|---|
| **Active（主動，預設）** | **Server** 發起 | **TCP 20** | 一般沒有嚴格入站防火牆的環境 |
| **Passive（被動）** | **Client** 發起 | 協商的 **臨時高埠（> 1023）** | client 在防火牆／NAT 後面時（防火牆通常擋掉外面主動打進來的連線） |

### 更安全的選擇

- **FTPS**（FTP over SSL/TLS）：FTP 加上加密，是 FTP 的升級版。
- **SFTP**（SSH File Transfer Protocol）：**另一個**協定，建立在 SSH 上，只是名字長得像。

### IOS 的檔案系統（認識就好）

| 類型 | 說明 |
|---|---|
| flash（disk） | 放 IOS 映像檔；開機時會被載入 RAM |
| NVRAM | 非揮發性 RAM，斷電不消失；放 **startup-config** |
| opaque | 內部用的邏輯系統 |
| network | 外部檔案系統，例如 FTP/TFTP server |

用 `show file systems` 查看。

## 指令與輸出

升級 IOS（以 TFTP 為例；server 在 10.0.0.1）：

```
R1# show version
...
R1# show flash
...
R1# copy tftp: flash:
Address or name of remote host []? 10.0.0.1
Source filename []? c2900-universalk9-mz.SPA.155-3.M4a.bin
Destination filename [c2900-universalk9-mz.SPA.155-3.M4a.bin]? 
Accessing tftp://10.0.0.1/c2900-universalk9-mz.SPA.155-3.M4a.bin...
Loading c2900-universalk9-mz.SPA.155-3.M4a.bin from 10.0.0.1: !!!!!!!!!!!!!!!!!!
[OK - xxxxxxxx bytes]
```

（檔名與大小只是示意，依你下載的映像檔而定。）

接著讓路由器用新映像開機、存檔、重開、驗證，最後刪除舊檔：

```
R1# configure terminal
R1(config)# boot system flash:c2900-universalk9-mz.SPA.155-3.M4a.bin
R1(config)# end
R1# write memory
R1# reload
...
R1# show version
R1# delete flash:<舊映像檔名>
```

- `boot system` 沒有存檔就重開，不會生效。
- 沒下 `boot system`，路由器會用 flash 裡找到的**第一個** IOS 檔開機。

改用 FTP：要先設路由器登入 FTP server 用的帳號密碼（server 上也要有同一組）：

```
R2(config)# ip ftp username jeremy
R2(config)# ip ftp password ccna
R2(config)# end
R2# copy ftp: flash:
```

備份設定檔到 TFTP server：

```
R4# copy running-config tftp:
Address or name of remote host []? 192.168.1.2
Destination filename [r4-confg]? r4config
!!
[OK - xxxx bytes]
```

還原：`copy tftp: startup-config` 會**整個覆蓋** NVRAM 裡的 startup-config（不用先清空 NVRAM），但要 `copy startup-config running-config` 或 reload 才會套用到運行中的設備；`copy tftp: running-config` 則是**與現有設定合併**（不會刪掉原有但檔案裡沒有的指令）。

## 考試會怎麼考

1. **埠號**：FTP 控制 TCP 21、Active 資料連線 TCP 20（Passive 模式用協商的臨時高埠 > 1023）；TFTP UDP 69。
2. **TFTP 做不到的事（選兩個）**：列出檔案清單、建立目錄、驗證使用者。它只會複製檔案。
3. **防火牆後的 client** 要用 FTP **passive** 模式（client 發起資料連線）。
4. **`copy tftp: flash:`** 方向是「來源 → 目的」。
5. **UDP 與 TCP 的應用題**：TFTP 與 SNMP 用 UDP；FTP、HTTP、SMTP 用 TCP。
6. 陷阱：**FTPS ≠ SFTP**。FTPS 是 FTP 加 TLS；SFTP 是 SSH 的檔案傳輸，是不同協定。
7. startup-config 存在 **NVRAM**。

## Exam Keywords

| English term | 中文 | 一句英文定義（考試措辭）|
|---|---|---|
| FTP（File Transfer Protocol） | 檔案傳輸協定 | Transfers files over TCP using port 21 for control and port 20 for data, with username and password authentication. |
| TFTP（Trivial File Transfer Protocol） | 簡單檔案傳輸協定 | A lightweight protocol that only copies files to or from a server over UDP port 69, with no authentication. |
| control connection / data connection | 控制連線／資料連線 | FTP uses TCP 21 to send commands and a separate TCP 20 connection to transfer data. |
| active mode | 主動模式 | The default FTP mode, in which the server initiates the data connection. |
| passive mode | 被動模式 | An FTP mode in which the client initiates the data connection; used when the client is behind a firewall. |
| lock-step | 逐一確認 | TFTP sends one data message, waits for its Ack, then sends the next. |
| FTPS vs SFTP | FTP 加 TLS vs SSH 檔案傳輸 | FTPS is FTP secured with SSL/TLS; SFTP is a different protocol that runs over SSH. |
| NVRAM | 非揮發性記憶體 | Non-volatile RAM that stores the startup-config and keeps its contents without power. |
| `copy tftp: flash:` | 複製 TFTP 檔案到 flash | Copies a file from a TFTP server (source) to the flash (destination) of the device. |
| `boot system` | 指定開機映像檔 | Tells the router which IOS image in flash to load; save the configuration before reload or it will not take effect. |

## 記憶口訣

- **FTP「2 條線」：21 指揮、20 搬貨**（指揮官編號比較大，先下令）。
- **TFTP＝Trivial（瑣碎）＝69 小事一樁**，UDP、免登入、只搬檔。
- **Active：server 主動；Passive：client 主動（躲在防火牆後面的人要主動出擊）**。

## Check-in

**Q1.** Which two operations are NOT supported by TFTP? (Choose two.)
- A. Copying a file from a TFTP server to a router
- B. Creating a new directory on the server
- C. Listing the files stored on the server
- D. Uploading a running configuration to a TFTP server

**Q2.** Router R1 sits behind a stateful firewall and must download an image from an external FTP server. Which FTP mode should be used, and which device initiates the data connection?
- A. Active mode; the server initiates from TCP port 20
- B. Passive mode; the client initiates to an ephemeral port provided by the server
- C. Passive mode; the server initiates to TCP port 21
- D. Active mode; the client initiates to TCP port 20

**Q3.** You want a router to boot from a new IOS image stored in flash on the next reload. Which command sets the boot image, and what step must you perform before issuing `reload`?
- A. `copy flash: startup-config`, then `erase nvram:`
- B. `boot system flash:<filename>` in global config, then save with `write memory` (or `copy running-config startup-config`)
- C. `boot system flash:<filename>` in privileged EXEC, no save needed
- D. `ip ftp boot flash:<filename>`, then `reload`

<!-- AI-ONLY -->
**Q1 答案：B、C。**
中文大意：哪兩項操作是 TFTP 不支援的？（複選兩項）
TFTP 只支援上傳與下載檔案（複製檔案），不支援建立目錄、列出伺服器檔案清單或帳號密碼驗證。

**Q2 答案：B。**
中文大意：R1 在狀態防火牆後方要向外部 FTP server 下載映像檔，該用哪種 FTP 模式、由誰發起資料連線？
防火牆通常會阻擋外部 server 主動連入，因此要用 **Passive（被動）模式**，由 **client（R1）** 主動連向 server 透過控制連線告知的**臨時高埠（ephemeral port > 1023）**。

**Q3 答案：B。**
中文大意：要讓路由器下次重開機載入 flash 裡的新映像檔，需下哪個指令，且 `reload` 前必做哪一步？
在 global config 下 `boot system flash:<檔名>`，並在 `reload` 前執行 `write memory`（或 `copy running-config startup-config`）存進 NVRAM，否則重開後設定會遺失。

**答錯引導：** Q2 若誤以為 Passive 模式也連 TCP 20，提醒「Passive 是由 server 開一個高埠給 client 連；TCP 20 是 Active 模式下 server 主動連出來的來源埠。」
<!-- /AI-ONLY -->

## 來源

- RFC 959 — File Transfer Protocol (FTP)（Active TCP 20 vs Passive `PASV` 臨時埠）：https://datatracker.ietf.org/doc/html/rfc959
- RFC 1350 — The TFTP Protocol (Revision 2)（UDP 69 與 TID / lock-step）：https://datatracker.ietf.org/doc/html/rfc1350
- Cisco Catalyst 9500 System Management Configuration Guide（`copy ... running-config` 合併行為）：https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9500/software/release/16-11/configuration_guide/sys_mgmt/b_1611_sys_mgmt_9500_cg/configuration_replace_and_configuration_rollback.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 4.9）：https://learningnetwork.cisco.com/s/ccna-exam-topics
