---
id: ch01-l06
title: 跟設備說話：IOS CLI、模式與快捷鍵
days: [4]
videos: [IYbtai7Nu2g]
exam: [5.3]
xp: 10
---

## 故事鉤子

Rooty 把一台全新的 Router 放到你面前，沒有螢幕，沒有滑鼠，只有一條藍色的線。「用這條線，去跟它說話。」叮！Switchy 小聲提醒：「藍線叫 rollover，不是你剛學的 crossover，別搞混喔。」

## 比喻

叮！CLI 像進入一棟有「門禁」的大樓：

- 大廳（`>`）：誰都能進，但只能看看，什麼都不能動。
- 辦公室（`#`）：用 `enable` 刷卡進來，可以看全部、存檔、重開機。
- 機房工作區（`(config)#`）：用 `configure terminal` 進去，才可以真的改設定。

越往裡面，權限越大，所以大門和辦公室通常要上鎖（密碼，下一課教）。

> 比喻在此為止：IOS 的模式是「同一個程式裡的不同權限層級」，不是三個實體房間；而且 `enable` 不一定要密碼，沒設密碼時就直接進去（所以才要設）。

## 正式說明

**IOS 與 CLI**

- **Cisco IOS（Internetwork Operating System）**：Cisco 設備的作業系統，就像 PC 的 Windows。跟 iPhone 的 iOS 完全無關。
- **CLI（Command-Line Interface，命令列介面）**：用打字下指令設定設備。相對的有 **GUI**（圖形介面，如 Cisco ASDM），但網管大多偏好 CLI，本教材不教 GUI。

**怎麼連上第一台設備：Console port**

- 第一次設定一定要實際接到設備的 **console port**（遠端連線之後再學）。
- 交換器上有兩種 console 孔：**RJ-45** 與 **USB mini-B**。
- RJ-45 console 用 **rollover cable**（全反線）：一端 RJ-45，另一端 DB9（需要 USB 轉接頭才能接現代筆電）。
- Rollover 腳位：1↔8、2↔7、3↔6、4↔5、5↔4、6↔3、7↔2、8↔1。**它不是 Ethernet 交叉線**。
- 筆電上要用 **terminal emulator（終端機模擬軟體）**，例如 PuTTY，選 Serial 連線。

**Cisco console 預設序列參數（要背）**

| 項目 | 預設值 |
|---|---|
| Speed（baud rate） | 9600 bps |
| Data bits | 8 |
| Stop bits | 1 |
| Parity | None |
| Flow control | None |

**三種模式（本章先學這三個）**

| 模式 | 提示符號 | 進入方式 | 能做什麼 |
|---|---|---|---|
| User EXEC | `Router>` | 一連上就在這 | 非常有限，只能看少數東西 |
| Privileged EXEC | `Router#` | 在 `>` 輸入 `enable` | 看全部設定、存檔、改時間、重開機；**還不能改設定** |
| Global configuration | `Router(config)#` | 在 `#` 輸入 `configure terminal` | 真的修改設備設定 |

- 預設 hostname：Router。提示符號最前面那段就是 hostname。
- `exit` 退回上一層；在 User EXEC 再 `exit` 會登出。
- 第一次開機若問你是否進入 initial configuration dialog，先答 `no`。

**CLI 小工具**

- `?`：查看可用指令。`e?`（緊貼）列出所有 e 開頭的指令；`password ?`（有空格）列出下一個可輸入的項目。
- `<cr>`：表示指令已完整，按 Enter 就能執行。
- **Tab**：自動補完。
- **縮寫**：只要輸入的字頭在當前模式下唯一，就能執行。`en`＝`enable`、`conf t`＝`configure terminal`。
- 全大寫的參數（如 `LINE`）代表「這裡要換成你自己的值」。
- 密碼區分大小寫；輸入時**不會顯示**任何字元。

## 指令與輸出

```
Router>?
Exec commands:
  <1-99>      Session number to resume
  connect     Open a terminal connection
  disable     Turn off privileged commands
  disconnect  Disconnect an existing network connection
  enable      Turn on privileged commands
  exit        Exit from the EXEC
  ...
```

```
Router>e
% Ambiguous command:  "e"
Router>e?
enable  exit
Router>en
Router#configure terminal
Enter configuration commands, one per line.  End with CNTL/Z.
Router(config)#hostname R1
R1(config)#exit
R1#
```

```
Router>enable
Router#conf?
configure
Router#conf t
Enter configuration commands, one per line.  End with CNTL/Z.
Router(config)#
```

說明：

- `e` 同時符合 `enable` 與 `exit`，所以是 **ambiguous（模糊）**。`en` 則唯一。
- `con` 同時符合 `configure` 與 `connect`，所以至少要打到 `conf`；`terminal` 是唯一以 `t` 開頭的選項，所以 `conf t` 就夠。
- 輸入錯誤時：

```
Router#enabel
Translating "enabel"...domain server (255.255.255.255)

% Unknown command or computer name, or unable to find computer address
```
（IOS 會把打錯的字當成主機名稱去查 DNS，要等一下；可按 Ctrl+Shift+6（放開後再按 x）中斷；在 global configuration 輸入 `no ip domain-lookup` 可關閉這個行為，實驗環境很常用。）

```
Router(config)#hostname
% Incomplete command.
```

- `% Incomplete command.`：指令打到一半（還缺參數）。
- `% Invalid input detected at '^' marker.`：IOS 會在指令下方用 `^` 指出解析失敗的位置；在 global configuration 模式下輸入只有 `#` 模式才有的指令（例如 `show run`）也會得到這個錯誤，這時改用 `do show run`。
- `% Ambiguous command:`：縮寫太短，不只符合一個指令。

## 考試會怎麼考

1. **提示符號辨識**：`>`＝User EXEC、`#`＝Privileged EXEC、`(config)#`＝Global configuration。
2. **Console 線**：RJ-45 console 用 rollover cable，不是 straight-through，也不是 crossover。
3. **預設序列參數**：9600、8、1、none、none。
4. **縮寫與全名**：看到 `conf t` 要能說出 `configure terminal`。
5. **陷阱**：Privileged EXEC 能 `show` 一切，但**不能直接改設定**，要先進 global configuration。
6. **陷阱**：`?` 與前一個字之間「有沒有空格」意義不同。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| Cisco IOS | Cisco 作業系統 | The operating system used on Cisco routers and switches. |
| CLI (Command-Line Interface) | 命令列介面 | A text-based interface used to configure a device by typing commands. |
| Console port | 主控台埠 | A physical port used for local, out-of-band access to a device's CLI. |
| Rollover cable | 全反線 | A cable that connects pin 1 to 8, 2 to 7, and so on; used for the RJ-45 console port. |
| User EXEC mode | 使用者模式 | The default, limited mode; prompt ends with `>`. |
| Privileged EXEC mode | 特權模式 | Full view of the device, can save config and reload; prompt ends with `#`. |
| Global configuration mode | 全域設定模式 | The mode in which you change the device configuration; prompt shows `(config)#`. |
| Ambiguous command | 模糊指令 | An abbreviation that matches more than one command. |

## 記憶口訣

「**大於小、井字大、config 才能改**」：`>`權限小、`#` 權限大、`(config)#` 才能改設定。Console 序列：「**9600 八一無無**」（8 data、1 stop、no parity、no flow）。

## Check-in

**Q1.** The prompt reads `SW1#`. Which mode are you in, and which command do you enter next to change the configuration?
A. User EXEC; `enable`　B. Privileged EXEC; `configure terminal`　C. Global configuration; `exit`　D. Privileged EXEC; `enable`

**Q2.** Which cable connects your PC to the RJ-45 console port of a Cisco router (usually with a USB adapter)?
A. Straight-through　B. Crossover　C. Rollover　D. Coaxial

**Q3.** Which prompt shows that you are in global configuration mode?
A. `Router>`　B. `Router#`　C. `Router(config)#`　D. `Router(config-if)#`

<!-- AI-ONLY -->
**Q1** 答案：B。中文大意：提示符號是 `SW1#`，目前在哪個模式、下一步輸入什麼才能改設定？`#` 代表 Privileged EXEC，要輸入 `configure terminal`（或 `conf t`）進入 global configuration。

**Q2** 答案：C。中文大意：PC 連 Router 的 RJ-45 console 孔用哪種線？Rollover cable（RJ-45 對 DB9，另配 USB 轉接頭），不是 crossover。

**Q3** 答案：C。中文大意：哪個提示符號代表 global configuration？`Router(config)#`。`>` 是 User EXEC，`#` 是 Privileged EXEC，`(config-if)#` 是 interface configuration。
<!-- /AI-ONLY -->

## 來源

- 逐字稿 `IYbtai7Nu2g`：模式、console 預設參數、rollover 腳位、縮寫、`?` 用法。
- 外部補充（逐字稿沒有）：Cisco 官方文件說明未知指令會被當成主機名稱做 DNS 查詢，可用 `no ip domain-lookup` 關閉：https://www.cisco.com/c/en/us/support/docs/routers/10000-series-routers/46253-ipdomain-lookup.html
- CCNA 200-301 官方考綱（考綱條目編號）：https://learningcontent.cisco.com/documents/200-301-CCNA-v1.0.pdf
