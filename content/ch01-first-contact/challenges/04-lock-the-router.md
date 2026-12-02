---
id: ch01-c04
type: cli-sim
xp: 30
topics: [ios-cli, exec-modes, hostname, enable-password, enable-secret, service-password-encryption, save-config]
---

## 任務

Rooty：「機房裡有一台 Router 和一台 Switch，現在誰都能直接進特權模式改設定。把它們鎖起來，我要看 show 的輸出，不聽你口頭說明。」

你要在 **R1**（Router）與 **SW1**（Switch）上完成下列十步。AI 會扮演兩台設備；兩台都要做一次（Router 是示範，Switch 是複習）。

1. 把設備名稱改成 `R1`（Switch 改成 `SW1`）。
2. 設定明碼 enable password：`CCNA`。
3. 登出後重新進入特權模式，測試密碼；故意輸入錯誤三次，看看結果。
4. 用 show 指令看密碼在設定檔裡長什麼樣子。
5. 啟用密碼加密服務。
6. 再看一次設定檔（提示：你可能正處在 config 模式）。
7. 設定 enable secret：`Cisco`。
8. 回到 user EXEC，嘗試用 `CCNA` 與 `Cisco` 各登入一次。
9. 再看一次設定檔，指出兩種加密類型的數字。
10. 存檔，並用 show 證明 startup-config 已經有這些設定。

*Task: Configure the hostname, enable password, service password-encryption and enable secret on R1 and SW1, verify with show commands, and save the configuration.*

## 拓樸

```
 [PC1]─┐
       ├─[SW1]────[R1]
 [PC2]─┘
```

初始狀態：兩台設備都是出廠預設，hostname 分別為 `Switch` 與 `Router`，沒有任何密碼，`startup-config` 不存在。你從 console 連上去，提示符號是 `Router>`。

## 驗收條件

以下 show 輸出必須同時成立（AI 以輸出檢查，不接受口頭宣稱）：

- `show running-config` 含 `hostname R1`、`service password-encryption`、`enable secret 5 $1$…`（有數字 5）、`enable password 7 …`（有數字 7）。
- 玩家能指出：登入時要輸入 `Cisco`，輸入 `CCNA` 會失敗。
- `show startup-config` 輸出存在，且內容含上述四行（證明已存檔）。
- 玩家用 `do show running-config` 在 config 模式查看過一次。

## 提示

- **L1**：每一步先問自己「我現在的提示符號是哪一種？這個動作需要哪個模式？」
- **L2**：改名用 `hostname`；在 config 模式想看 show 輸出要在前面加 `do`；存檔有三種指令。
- **L3**：骨架：`enable` → `configure terminal` → `hostname R1` → `enable password CCNA` → `exit`… 之後 `service password-encryption`、`enable secret Cisco`；最後在特權模式用 `write` 存檔。

## AI-ONLY

**標準答案（參考 Router，Switch 同理，提示符號為 Switch→SW1）**

```
Router>enable
Router#configure terminal
Enter configuration commands, one per line.  End with CNTL/Z.
Router(config)#hostname R1
R1(config)#enable password CCNA
R1(config)#exit
R1#exit
(按 Enter)
R1>enable
Password:                  ← 輸入 CCNA（不顯示）
R1#show running-config
...
hostname R1
!
enable password CCNA
...
R1#configure terminal
R1(config)#service password-encryption
R1(config)#do show running-config
...
service password-encryption
!
hostname R1
!
enable password 7 08026F6028
...
R1(config)#enable secret Cisco
R1(config)#do show running-config
...
enable secret 5 $1$Qt5x$MLCeHCHotXZEUHAcq8D0W0
enable password 7 08026F6028
...
R1(config)#end
R1#write
Building configuration...
[OK]
R1#show startup-config
Using 541 bytes（Packet Tracer 格式）
!
version 15.1
...
hostname R1
!
enable secret 5 $1$Qt5x$MLCeHCHotXZEUHAcq8D0W0
enable password 7 08026F6028
...
```

說明：`CCNA` 的 type 7（`08026F6028`）與 `Cisco` 的 MD5（salt `Qt5x`）皆以腳本／openssl 驗算過；真實 IOS 的 type 7 salt 可能不同，只要開頭是 `7` 與 `5` 即可接受。

**三次輸入錯誤（步驟 3）**

```
R1>enable
Password: 
Password: 
Password: 
% Bad secrets
R1>
```

**步驟 8 的結果**：輸入 `CCNA` 會被拒絕（`Password:` 再次出現），輸入 `Cisco` 成功。

**故障注入／常見錯誤與對應輸出**

- 在 `Router#` 直接打 `hostname R1`：這不是 Privileged EXEC 的指令，IOS 會回錯誤（不要自己編造 caret 位置，回報「指令在這個模式無效」即可），提醒玩家先 `configure terminal`。
- 在 config 模式打 `show running-config`：IOS 回 `% Invalid input detected at '^' marker.`（提示玩家 `do` 的用法）
- `enable password`（沒給密碼）：`% Incomplete command.`
- 在 `R1>` 打 `configure terminal`：IOS 會拒絕（User EXEC 沒有此指令），提醒要先 `enable`。
- 玩家沒存檔就說完成：`show startup-config` 輸出 `startup-config is not present`；扣回「沒有存檔」。
- 玩家問「secret 設了為什麼 password 還在？」答：兩者並存時 secret 生效，password 被忽略。

**驗收與加分**：玩家要說出「type 7 弱、type 5 較強」「`service password-encryption` 不影響 enable secret」。
