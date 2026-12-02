---
id: ch01-l07
title: 設定檔與密碼：running-config、enable secret
days: [4]
videos: [IYbtai7Nu2g, SDocmq1c05s]
exam: [5.3]
xp: 10
---

## 故事鉤子

Switchy 在 Router 上貼了一張便利貼：「enable 密碼：CCNA」，旁邊多了一行潦草的字跡：「好密碼。——H」。叮！Switchy 一臉茫然：「H 是誰？我沒寫這行啊……」Rooty 的眉頭皺了一下，沒說話。（Hex 的第一個足跡。）

## 比喻

叮！設備有兩份「筆記本」：

- **running-config**＝你桌上的**便條紙**：正在用、隨時可改，但斷電就沒了。
- **startup-config**＝收進**抽屜裡的檔案夾**：開機時會從這裡讀。想保留，就得「存檔」（把便條紙抄進檔案夾）。

密碼則像鎖：`enable password` 是用透明膠帶貼的鎖，`service password-encryption` 是在上面蓋一塊布（一扯就開），`enable secret` 才是真的鎖。

> 比喻在此為止：type 7 並非「完全沒保護」——它只擋得住肩膀後面偷看；也不是「布」那麼簡單，任何人拿到設定檔都能用現成工具還原。真實設備的 running-config 存在 RAM，startup-config 存在 NVRAM。

## 正式說明

**兩份設定檔**

| 名稱 | 位置（補充） | 說明 |
|---|---|---|
| running-config | RAM | 目前生效的設定；你下的指令會直接改它 |
| startup-config | NVRAM | 設備重開機時載入的設定 |

- 沒存檔就重開機，所有改動都會消失。
- 從沒存過時：`show startup-config` 會顯示 `startup-config is not present`。
- **三種存檔方式**（都在 Privileged EXEC）：`write`、`write memory`、`copy running-config startup-config`，效果相同。

**保護 Privileged EXEC 的密碼**

| 指令 | 在設定檔看到的樣子 | 強度 |
|---|---|---|
| `enable password CCNA` | 明碼 `enable password CCNA` | 最弱，任何人瞄到就知道 |
| 加上 `service password-encryption` | `enable password 7 08026F6028` | **type 7**，Cisco 自家的弱加密，網路上有工具秒破；只能防人「從肩膀後面偷看」 |
| `enable secret Cisco` | `enable secret 5 $1$Qt5x$MLCeHCHotXZEUHAcq8D0W0` | **type 5**，MD5 雜湊，強得多 |

- 數字（`7`、`5`）表示用哪一種加密／雜湊方式。
- 如果 `enable password` 與 `enable secret` 同時存在，**只有 enable secret 有效**，`enable password` 被忽略（但設定檔裡還留著）。
- `service password-encryption` 對 `enable secret` **沒有影響**，因為 secret 本來就一直是加密的。

**`service password-encryption` 的行為**

| 動作 | 現有密碼 | 之後新設的密碼 |
|---|---|---|
| 開啟 | 立刻被加密 | 也會被加密 |
| `no service password-encryption` | **不會**被還原，仍是加密 | 變成明碼 |

**其他重點**

- 密碼區分大小寫，輸入時不顯示。連錯 3 次會看到 `% Bad secrets`。
- `hostname R1`：在 global configuration 設定設備名稱。
- `no <指令>`：取消先前設定的指令。
- `do <EXEC 指令>`：在 config 模式直接執行 `show` 之類的指令，不用先退出去。例如 `do show running-config`；可縮寫為 `do sh run`。
- 考試用的最佳實務：用 `enable secret`，不要用 `enable password`。

## 指令與輸出

```
Router>enable
Router#configure terminal
Enter configuration commands, one per line.  End with CNTL/Z.
Router(config)#hostname R1
R1(config)#enable password CCNA
R1(config)#end
R1#show running-config
Building configuration...

Current configuration : 482 bytes
!
version 15.1
no service timestamps log datetime msec
no service timestamps debug datetime msec
no service password-encryption
!
hostname R1
!
enable password CCNA
!
...
R1#show startup-config
startup-config is not present
```

```
R1#configure terminal
Enter configuration commands, one per line.  End with CNTL/Z.
R1(config)#service password-encryption
R1(config)#enable secret Cisco
R1(config)#do show running-config
...
service password-encryption
!
hostname R1
!
enable secret 5 $1$Qt5x$MLCeHCHotXZEUHAcq8D0W0
enable password 7 08026F6028
!
...
R1(config)#end
R1#write
Building configuration...
[OK]
R1#show startup-config
Using 505 bytes
!
version 15.1
...
```

```
R1>enable
Password: 
Password: 
Password: 
% Bad secrets
```

```
R1#copy running-config startup-config
Destination filename [startup-config]? 
Building configuration...
[OK]
```

說明：`Using 505 bytes` 是 Packet Tracer 的寫法（真實 IOS 會顯示 `Using 505 out of <NVRAM 容量> bytes` 這類格式），重點是看到有設定內容。以上 `$1$Qt5x$...` 雜湊與 `08026F6028` 皆已實際驗算過，對應密碼 `Cisco` 與 `CCNA`。

本例中 `enable password CCNA` 與 `enable secret Cisco` 同時存在，登入要輸入的是 **Cisco**，輸入 CCNA 會被拒絕。

## 考試會怎麼考

1. **哪個最安全**：`enable secret`（type 5）> `enable password` + `service password-encryption`（type 7）> `enable password`（明碼）。
2. **兩者並存**：只有 enable secret 有效。
3. **no service password-encryption**：已加密的不會變回明碼，新設的才是明碼。
4. **看懂 `show running-config` 的數字**：`7` 是 Cisco 弱加密、`5` 是 MD5。
5. **存檔**：三個指令等價。陷阱：只改了 running-config 沒存，重開機會消失。
6. **陷阱**：密碼不是被 `service password-encryption` 改掉，只是顯示方式不同；登入時還是要打原本的密碼。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| running-config | 執行中設定 | The active configuration file; changes you type take effect in it immediately. |
| startup-config | 啟動設定 | The saved configuration file that is loaded when the device restarts. |
| `copy running-config startup-config` | 存檔指令 | Saves the running configuration; `write` and `write memory` do the same. |
| enable password | 明碼的 enable 密碼 | Protects Privileged EXEC mode; stored in clear text unless service password-encryption is on. |
| enable secret | enable 加密密碼 | Protects Privileged EXEC mode; always stored as a hash (type 5 MD5) and takes precedence. |
| service password-encryption | 密碼加密服務 | Encrypts current and future plain-text passwords with weak type 7 encryption. |
| Type 7 / Type 5 | 加密類型 7／5 | Type 7 is Cisco's reversible weak encryption; type 5 is an MD5 hash. |
| `do` | do 指令 | Runs a Privileged EXEC command from a configuration mode. |

## 記憶口訣

「**secret 勝 password**」；加密數字「**7 弱 5 強**」（考試範圍內）。存檔三招：「**w、wr mem、copy run start**」。

## Check-in

**Q1.** A configuration contains both `enable secret 5 $1$...` and `enable password 7 0802...`. Which password must you enter to reach Privileged EXEC mode?
A. The enable password　B. The enable secret　C. Either one　D. Neither; no password is needed

**Q2.** True or False: After you enter `no service password-encryption`, passwords that were already encrypted revert to plain text.

**Q3.** You change the hostname on R1 but do not save the configuration, and the router reloads. What happens to the new hostname?
A. It is kept because running-config is stored in NVRAM　B. It is lost, and the device uses the hostname in startup-config　C. It is saved automatically at reload　D. The router will not boot

<!-- AI-ONLY -->
**Q1** 答案：B。中文大意：設定檔同時有 enable secret 與 enable password，進入 Privileged EXEC 要輸入哪個？enable secret 的優先權較高，enable password 會被忽略。

**Q2** 答案：False。中文大意：關閉 service password-encryption 後，已加密的密碼會變回明碼，對嗎？不會；已加密的維持原樣，只有之後新設定的密碼才會是明碼。

**Q3** 答案：B。中文大意：改了 hostname 沒存檔就重開機，會怎樣？running-config 存在 RAM，重開機就消失；設備會使用 startup-config 裡的設定（沒有就是預設的 Router 或上次存檔時的名稱）。
<!-- /AI-ONLY -->

## 來源

- 逐字稿 `IYbtai7Nu2g`、`SDocmq1c05s`：running/startup-config、三種存檔指令、type 7 / type 5、`do`、`% Bad secrets`。
- 外部補充：`show startup-config` 顯示 NVRAM 內容，輸出含 `Using X out of Y bytes`：https://cisco.com/E-Learning/bulk/public/tac/cim/cib/using_cisco_ios_software/cmdrefs/show_startup-config.htm 與 https://www3-realm.cisco.com/en/US/docs/ios/12_2/configfun/command/reference/frf007.html
- 考綱 5.3：https://learningcontent.cisco.com/documents/200-301-CCNA-v1.0.pdf
- 本機驗算：type 7 `08026F6028` ↔ `CCNA`、MD5-crypt `$1$Qt5x$…` ↔ `Cisco`（`python3 -I` 與 `openssl passwd -1`）。
