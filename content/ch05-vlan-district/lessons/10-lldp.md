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

CDP 是**只在 Cisco 公司內部通用的內部通訊軟體**；LLDP 則是**通用的名片格式**（IEEE 802.1AB 標準）。不同公司的設備要交換名片，就要用後者。

（比喻在此為止：兩者都只對「直接相連」的鄰居說話，而且都不轉發；LLDP 並不是「全世界所有設備都一定支援」，只是它是公開標準，多家廠商都有實作。）

## 正式說明

- **LLDP（Link Layer Discovery Protocol，鏈路層探索協定）**：業界標準 **IEEE 802.1AB**，多廠牌可用。
- 一樣是 Layer 2 協定、**不轉發**、只認識直接相連鄰居。目的 MAC：**`0180.C200.000E`**，EtherType **0x88CC**（來自 Wireshark wiki 等二手來源，IEEE 802.1AB 原文未能直接取得，以官方文件為準）。
- LLDP 訊息由一串 **TLV（Type-Length-Value，類型-長度-值）** 組成。必要的有 Chassis ID、Port ID、TTL；常見的選用 TLV 有 Port Description、System Name、System Description、System Capabilities、Management Address。
- 在 Cisco IOS 設備上**預設為關閉**，要用 `lldp run` 開啟。可以和 CDP **同時運作**。
- 預設計時器：**每 30 秒**送一次、**hold time 120 秒**、**reinit（重新初始化延遲）2 秒**（介面啟用 LLDP 後延遲 2 秒才開始，避免介面反覆開關時亂送）。（reinit 預設 2 秒已在 Cisco 文件查到；30／120 為 Cisco IOS 常見預設，但此次未能在官方頁面直接逐字確認，以官方文件為準。）

### 與 CDP 對照

| | CDP | LLDP |
|---|---|---|
| 標準 | Cisco 私有 | IEEE 802.1AB 業界標準 |
| 預設狀態（Cisco IOS 設備） | **開啟** | **關閉** |
| 目的 MAC | `0100.0CCC.CCCC` | `0180.C200.000E` |
| 送訊息間隔 | **60 秒** | **30 秒** |
| Hold time | **180 秒** | **120 秒** |
| 全域開關 | `cdp run` | `lldp run` |
| 介面設定 | `cdp enable`（收+送一起） | `lldp transmit` 與 `lldp receive`（分開） |
| 查看鄰居 | `show cdp neighbors` | `show lldp neighbors` |
| 能顯示 VTP 資訊 | 可以 | **不行**（標準 TLV 沒有 VTP） |
| 設備類型代碼 | R、S、… | R、**B（Bridge = 交換器）**… |

### LLDP 設定指令

```
Router(config)# lldp run                  ! 全域啟用
Router(config)# lldp timer 15             ! 送訊息間隔（預設 30）
Router(config)# lldp holdtime 60          ! hold time（預設 120）
Router(config)# lldp reinit 2             ! 重新初始化延遲（預設 2）
Router(config)# interface gigabitEthernet 0/0
Router(config-if)# no lldp transmit       ! 這個介面不送
Router(config-if)# no lldp receive        ! 這個介面不收
Router(config-if)# lldp transmit          ! 再把送打開
Router(config-if)# lldp receive           ! 再把收打開
```

- Cisco 文件說明：全域 `lldp run` 之後，**所有支援的介面預設同時收與送**；`lldp transmit`／`lldp receive` 是用來**分別**開關單一介面的方向（用 `no` 關掉）。
- **與影片的差異：** 影片 Lab 示範「`lldp run` 後，各介面還要手動下 `lldp transmit` 與 `lldp receive`」，並說這是考試標準答案。依 Cisco 文件，這兩條在預設已啟用的介面上是多餘的，但下了也不會錯；實際行為依平台與 IOS 版本而異。**做法：** 啟用後一律用 `show lldp interface` 確認 Tx／Rx 是否 enabled，若是 disabled 再補指令。考試若問「介面層級要分別啟用 LLDP 的送與收」，記得指令是 `lldp transmit` 與 `lldp receive`，兩者是**分開的**。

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
SW1                 Gi0/0          120        B               Gi0/1
R2                  Gi0/1          120        R               Gi0/0

Total entries displayed: 2
```

注意：`show lldp neighbors` 的 Hold-time 欄是鄰居通告的 hold time（通常等於其設定值，如 120）；剩餘倒數時間要看 `detail` 的 `Time remaining`。純 Layer 2 交換器的代碼是 **B（Bridge）**，不是 S；有開 `ip routing` 的多層交換器會是 `B,R`。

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
System Capabilities: B
Enabled Capabilities: B
Management Addresses:
    IP: 10.0.0.1
...
Total entries displayed: 1
```

- `System Capabilities`：設備**具備的**能力；`Enabled Capabilities`：目前**啟用的**能力（例如多層交換器沒開 `ip routing` 時，Enabled 不含 R）。
- `Chassis id` 通常是 MAC 位址。
- 只看單一鄰居：`show lldp entry SW1`。
- `show lldp interface` 看每個介面的 Tx／Rx：

```
R1# show lldp interface gigabitEthernet 0/0
GigabitEthernet0/0:
    Tx: enabled
    Rx: enabled
    Tx state: IDLE
    Rx state: WAIT FOR FRAME
```

`show lldp traffic` 看收發統計。

> **Packet Tracer 備註：** Cisco Networking Academy 的 Packet Tracer 教材（含 CDP／LLDP／NTP 的實驗）有使用 LLDP，7.2 時代的說明指出 LLDP 支援全域與介面的 transmit／receive 開關。`show lldp neighbors` 輸出與真機的欄位排版可能不同，請在你的版本實測。

### Day 36 Lab：從 CDP 換成 LLDP

```
R3(config)# no cdp run
R3(config)# lldp run
R3(config)# interface range gigabitEthernet 0/0 - 2
R3(config-if-range)# lldp transmit
R3(config-if-range)# lldp receive
```

接 PC 的埠不需要對外發訊息，用 `no lldp transmit` 與 `no lldp receive` 關掉。

## 考試會怎麼考

1. **預設值對照**：CDP 60/180（預設開）；LLDP 30/120（預設關）。
2. **陷阱**：LLDP 的介面指令分成 `lldp transmit` 與 `lldp receive`；CDP 一個 `cdp enable` 就收送一起。
3. **陷阱**：LLDP 的 capability 代碼：交換器是 **B（Bridge）**，不是 S；多層交換器 `System Capabilities` 可顯示 `B,R`。
4. **陷阱**：LLDP **看不到** VTP 資訊（CDP 才行）；兩者都能學到 hostname、介面、平台／系統描述。
5. 多廠牌網路 → 用 LLDP；全 Cisco → CDP 也可以。兩者可同時跑。
6. 兩者都是 Layer 2、只認識直接鄰居、訊息不轉發。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| LLDP (Link Layer Discovery Protocol) | 鏈路層探索協定 | An IEEE 802.1AB vendor-neutral Layer 2 discovery protocol. |
| `lldp transmit` / `lldp receive` | 介面送出／接收 LLDP | Enables sending / receiving LLDP frames on an interface. |
| TLV (Type-Length-Value) | 類型-長度-值 | The data format used to carry each piece of information in an LLDP frame. |
| reinitialization delay | 重新初始化延遲 | The delay (default 2 seconds) before LLDP initializes on an interface after being enabled. |
| System Capabilities / Enabled Capabilities | 系統能力／已啟用能力 | The functions a neighbor supports versus the functions currently enabled. |
| Chassis ID | 機箱 ID | An identifier of the neighbor device, usually its MAC address. |
| multivendor network | 多廠牌網路 | A network that uses devices from different vendors, where LLDP is used because it is a standard. |

## 記憶口訣

**「CDP 六十一八零，LLDP 三十一二零；LLDP 分開收發，Bridge 就是交換器。」**

## Check-in

**Q1.** Which command globally enables LLDP on a Cisco IOS router?
A. `cdp run`　B. `lldp run`　C. `lldp enable`　D. `lldp transmit`

**Q2.** In `show lldp neighbors`, a neighbor shows `B` in the Capability column. What type of device is it?
A. Bridge (switch)　B. Router　C. Telephone　D. WLAN access point

**Q3.** Which two statements about LLDP are true? (Choose two.)
A. It is Cisco proprietary.　B. It sends advertisements every 30 seconds by default.　C. Transmit and receive are controlled by separate interface commands.　D. It can display the VTP domain of a neighbor.

<!-- AI-ONLY -->
**Q1 答案：B。** `lldp run` 是全域啟用；A 是 CDP；C 不存在；D 是介面指令。
中文大意：哪個指令在路由器上全域啟用 LLDP？

**Q2 答案：A。** `B` = Bridge，交換器；`R` 才是 Router，T 是 Telephone，W 是 WLAN AP。
中文大意：Capability 欄顯示 B，是哪種設備？

**Q3 答案：B、C。** A 錯（IEEE 802.1AB）；D 錯（VTP 資訊只有 CDP 有）。
中文大意：關於 LLDP，哪兩項正確？
答錯補救：做對照表，讓玩家自己填 CDP/LLDP 的數值。
<!-- /AI-ONLY -->

## 來源

- Cisco IOS：Multivendor Network Configuration（LLDP，`lldp run`、`lldp transmit/receive`、預設各介面收送、capability code 範例）— https://cisco.com/en/US/docs/ios-xml/ios/cether/configuration/xe-3s/ce-lldp-multivend.html ；https://www.cisco.com/en/US/docs/ios/cether/configuration/guide/ce_lldp-med.html （經 WebSearch 摘要取得，頁面本身無法直接開啟）
- `lldp reinit` 預設 2 秒（IOS XR 文件）— https://manualshive.com/en/manual/cisco/asr-9000-series/64844?page=112
- LLDP 目的 MAC `01:80:C2:00:00:0E`、EtherType 0x88CC、TLV 結構：https://wiki.wireshark.org/LinkLayerDiscoveryProtocol ；IEEE 802.1AB（標準原文未能直接取得）
- Packet Tracer 的 LLDP 使用：Cisco Networking Academy「10.8.1 Packet Tracer – Configure CDP, LLDP, and NTP」教材 — https://itexamanswers.net/10-8-1-packet-tracer-configure-cdp-lldp-and-ntp-answers.html
- 考綱 2.3：https://learningcontent.cisco.com/documents/200-301-CCNA-v1.0.pdf
- 未能逐字驗證：IOS 上 `lldp timer` 預設 30、`lldp holdtime` 預設 120（僅在二手來源看到合理推算：30 秒 × 4 = 120）、`show lldp neighbors` 的 Hold-time 欄是否倒數。已刪除「Cisco、Juniper、Palo Alto、Fortinet 皆支援」的廠牌清單。
