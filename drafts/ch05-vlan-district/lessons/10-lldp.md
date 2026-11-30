---
id: ch05-l10
title: LLDP：不分廠牌的鄰居探索協定，與 CDP 的差異
days: [36]
videos: [_hnMZBzXRRk, 4s8qqL7R9W8]
exam: [2.3]
xp: 10
---

## 故事鉤子

住宅區新增了一批非 Cisco 的設備，你的 CDP 小本子一片空白。Rooty 說：「CDP 是 Cisco 的方言，外國人聽不懂。」叮！Switchy 舉起一本小冊子：「這是**世界語**——LLDP。」

## 比喻

CDP 是**只在 Cisco 公司內部通用的內部通訊軟體**；LLDP 則是**全世界都會用的通用名片格式**（IEEE 802.1AB）。不同公司的人要交換名片，就必須用後者。

## 正式說明

- **LLDP（Link Layer Discovery Protocol，鏈路層探索協定）**：業界標準 **IEEE 802.1AB**，多廠牌通用（Cisco、Juniper、Palo Alto、Fortinet…）。
- 一樣是 Layer 2 協定、**不轉發**、只認識直接相連鄰居。
- 目的 MAC：**`0180.C200.000E`**。
- Cisco 設備上**通常預設關閉**，要手動開。可以和 CDP **同時運作**。
- 預設計時器：**每 30 秒**送一次、**hold time 120 秒**、**reinit（重新初始化延遲）2 秒**（啟用 LLDP 後延遲 2 秒才開始送，避免介面反覆開關時亂送；考試不太考）。

### 與 CDP 對照

| | CDP | LLDP |
|---|---|---|
| 標準 | Cisco 私有 | IEEE 802.1AB 業界標準 |
| 預設狀態（Cisco 設備） | **開啟** | 通常**關閉** |
| 目的 MAC | `0100.0CCC.CCCC` | `0180.C200.000E` |
| 送訊息間隔 | **60 秒** | **30 秒** |
| Hold time | **180 秒** | **120 秒** |
| 全域開關 | `cdp run` | `lldp run` |
| 介面設定 | `cdp enable`（收+送一起） | `lldp transmit` 與 `lldp receive`（分開） |
| 查看鄰居 | `show cdp neighbors` | `show lldp neighbors` |
| 能顯示 VTP 資訊 | 可以 | **不行** |
| 設備類型代碼 | R、S、… | R、**B（Bridge = 交換器）**… |

### LLDP 設定指令

```
Router(config)# lldp run                  ! 全域啟用
Router(config)# interface gigabitEthernet 0/0
Router(config-if)# lldp transmit          ! 開始送 LLDP
Router(config-if)# lldp receive           ! 開始收 LLDP
Router(config)# lldp timer 15             ! 送訊息間隔（預設 30）
Router(config)# lldp holdtime 60          ! hold time（預設 120）
Router(config)# lldp reinit 2             ! 重新初始化延遲（預設 2）
```

> 影片 Lab 的補充：在**某些設備／IOS 版本**上，只要 `lldp run` 就會連帶開啟各介面的 transmit/receive；但**考試標準答案**仍然是「全域 `lldp run` + 各介面分別設 `lldp transmit` 與 `lldp receive`」。若 `show lldp interface` 顯示 Tx 或 Rx disabled，就要手動補上。

## 指令與輸出

```
R1# show lldp
Global LLDP Information:
        Status: ACTIVE
        LLDP advertisements are sent every 30 seconds
        LLDP hold time advertised is 120 seconds
        LLDP interface reinitialisation delay is 2 seconds
```

```
R1# show lldp neighbors
Capability codes:
    (R) Router, (B) Bridge, (T) Telephone, (C) DOCSIS Cable Device
    (W) WLAN Access Point, (P) Repeater, (S) Station, (O) Other

Device ID           Local Intf     Hold-time  Capability      Port ID
SW1                 Gi0/0          120        B,R             Gi0/1
R2                  Gi0/1          120        R               Gi0/0

Total entries displayed: 2
```

注意：LLDP 的 Hold-time 欄顯示的是**設定值 120**，不會像 CDP 那樣倒數；要看倒數得用 `detail`。交換器的代碼是 **B（Bridge）**，不是 S。

```
R1# show lldp neighbors detail
------------------------------------------------
Chassis id: 0cb2.7a00.0001
Port id: Gi0/1
Port Description: GigabitEthernet0/1
System Name: SW1

System Description:
Cisco IOS Software, ...(略)

Time remaining: 97 seconds
System Capabilities: B,R
Enabled Capabilities: B,R
Management Addresses:
    IP: 10.0.0.1
...
Total entries displayed: 1
```

- `System Capabilities`：設備**有的**能力；`Enabled Capabilities`：目前**啟用的**能力（例如多層交換器沒開 `ip routing`，Enabled 就沒有 R）。
- `Chassis id` 是 MAC 位址。
- 只看單一鄰居：`show lldp entry SW1`。
- `show lldp interface` 看每個介面是否 Tx/Rx 啟用：

```
R1# show lldp interface gigabitEthernet 0/0
GigabitEthernet0/0:
    Tx: enabled
    Rx: enabled
    Tx state: IDLE
    Rx state: WAIT FOR FRAME
```

`show lldp traffic` 看收發統計。

### Day 36 Lab：從 CDP 換成 LLDP

```
R3(config)# no cdp run
R3(config)# lldp run
R3(config)# interface range gigabitEthernet 0/0 - 2
R3(config-if-range)# lldp transmit
R3(config-if-range)# lldp receive
```

只在連到其他網路設備的埠啟用，接 PC 的埠不要開。

## 考試會怎麼考

1. **預設值對照**：CDP 60/180（預設開）；LLDP 30/120（預設關）。
2. **陷阱**：LLDP 介面層級要分別設 `lldp transmit` 與 `lldp receive`；CDP 一個 `cdp enable` 搞定。
3. **陷阱**：LLDP 的 capability 代碼：交換器是 **B（bridge）**，不是 S；多層交換器 `System Capabilities` 顯示 `B,R`。
4. **陷阱**：LLDP **看不到** VTP 資訊（CDP 才行）；兩者都能學到 OS 版本、hostname、介面。
5. 多廠牌網路 → 用 LLDP；全 Cisco → CDP 也可以。兩者可同時跑。
6. 兩者都是 Layer 2、只認識直接鄰居、訊息不轉發、不使用 IP。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| LLDP (Link Layer Discovery Protocol) | 鏈路層探索協定 | An IEEE 802.1AB vendor-neutral Layer 2 discovery protocol. |
| `lldp transmit` / `lldp receive` | 介面送出／接收 LLDP | Enables sending / receiving LLDP frames on an interface. |
| reinitialization delay | 重新初始化延遲 | The delay (default 2 seconds) before LLDP initializes after being enabled. |
| System Capabilities / Enabled Capabilities | 系統能力／已啟用能力 | The functions a neighbor supports versus the functions currently enabled. |
| Chassis ID | 機箱 ID | An identifier of the neighbor, usually its MAC address. |
| multivendor network | 多廠牌網路 | A network that uses devices from different vendors, where LLDP is required. |

## 記憶口訣

**「CDP 六十一八零，LLDP 三十一二零；LLDP 分開收發，Bridge 就是交換器。」**

## Check-in

**Q1.** 要在路由器上完整啟用 LLDP（標準做法），至少要下哪三種設定？

**Q2.** `show lldp neighbors` 的 Capability 欄看到 `B,R`，代表什麼類型的設備？

**Q3.（選兩個）** 下列哪兩項描述 LLDP 正確？
A. Cisco 私有　B. 預設每 30 秒送一次　C. 介面層級要分別設 transmit 與 receive　D. 能顯示 VTP domain 資訊

<!-- AI-ONLY -->
**Q1 答案**：全域 `lldp run`；介面 `lldp transmit`；介面 `lldp receive`。
**Q2 答案**：多層（Layer 3）交換器：B 代表 Bridge（交換器），R 代表 Router。
**Q3 答案**：B、C。A 錯（IEEE 標準）；D 錯（VTP 資訊只有 CDP 有）。
答錯補救：做對照表，讓玩家自己填 CDP/LLDP 的數值。
<!-- /AI-ONLY -->
