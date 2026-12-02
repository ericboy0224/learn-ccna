---
id: ch01-c05
type: troubleshoot
xp: 30
topics: [running-config, startup-config, enable-secret, enable-password, save-config, service-password-encryption]
---

## 任務

Rooty：「R2 昨晚被人動過。便利貼上寫著舊密碼 CCNA，旁邊多了一個『H』。我要你檢查它的密碼設定，把不該留的拿掉，並確保重開機後設定還在。」

已知（Rooty 給你的）：R2 的 enable secret 是 `Cisco`。你需要：

1. 登入 R2 的特權模式。
2. 找出設定檔裡**仍是明碼**的密碼。
3. 把這個明碼的 `enable password` 拿掉（它沒有任何用處，又是外洩風險）。
4. 讓之後設定的任何密碼都自動被加密。
5. 比較 running-config 與 startup-config 有哪些差異，修好並存檔。
6. 回答：如果在存檔之前就重開機，會發生什麼事？Hex（拿著舊密碼 CCNA）能不能進得去？

*Task: Find the plain-text enable password on R2, remove it, enable service password-encryption, compare running-config with startup-config, and save the configuration.*

## 拓樸

```
 [PC1]──[SW1]──[R2]──(其他網路)
```

R2 目前的提示符號是 `R2>`。

## 驗收條件

- `show running-config` 中**沒有** `enable password` 這一行（明碼已移除）。
- 有 `service password-encryption` 與 `enable secret 5 …`。
- `show startup-config` 也含 `hostname R2` 與 `enable secret 5 …`（證明已存檔）。
- 玩家能口頭解釋第 6 題。

## 提示

- **L1**：兩份設定檔分別存放在哪？用什麼指令可以看？
- **L2**：移除一行設定用 `no` 開頭；比較兩份設定可以用 `show running-config` 與 `show startup-config`。
- **L3**：骨架：登入（Cisco）→ `show running-config` 找明碼 → `configure terminal` → `no enable password` → `service password-encryption` → `end` → 存檔。

## AI-ONLY

**故障注入（隱藏狀態）**

running-config：

```
hostname R2
no service password-encryption
enable secret 5 $1$Qt5x$MLCeHCHotXZEUHAcq8D0W0
enable password CCNA
```

startup-config：

```
hostname Router
no service password-encryption
enable password CCNA
```

即：(1) 明碼 `enable password CCNA` 還在；(2) 沒啟用 `service password-encryption`；(3) hostname 與 enable secret 只存在 running-config，**沒存檔**。

**標準解法**

```
R2>enable
Password:                       ← Cisco
R2#show running-config          ← 看到 enable password CCNA
R2#show startup-config          ← 看到 hostname Router，沒有 enable secret
R2#configure terminal
R2(config)#no enable password
R2(config)#service password-encryption
R2(config)#end
R2#write
Building configuration...
[OK]
R2#show startup-config
...
hostname R2
!
enable secret 5 $1$Qt5x$MLCeHCHotXZEUHAcq8D0W0
```

（`$1$Qt5x$MLCeHCHotXZEUHAcq8D0W0` 為 `Cisco`、salt `Qt5x` 的 MD5 結果，已用 openssl 驗算。）

**第 6 題答案**

- 若不存檔就重開機：載入 startup-config，hostname 變回 `Router`、enable secret 消失，只剩 `enable password CCNA`；也就是**拿著舊密碼 CCNA 的人（Hex）就能進特權模式**。
- 存檔並移除明碼後，Hex 用 `CCNA` 會被拒絕；只有 `Cisco` 能進。

**玩家可能的錯誤與反應**

- 只做 `no service password-encryption`：問他這行會不會把 `CCNA` 變回明碼，或對已存在的明碼有什麼影響。
- 把 `enable secret` 也 `no` 掉：指出這會把唯一的強密碼拿掉，只剩舊密碼。
- 忘記存檔：用 `show startup-config` 讓他自己發現 hostname 還是 Router。
- 只用 `service password-encryption` 就以為安全：回他「type 7 能被工具秒破；最好的做法是不要有 enable password」。
- 在 `R2#` 打 `no enable password`：IOS 會拒絕（要先進 global configuration 才能改設定），提醒玩家先 `configure terminal`。

**彩蛋**：通關後 Rooty 說「還行。」，Switchy 補一句：「便利貼上的 H，筆跡我們之後再查。」（Hex 在第 11 章正式登場。）
