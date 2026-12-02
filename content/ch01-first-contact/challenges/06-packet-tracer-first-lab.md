---
id: ch01-c06
type: pt-lab
xp: 40
topics: [cables, console, ios-cli, hostname, enable-secret, service-password-encryption, save-config]
---

## 目標

Rooty：「紙上談兵夠了。今天機房來了新設備，你自己在 Packet Tracer 把它們接起來、鎖起來，再把輸出貼給我看。」

English task: *Build a small LAN in Packet Tracer with the correct cables, connect to the consoles, and secure the switch and the router with a hostname, an enable secret, password encryption, and a saved configuration.*

## 拓樸

```
 [PC1]──Fa0────────Fa0/1──┐
                          ├─[SW1]──Gi0/1────────Gi0/0──[R1]
 [PC2]──Fa0────────Fa0/2──┘                              │
   └───────── Console cable (rollover) ──────────── Console

 [PC1]──RS 232 ── Console cable ── Console──[SW1]
```

（PC1 同時有網路線與 console 線連到 SW1；PC2 有網路線連 SW1，並用 console 線連 R1。以下表為準。）

| 設備 | Packet Tracer 型號 | 連到 | 線材 |
|---|---|---|---|
| PC1 | PC | SW1 `FastEthernet0/1`（PC1 的 `FastEthernet0`） | Copper Straight-Through |
| PC2 | PC | SW1 `FastEthernet0/2`（PC2 的 `FastEthernet0`） | Copper Straight-Through |
| SW1 | 2960 Switch | R1 `GigabitEthernet0/0`（SW1 側用 `GigabitEthernet0/1`） | Copper Straight-Through |
| PC1 | PC | SW1 `Console` | Console（rollover，PC 側接 `RS 232`） |
| PC2 | PC | R1 `Console` | Console（rollover，PC 側接 `RS 232`） |
| R1 | 2911 Router | — | — |

本實驗不設定 IP address（下一章才教），所以不需要 IP 規劃表，也不用 ping。

## 步驟

1. **擺設備與接線**：照上表放好 4 台設備並接線。想一想：每條網路線為什麼選這種線？（提示：兩端是「不同類」的設備嗎？）
   驗證：等約 30 秒，PC1、PC2 到 SW1 的兩條線兩端都應是綠色三角形；SW1 到 R1 的那條，**Router 端會是紅色（down）**，這是預期的，因為 Router 介面預設是 shutdown，下一章才會處理。
2. **連進 SW1**：點 PC1 → Desktop → Terminal，用預設參數連線。
   驗證：看到 `Switch>` 提示符號。
3. **鎖 SW1**：進入 Privileged EXEC 與 global configuration，完成：hostname 改為 `SW1`、關閉 DNS 查詢（避免打錯指令時卡住）、設定 enable secret `Cisco`、啟用 `service password-encryption`、存檔。目標只說明到這裡，指令自己想。
   驗證：`show running-config`。
4. **連進 R1**：點 PC2 → Desktop → Terminal，連線，以同樣做法鎖 R1（hostname `R1`，enable secret `Cisco`，同樣的 DNS 與加密設定，存檔）。
   驗證：`show running-config`。
5. **確認存檔真的生效**：在 SW1 上，分別看 NVRAM 內的設定，並說明為什麼這比只看 running-config 更可靠。
   驗證：`show startup-config`。
6. **考驗**：登出到 User EXEC，再執行 `enable`。故意輸入錯誤密碼，再輸入正確密碼。

## 驗收條件

把下列輸出（用文字貼上，不要截圖描述）貼回對話：

1. `SW1# show running-config`：必須出現
   - `hostname SW1`
   - `service password-encryption`
   - `enable secret 5 $1$...`（type 5，不是明碼）
   - `no ip domain-lookup`
2. `SW1# show startup-config`：同樣必須出現 `hostname SW1` 與 `enable secret 5`（證明已存檔）。
3. `R1# show running-config`：`hostname R1`、`enable secret 5`、`service password-encryption`、`no ip domain-lookup`。
4. 步驟 1 的結果：用文字說出每條線用的線材類型，以及 SW1—R1 那條為什麼 Router 端是紅色。

English check: *The running-config must show type 5 for the enable secret, and the startup-config must contain the hostname you configured.*

## 提示

- **L1**：兩端是不同類的設備（終端或 Router ↔ Switch）時，需要 Copper Straight-Through；Console 是另一種專用線。不知道指令時，用 `?` 問 IOS。
- **L2**：順序是 `enable` → `configure terminal` → 設定 → `end` → 存檔。三個密碼相關的目標分別是 hostname、secret、encryption service；DNS 那條指令以 `no ip` 開頭。
- **L3**：存檔用 `write`、`write memory` 或 `copy running-config startup-config` 任一個。如果 `show running-config` 在 `(config)#` 底下報錯，想想 `do` 或先 `end`。

## AI-ONLY

**參考設定（SW1；R1 同理，hostname 換成 R1）**

```
Switch>enable
Switch#configure terminal
Switch(config)#hostname SW1
SW1(config)#no ip domain-lookup
SW1(config)#enable secret Cisco
SW1(config)#service password-encryption
SW1(config)#end
SW1#write
Building configuration...
[OK]
```

**預期輸出重點**

`show running-config`（節錄；Packet Tracer 實際行數與 hash 會不同，type 5 的 salt 與雜湊值每次都可能不一樣，只要開頭是 `enable secret 5 $1$` 即可接受）：

```
service password-encryption
!
hostname SW1
!
enable secret 5 $1$mERr$....
!
no ip domain-lookup
```

`show startup-config`：Packet Tracer 會顯示 `Using xxx bytes`（真實 IOS 是 `Using X out of Y bytes`），內容含 `hostname SW1` 與 `enable secret 5`。

**預期線材**

- PC—Switch：Copper Straight-Through（PC 與 Switch 是不同類，PC 在 pin 1、2 傳送，Switch 在 pin 1、2 接收）。
- Switch—Router：Copper Straight-Through（Router 與 Switch 同樣不同類）。
- Console：Console cable（rollover）。

**Router 端紅色**：Router 的 GigabitEthernet0/0 預設為 administratively down，沒有 `no shutdown` 所以不會 up。這是預期行為，不是接錯線。

**常見錯誤與診斷方向**

| 現象 | 原因／反應 |
|---|---|
| PC—SW1 連線一直是紅色 | 線材選錯（例如接到 Console 線）或接錯孔：叫玩家檢查線的種類與兩端介面，不直接說答案 |
| 貼回的 running-config 有 `enable password`，沒有 `enable secret` | 用成了 `enable password`；提醒題目要的是 secret（type 5） |
| `enable secret 5` 出現，但 `service password-encryption` 缺漏 | 漏了加密服務；要求看輸出中的 `service password-encryption` 行 |
| `show startup-config` 顯示 `startup-config is not present` | 沒存檔；問玩家「running 與 startup 的差別在哪？」 |
| 在 `Switch(config)#` 下輸入 `show running-config` 得到 `% Invalid input detected at '^' marker.` | `show` 要在 Privileged EXEC，或用 `do show running-config` |
| 打錯指令後終端機卡住 | 被當成主機名稱做 DNS 查詢；等逾時，或 Ctrl+Shift+6 再按 x；之後用 `no ip domain-lookup` 避免 |
| 玩家說「重開模擬器後設定消失」 | 沒用 `write` 存到 startup-config（或沒存 .pkt 專案檔）；提醒兩者是不同的存檔 |

**評分**：四項驗收全過給 40 XP；缺 1 項扣 10 XP 並指出缺哪個輸出；玩家沒有 Packet Tracer 時改用 cli-sim，XP 減半。

## 來源

- 逐字稿 `K6Qt23sY68Y`、`SDocmq1c05s`、`IYbtai7Nu2g`：連線、console、設定與存檔。
- Packet Tracer 中 Router 介面預設 shutdown：同為 IOS 行為，見 Cisco `no shutdown` 指令參考 https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/interface/command/ir-cr-book/ir-s1.html（以官方文件為準）。
