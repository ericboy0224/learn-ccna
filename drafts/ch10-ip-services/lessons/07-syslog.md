---
id: ch10-l07
title: Syslog：設備的日記本
days: [41]
videos: [RaQPSKQ4J5A, -R_CYM6Wm-Y]
exam: [4.5]
xp: 10
---

# Syslog：設備的日記本

╔═ 第 10 章 · IP 服務中心 ═╗

## 故事鉤子

凌晨三點，分公司的 R3 重開機了。隔天早上老闆問：「昨晚發生什麼事？」你翻遍 CLI，什麼都找不到，因為重開機後記憶體清空了。Rooty 看著你，淡淡地說：「設備會寫日記，你只是沒叫它把日記寄出去。」

## 比喻

叮！Switchy 舉起一本小冊子：Syslog 就是設備的**日記本**。每發生一件事（介面斷線、鄰居上線、有人進設定模式），設備就寫一行日記。日記可以：

- 大聲唸給你聽（**console**，你正站在設備旁）；
- 偷偷寫在桌上的便條紙（**buffer**，存在 RAM，斷電就沒了）；
- 影印一份寄給總部檔案室（**Syslog server**，集中保存，設備燒了也查得到）。

比喻在此為止：Syslog 不是人手寫的，而是設備依 facility 與 severity 自動產生；寄去 server 用 **UDP**，沒有確認機制，網路擁塞時日記可能「寄丟」；Syslog 也只能被動收，server 不能反過來向設備「要」資料（那是 SNMP Get）。

## 正式說明

**Syslog** 是記錄事件日誌（log）的業界標準協定。設備把事件格式化成一行訊息，送到不同的「目的地」。它跟 NTP 是好搭檔：各設備時間準了，才能把不同設備的日記按時間對起來。

### 訊息格式

```
000012: *Mar  1 00:10:21.123: %LINK-3-UPDOWN: Interface GigabitEthernet0/0, changed state to up
 序號      時間戳記             設施  嚴重 助記碼   描述
```

| 欄位 | 說明 |
|---|---|
| 序號 sequence number | 訊息順序；**可選**，預設不顯示 |
| 時間戳記 timestamp | 事件發生時間；**可選**，強烈建議開 |
| facility（設施） | 哪個行程/元件產生的，例如 `LINK`、`OSPF`、`SYS` |
| severity（嚴重度） | 0–7 的數字 |
| mnemonic（助記碼） | 事件的短代號，例如 `UPDOWN`、`ADJCHG`、`CONFIG_I` |
| description（描述） | 實際發生什麼事 |

認法：`%` 後面是 **設施-嚴重度-助記碼**，冒號之後才是描述。

補充：Cisco 訊息裡的 facility 寫成 `LINK`、`OSPF`、`SYS` 這種元件名稱；RFC 5424 的 syslog 封包本身則用 0–23 的數值 facility 碼（例如 kern、user、local0–local7），與 severity 組合成 PRI 值。CCNA 考的是前者（看訊息拆欄位）。

### 8 個 severity level（一定要背）

| 數字 | 關鍵字 | 意思 |
|---|---|---|
| 0 | Emergency | 系統已無法使用 |
| 1 | Alert | 必須立刻處理 |
| 2 | Critical | 嚴重狀況 |
| 3 | Error | 錯誤 |
| 4 | Warning | 警告 |
| 5 | Notification（RFC 叫 Notice） | 正常但值得注意 |
| 6 | Informational | 一般資訊 |
| 7 | Debugging | 除錯細節 |

**數字越小越嚴重。** RFC 5424 也說各廠牌對嚴重度的解讀不盡相同，所以 Cisco 的 Warning 不一定等於別家的 Warning。

### 訊息送去哪

| 目的地 | 預設 | 設定指令 |
|---|---|---|
| Console（console 線） | 開，level 0–7 全收 | `logging console [level]` |
| VTY（Telnet/SSH 連線） | 關 | `logging monitor [level]`，且每次連線還要 `terminal monitor` |
| Buffer（RAM） | 考試觀點：預設有，level 0–7（實機依平台/版本而異；Packet Tracer 預設關閉，需自己 `logging buffered`） | `logging buffered [大小] [level]`；看用 `show logging` |
| 外部 Syslog server | 關，要自己設 | `logging host <IP>`（或 `logging <IP>`）＋ `logging trap [level]` |

Syslog server 用 **UDP 514** 收訊息。送往 server 的 level 由 `logging trap` 決定，沒設的話 Cisco 預設為 **informational（0–6）**，所以 level 7 的 debug 訊息預設不會送到 server。

### level 的「以上」陷阱

指定一個 level，代表**該級以及更嚴重**（數字更小）的都會收。`logging buffered 6` 收到的是 **0–6**，不含 7。

### 其他好用指令

- `service timestamps log datetime msec`：訊息加上日期時間（`uptime` 則顯示開機後多久）；`msec` 在真實 IOS 是選項，Packet Tracer 則必須加。
- `service sequence-numbers`：加序號。
- `line console 0` → `logging synchronous`：訊息跳出來打斷你打字時，會把你已打的指令換行重印，不再黏成一團。

### Syslog vs SNMP

| | Syslog | SNMP |
|---|---|---|
| 方向 | 設備主動**推**日誌給 server | server 可 Get（拉）、Set（改設定） |
| 用途 | 事件記錄、排錯 | 查詢與管理設備變數（MIB） |

兩者互補，不是二選一。

## 指令與輸出

```
R1(config)# service timestamps log datetime msec
R1(config)# service sequence-numbers
R1(config)# logging buffered 8192 informational
R1(config)# logging host 192.168.1.100
R1(config)# logging trap warnings
R1(config)# line console 0
R1(config-line)# logging synchronous
R1(config-line)# end
```

關掉再打開介面，console 會看到：

```
R1(config)# interface g0/0
R1(config-if)# shutdown
*Mar  1 00:20:05.411: %LINK-5-CHANGED: Interface GigabitEthernet0/0, changed state to administratively down
*Mar  1 00:20:06.411: %LINEPROTO-5-UPDOWN: Line protocol on Interface GigabitEthernet0/0, changed state to down
```

一次 `shutdown` 出現兩行：一行對應 `show ip interface brief` 的 **Status**，一行對應 **Protocol**。

離開設定模式也會有日記：

```
R1# 
*Mar  1 00:21:40.002: %SYS-5-CONFIG_I: Configured from console by console
```

驗證：

```
R1# show logging
Syslog logging: enabled (...)
    Console logging: level debugging, ...
    Monitor logging: level debugging, ...
    Buffer logging:  level informational, ...
    Trap logging: level warnings, ...
        Logging to 192.168.1.100 ...
Log Buffer (8192 bytes):
...
```

（`show logging` 的細節數字隨平台與版本不同，這裡只列重點行。）

## 考試會怎麼考

1. **訊息拆解**：給一行 `%OSPF-5-ADJCHG: ...`，問 facility（OSPF）、severity（5 或 notification）、mnemonic（ADJCHG）。
2. **背 8 個 level**：Level 1 是 Alert，Level 6 是 Informational。有拖拉配對題。
3. **`logging buffered 6` 收哪些？** 0 到 6，不是只有 6。
4. **預設目的地（選兩個）**：console 與 buffer；不是 VTY、不是外部 server。
5. **可選欄位**：timestamp 與 sequence number 會因設定而不顯示。
6. **陷阱**：level 5 在 RFC 叫 Notice，在 Cisco CLI 叫 **Notification**，兩個名字都要認得。

## Exam Keywords

| English term | 中文 | 一句英文定義（考試措辭）|
|---|---|---|
| Syslog | 系統日誌協定 | An industry-standard protocol for message logging; servers listen on UDP port 514. |
| facility | 設施 | Identifies the process or component that generated the message, such as LINK or OSPF. |
| severity level | 嚴重度等級 | A number from 0 (Emergency) to 7 (Debugging); a lower number is more severe. |
| mnemonic | 助記碼 | A short code in the message that identifies what happened, such as UPDOWN or ADJCHG. |
| Notification (Notice) | 通知（level 5） | Severity 5; the RFC calls it Notice and Cisco IOS calls it Notification. |
| `logging buffered` | 記憶體緩衝區日誌 | Stores log messages in RAM; view them with `show logging`. |
| `logging host` | 外部 Syslog server | Sends log messages to an external Syslog server; level is set by `logging trap`. |
| `terminal monitor` | 在 VTY 顯示日誌 | Displays log messages in the current Telnet or SSH session only. |
| `service timestamps` | 時間戳記設定 | Controls whether log messages include a timestamp (datetime or uptime). |
| `logging synchronous` | 日誌同步 | Reprints your partially typed command on a new line after a log message interrupts it. |

## 記憶口訣

**E**very **A**wesome **C**isco **E**ngineer **W**ill **N**eed **I**ce cream **D**aily
= Emergency 0、Alert 1、Critical 2、Error 3、Warning 4、Notification 5、Informational 6、Debugging 7。

## Check-in

**Q1.** Consider the following Syslog message:
`%LINK-3-UPDOWN: Interface GigabitEthernet0/0, changed state to up`
Which option correctly identifies the facility, severity level, and mnemonic?
- A. Facility `UPDOWN`, Severity `3` (Error), Mnemonic `LINK`
- B. Facility `LINK`, Severity `3` (Error), Mnemonic `UPDOWN`
- C. Facility `LINK`, Severity `3` (Critical), Mnemonic `UPDOWN`
- D. Facility `SYS`, Severity `3` (Warning), Mnemonic `UPDOWN`

**Q2.** Router R1 is configured with `logging buffered 4`. Which Syslog severity levels are stored in the RAM log buffer?
- A. Level 4 only
- B. Levels 4, 5, 6, and 7
- C. Levels 0, 1, 2, 3, and 4
- D. Levels 0 through 6

**Q3.** An administrator connects to R1 via SSH and shuts down an interface, but no Syslog messages appear in the SSH session even though `logging monitor` is enabled. Which EXEC command enables live log display for the current VTY session, and what UDP port does an external Syslog server listen on?
- A. `logging synchronous`; UDP 514
- B. `terminal monitor`; UDP 514
- C. `logging trap debugging`; UDP 162
- D. `terminal monitor`; TCP 514

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：在 `%LINK-3-UPDOWN: ...` 訊息中，何者正確指出 facility、severity 與 mnemonic？
`%` 後面的格式是 `facility-severity-mnemonic`：facility = `LINK`、severity = `3`（Error，2 才是 Critical，4 是 Warning）、mnemonic = `UPDOWN`。

**Q2 答案：C。**
中文大意：R1 設定了 `logging buffered 4`，哪些嚴重度等級會存入 RAM buffer？
指定某個 severity level 時，代表「該級及更嚴重（數字更小）」都收，所以 `4` 收 **0–4**（Emergency 到 Warning），不含 5–7。

**Q3 答案：B。**
中文大意：SSH 連進 R1 看不到即時 log（已有 `logging monitor`），需在目前連線補哪個 EXEC 指令？外部 Syslog server 監聽哪個 port？
每次新開 SSH/Telnet 連線都必須在 privileged EXEC 下 `terminal monitor`；傳統 Syslog server 監聽 **UDP 514**。

**答錯引導：** Q2 若選 B（4–7），提醒「數字越小越嚴重，0 是最緊急的 Emergency，警報系統怎麼可能漏掉 0？」
<!-- /AI-ONLY -->

## 來源

- RFC 5424 — The Syslog Protocol（facility 0–23、severity 0–7）：https://datatracker.ietf.org/doc/html/rfc5424
- Cisco Catalyst 9300 System Management Configuration Guide — Configuring System Message Logs (`logging trap` 預設 informational、console 預設 debugging)：https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-6/configuration_guide/sys_mgmt/b_176_sys_mgmt_9300_cg/configuring_system_message_logs.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 4.5）：https://learningnetwork.cisco.com/s/ccna-exam-topics
