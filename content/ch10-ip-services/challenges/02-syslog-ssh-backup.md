---
id: ch10-c02
type: cli-sim
xp: 30
topics: [syslog, ssh, tftp, 4.5, 4.8, 4.9]
---

# 挑戰：封包城 NOC 的「三件套」

## 任務

**English task:** Configure R1 for secure SSHv2-only remote access (hostname, domain name, 2048-bit RSA key, local user, `transport input ssh`, 5-minute exec-timeout), Syslog logging (millisecond datetime timestamps, remote `logging host` at warnings level, 16384-byte informational RAM buffer, console `logging synchronous`), and back up running-config to a TFTP server.

Rooty 把一台剛從箱子拿出來的路由器丟到你桌上，標籤寫著 **R1**，是新分公司的出口路由器。

「今天有三件事，」他豎起三根手指，「第一，我不想再開車去分公司，所以要能**用 SSH 遠端登入**。第二，我要這台設備發生什麼事都有紀錄，**日記要寄到總部的 Syslog 伺服器**，而且我只想看警告以上，別讓我被 6 級的雜訊淹沒。第三，設定全部弄好之後，**備份到 TFTP 伺服器**，不然哪天它燒掉，我們又要從零開始。」

他頓了一下：「Telnet 這種明碼的東西，別讓我在 VTY 看見。」

你要在 R1 的 console 上完成全部設定，最後從 Admin PC 以 SSH 驗證。

## 拓樸

```
 Admin PC 10.10.10.5/24 ──┐
                          ├── SW1 ── g0/0 [ R1 ] 10.10.10.1/24
 SRV1 10.10.10.100/24 ────┘
 (Syslog UDP 514 / TFTP UDP 69)
```

初始狀態（玩家一開始看到的 R1）：

- hostname 還是預設的 `Router`
- `g0/0`：`10.10.10.1/24`，已啟用
- 沒有 domain name、沒有 RSA key、沒有使用者帳號、沒有 enable secret
- VTY 線路沒有任何設定
- 可 ping 通 Admin PC 與 SRV1

## 驗收條件

**English check:** Verify with `show ip ssh`, `show running-config | section line vty`, `show logging`, `copy running-config tftp:`, successful `ssh -l admin 10.10.10.1`, and rejected `telnet 10.10.10.1`.

玩家要做到（驗收時由 Rooty 逐條用指令檢查）：

1. **主機身分**：hostname 為 `R1`，domain name 為 `ccna.example`；有 enable secret；有本機帳號 `admin`（用 `secret`）。
2. **SSH**：已產生至少 2048 bit 的 RSA key；只允許 SSH v2；VTY 0–15 只接受 SSH（`transport input ssh`）並使用本機帳號登入（`login local`）；閒置 5 分鐘登出。
   - 檢查：`show ip ssh` 顯示 SSH Enabled - version 2.0；`show running-config | section line vty`。
3. **Syslog**：
   - log 訊息要有日期時間與毫秒時間戳記（`service timestamps log datetime msec`）。
   - 送到 SRV1（10.10.10.100），**只送 level 4（warnings）及更嚴重**。
   - 本機 buffer 16384 bytes、level informational。
   - console 的 log 不要打斷打字（`logging synchronous`）。
   - 檢查：`show logging`。
4. **備份**：把 running-config 以 `r1-backup.cfg` 為檔名備份到 SRV1 的 TFTP。
5. **遠端驗證**：在 Admin PC 上 `ssh -l admin 10.10.10.1` 可以登入並 `enable`；`telnet 10.10.10.1` 被拒絕。

## 提示

分三個階段，玩家每要求一次才升一級。

### 階段 A：SSH

- **L1**：還記得 SSH 的四步嗎？主機名 → 網域 → 金鑰 → VTY。你卡在哪一步？「RSA key 的名字從哪裡來？」
- **L2**：金鑰名稱是 hostname + domain name 組成的 FQDN。要用 `ip domain-name`、`crypto key generate rsa`（可直接帶 `modulus`）。VTY 要用本機帳號登入、只准 SSH。
- **L3**：骨架：`hostname …` → `ip domain-name …` → `crypto key generate rsa modulus …` → `username … secret …` → `ip ssh version …` → `line vty …` 下設 `login …` / `transport input …` / `exec-timeout …`。

### 階段 B：Syslog

- **L1**：訊息有 8 個級別，數字越小越嚴重。你要把「寄到伺服器」的門檻放在哪一級？
- **L2**：寄到伺服器用 `logging host`（或 `logging <ip>`）；伺服器的門檻用 `logging trap`；本機 buffer 用 `logging buffered`；時間戳記在 `service timestamps`。
- **L3**：骨架：`service timestamps log datetime …` / `logging host …` / `logging trap …` / `logging buffered 16384 …`；console 線路下 `logging synchronous`。

### 階段 C：備份

- **L1**：把「設定檔」搬到「網路上的伺服器」，用你在 Day 43 學的搬家指令。
- **L2**：`copy` 的來源是 running-config，目的是 `tftp:`。路由器會問你伺服器位址與檔名。
- **L3**：`copy running-config tftp:` → 位址填 `10.10.10.100` → 檔名填 `r1-backup.cfg`。成功會看到 `!` 與 `[OK - … bytes]`。

## AI-ONLY

<!-- AI-ONLY -->

### 標準答案（完整參考設定）

```
Router> enable
Router# configure terminal
Router(config)# hostname R1
R1(config)# ip domain-name ccna.example
R1(config)# enable secret ccna
R1(config)# username admin secret ccnp
R1(config)# crypto key generate rsa modulus 2048
R1(config)# ip ssh version 2
R1(config)# line vty 0 15
R1(config-line)# login local
R1(config-line)# transport input ssh
R1(config-line)# exec-timeout 5 0
R1(config-line)# exit
R1(config)# service timestamps log datetime msec
R1(config)# logging host 10.10.10.100
R1(config)# logging trap warnings
R1(config)# logging buffered 16384 informational
R1(config)# line console 0
R1(config-line)# logging synchronous
R1(config-line)# end
R1# write memory
R1# copy running-config tftp:
Address or name of remote host []? 10.10.10.100
Destination filename [r1-confg]? r1-backup.cfg
!!
[OK - xxxx bytes]
```

接受的變體（都算對）：`logging 10.10.10.100`；`logging trap 4`；`crypto key generate rsa` 後互動輸入 2048（或更大）；`exec-timeout 5`；`logging buffered 16384 6`；`copy running-config tftp://10.10.10.100/r1-backup.cfg`。順序可以不同，但 hostname 與 domain name 必須在 key 之前。

### 預期輸出（模擬器要產生）

key 產生：

```
R1(config)# crypto key generate rsa modulus 2048
The name for the keys will be: R1.ccna.example
% The key modulus size is 2048 bits
% Generating 2048 bit RSA keys, keys will be non-exportable...
[OK] (elapsed time was 3 seconds)

*Mar  1 00:05:11.201: %SSH-5-ENABLED: SSH 1.99 has been enabled
```

驗證：

```
R1# show ip ssh
SSH Enabled - version 2.0
Authentication timeout: 120 secs; Authentication retries: 3
...
R1# show logging
Syslog logging: enabled (...)
    Console logging: level debugging, ...
    Monitor logging: level debugging, ...
    Buffer logging:  level informational, ...
    Trap logging: level warnings, ...
        Logging to 10.10.10.100 ...
Log Buffer (16384 bytes):
...
```

Admin PC：

```
PC> ssh -l admin 10.10.10.1
Password:            ← 輸入 ccnp
R1> enable
Password:            ← 輸入 ccna
R1#
PC> telnet 10.10.10.1
% Connection refused by remote host
```

（`show logging` 與 `show ip ssh` 的細節欄位依平台不同，模擬器可省略 `...` 之處，但 level 與 server 位址必須與玩家設定一致。）

### 判定規則

通過：上述 5 條驗收條件全部成立。以玩家**實際設定的結果**為準，不要求與參考指令逐字相同。

### 故障注入清單（讓 Rooty 追問或讓玩家踩雷時使用）

| 玩家做法 | 模擬器行為 |
|---|---|
| 沒改 hostname 就 `crypto key generate rsa` | `% Please define a hostname other than Router.` |
| 改了 hostname 但沒設 domain 就產生 key | `% Please define a domain-name first.` |
| 沒有 RSA key 就下 `ip ssh version 2` | 提示需先建立 RSA key（`Please create RSA keys (of at least 768 bits size) to enable SSH v2.`），SSH 仍是 disabled |
| key modulus 小於 768 且設了 `ip ssh version 2` | v2 不會啟用（至少需 768 bits），提示改長 key |
| `transport input telnet` 或沒設 transport input ssh | Admin PC `ssh` 連不上：`% Connection refused by remote host` |
| VTY 只下 `login` 或沒設 `login local` | 以 SSH 登入失敗（SSH 必須有使用者名稱，要用 `login local`），Rooty 提示「SSH 需要帳號」 |
| 沒設 `enable secret` | SSH 登入後 `enable` 無法進入特權模式 |
| `logging trap 6` 或 `informational` | 通過階段但不符合條件 3，Rooty：「我說只看警告以上。6 級會把介面上下線這類訊息都寄過來。」 |
| `logging buffered` 沒給 level | 預設 level 為 debugging，不符合條件 3（需 informational）；提示要明確指定 |
| 把 `logging trap` 當成設定本機 buffer | Rooty 追問：「trap 是控制寄去哪裡的門檻？」 |
| `copy running-config tftp:` 位址打錯（例如 10.10.10.10） | `%Error opening tftp://10.10.10.10/r1-backup.cfg (Timed out)`（模擬器可回報逾時） |
| 在 VTY 連線看不到 log | 提醒：`terminal monitor` 要每個 session 輸入（這是考點，不是必要條件） |

### 常見錯誤對應提示

- 「key 產生不了」→ 回到 L1：hostname 與 domain name 都要有。
- 「ssh 被拒絕」→ 看 `show running-config | section line vty` 的 `transport input`。
- 「伺服器沒收到 log」→ 先 `ping 10.10.10.100`，再看 `show logging` 的 `Logging to` 是否有該位址。
- 「備份完成但想還原」→ 提醒 `copy tftp: startup-config` 會覆蓋 NVRAM，`copy tftp: running-config` 則是合併。

### 彩蛋（Hex）

玩家完成備份後，模擬器附帶輸出 SRV1 的 TFTP 目錄（flavor text，只在劇情中出現）：

```
SRV1 tftp-root/
  r1-backup.cfg
  hex.txt          ← 你沒傳過這個檔案
```

Rooty 的反應：「…… 這個檔案不是你的。先別動，我晚點處理。」（伏筆，第 11 章 Hex 正式登場。若玩家問 `hex.txt` 是什麼，只回答：「還不是時候。」）

### 通關對話

- 一次通過：Rooty 點頭：「還行。」並具體稱讚：「你先建 hostname 和 domain，才產生 key；trap 的門檻設在 warnings，沒被 6 級雜訊淹沒。備份也有做。」
- 使用 L3 才過關：XP 減半，把 `ssh`（或 `syslog`、`tftp`，依卡關階段）加入 `weak_topics`。

<!-- /AI-ONLY -->
