---
id: ch05-l09
title: CDP：向隔壁鄰居自我介紹的 Cisco 協定
days: [36]
videos: [_hnMZBzXRRk, 4s8qqL7R9W8]
exam: [2.3]
xp: 10
---

## 故事鉤子

住宅區的機房一片混亂：沒有網路圖，線纜糾纏成毛線球。Rooty 丟給你一個隨身碟：「圖早就不見了。你有辦法在**不拆線**的情況下，知道每條線的另一端是誰嗎？」叮！Switchy 吹了聲口哨：「每台 Cisco 設備天生都會對隔壁鄰居喊話：『我是 SW1，型號 XXX，我在你的 Gi0/1 另一頭！』只要聽就好。」

## 比喻

CDP 像**公寓走廊的「敲門自我介紹」**：每隔一陣子，每戶人家就對**隔壁門**喊一次「我是 R1，路由器，住在這個插座。」隔壁聽完把名片記在小本子（鄰居表，neighbor table）就結束，**不會**轉告別人。所以你只會認識**直接相連**的鄰居，不會認識「鄰居的鄰居」。

（比喻在此為止：真實的 CDP 訊息是送到特定的多播 MAC 位址，交換器收到後不轉發，而且鄰居表裡的資料會在 hold time 到期後消失，不像名片會永遠留著。）

## 正式說明

- **第二層探索協定（Layer 2 discovery protocol）**：與直接相連的鄰居交換資訊（hostname、裝置類型、介面、IP、軟體版本等）。它在 Layer 2 運作（frame 裡沒有 IP packet），但內容可**帶著 Layer 3 資訊**（例如 IP 位址）。
- **CDP（Cisco Discovery Protocol）**：**Cisco 私有**，在 Cisco IOS 路由器與交換器上**預設啟用**（全域與每個介面都預設開）。
- 目的 MAC：**`0100.0CCC.CCCC`**（多播；此位址來自 Wireshark 等二手來源，Cisco 官方文件未直接查到，以官方文件為準）。收到的設備**不轉發**，所以只有**直接相連的設備**能成為 CDP 鄰居。
- 預設計時器：**每 60 秒**送一次；**hold time = 180 秒**（180 秒沒收到就把鄰居從表中移除）。（兩個預設值見 Cisco `show cdp` 範例輸出與 `cdp timer` 指令說明；`cdp timer` 範圍 5–254 秒。）
- 預設用 **CDP version 2**。v2 能偵測 native VLAN 不一致與 duplex 不一致並記 log（見後）。
- 安全：CDP 會洩漏設備資訊（型號、IOS 版本、IP），所以對外或接終端的介面常會關閉。

### 常用 show 指令

| 指令 | 看什麼 |
|---|---|
| `show cdp` | 全域：計時器（60/180）與版本 |
| `show cdp traffic` | 收發的 CDP 封包數量 |
| `show cdp interface` | 各介面是否啟用 CDP、計時器 |
| `show cdp neighbors` | 鄰居表（摘要） |
| `show cdp neighbors detail` | 鄰居詳情：**IP 位址**、**軟體版本**、VTP domain、native VLAN、duplex |
| `show cdp entry <name>` | 只看某一個鄰居的 detail |

### `show cdp neighbors` 欄位

- **Device ID**：鄰居的 hostname
- **Local Intrfce**：**本機**的介面（我這邊哪個埠）
- **Holdtme**：剩餘保存時間，從 180 往下倒數，收到新訊息就重置
- **Capability**：R = Router、S = Switch、I = IGMP、B = Source Route Bridge、H = Host、P = Phone 等（考試重點是 R 與 S）。
- **Platform**：鄰居型號（欄位寬度有限，長型號會被截斷，例如 `WS-C2960-`）
- **Port ID**：**鄰居**的介面（對方那邊哪個埠）

**重點**：Local Intrfce = 我這邊；Port ID = 對方那邊。一定要分清楚。

## 指令與輸出

```
R1# show cdp
Global CDP information:
        Sending CDP packets every 60 seconds
        Sending a holdtime value of 180 seconds
        Sending CDPv2 advertisements is  enabled
```

```
R1# show cdp neighbors
Capability Codes: R - Router, T - Trans Bridge, B - Source Route Bridge
                  S - Switch, H - Host, I - IGMP, r - Repeater, P - Phone,
                  D - Remote, C - CVTA, M - Two-port Mac Relay

Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
SW1              Gig 0/0           156              S I   WS-C2960- Gig 0/1
R2               Gig 0/1           150            R B S I CISCO2911/K Gig 0/0
```

讀法：R1 的 **Gi0/0** 接 SW1 的 **Gi0/1**；R1 的 **Gi0/1** 接 R2 的 **Gi0/0**。（欄位對齊與 Platform 截斷方式依 IOS 版本略有不同，此為示意。）

```
R1# show cdp neighbors detail
-------------------------
Device ID: SW1
Entry address(es):
Platform: cisco WS-C2960-24TT-L,  Capabilities: Switch IGMP
Interface: GigabitEthernet0/0,  Port ID (outgoing port): GigabitEthernet0/1
Holdtime : 143 sec

Version :
Cisco IOS Software, C2960 Software (C2960-LANBASEK9-M), Version 15.0(2)SE4 ...(略)

advertisement version: 2
VTP Management Domain: 'CCNA'
Native VLAN: 1
Duplex: full
Management address(es):

-------------------------
Device ID: R2
Entry address(es):
  IP address: 10.0.2.2
Platform: Cisco CISCO2911/K9,  Capabilities: Router Source-Route-Bridge Switch IGMP
Interface: GigabitEthernet0/1,  Port ID (outgoing port): GigabitEthernet0/0
Holdtime : 138 sec
...
```

純 Layer 2 的交換器若沒設管理 IP，`Entry address(es)` 是空的；路由器 R2 就看得到 `10.0.2.2`。

```
R1# show cdp interface gigabitEthernet 0/0
GigabitEthernet0/0 is up, line protocol is up
  Encapsulation ARPA
  Sending CDP packets every 60 seconds
  Holdtime is 180 seconds

R1# show cdp traffic
CDP counters :
        Total packets output: 105, Input: 112
        Hdr syntax: 0, Chksum error: 0, Encaps failed: 0
        No memory: 0, Invalid packet: 0,
        CDP version 1 advertisements output: 0, Input: 0
        CDP version 2 advertisements output: 105, Input: 112
```

`Encapsulation ARPA` 是 Ethernet II 的封裝類型，不用深究。CDP 被關掉時，`show cdp` 會得到 `% CDP is not enabled`。

### 設定指令

```
R1(config)# no cdp run                ! 全域關閉 CDP（預設 cdp run 開啟）
R1(config)# cdp run
R1(config)# cdp timer 30              ! 改送訊息間隔（預設 60 秒）
R1(config)# cdp holdtime 120          ! 改 hold time（預設 180 秒）
R1(config)# no cdp advertise-v2       ! 退回 CDPv1（幾乎用不到）
R1(config)# interface gigabitEthernet 0/2
R1(config-if)# no cdp enable          ! 只在這個介面關閉（例如接 PC 的埠）
```

> **Packet Tracer 備註：** 影片 Lab 指出 Packet Tracer 不支援 `cdp timer`、`cdp holdtime` 這類計時器指令；我們未能在官方文件確認，請在你的版本實測。考試仍要記得預設值。

### 用 CDP 畫網路圖（Day 36 Lab 的玩法）

1. 在每台設備 `show cdp neighbors` → 取得「我的哪個埠接到誰的哪個埠」。
2. 接 PC 的埠 PC 不會講 CDP，改用 `show interfaces status`（找 connected 的埠）或 `show mac address-table`。
3. 要 IP 就用 `show cdp entry R3`。
4. 接終端設備的介面用 `no cdp enable` 關掉，減少資訊外洩。

### CDP 順便幫你抓設定錯誤（v2）

（以下 log 訊息的確切措辭以官方文件與實機為準；`DUPLEX_MISMATCH` 的格式尚未能查證。）

```
%CDP-4-NATIVE_VLAN_MISMATCH: Native VLAN mismatch discovered on GigabitEthernet0/1 (1), with SW2 GigabitEthernet0/1 (99).
%CDP-4-DUPLEX_MISMATCH: duplex mismatch discovered on GigabitEthernet0/0 (not half duplex), with R2 GigabitEthernet0/1 (half duplex).
```

`show cdp neighbors detail` 也能看到對方的 native VLAN 與 duplex，所以 native VLAN 不一致時這是第一個該查的地方。（native VLAN 與 duplex 的完整概念見 lesson 03／後續章節；這裡只要知道 CDP 能幫你抓到不一致。）

## 考試會怎麼考

1. **陷阱**：`show cdp neighbors` **不會**顯示 IP 位址與軟體版本；要用 `show cdp neighbors detail`（或 `show cdp entry`）。
2. **陷阱**：Local Intrfce 是**本機**介面，Port ID 是**鄰居**介面。
3. 預設值：**60 秒、hold time 180 秒、CDP 預設啟用（全域 + 每個介面）、版本 2**。
4. `no cdp run`（全域關）與 `no cdp enable`（介面關）的差別。
5. 只有**直接相連**的鄰居；CDP 訊息不轉發；可帶 L3 資訊但不使用 IP 傳送。
6. CDP 可顯示 VTP domain、native VLAN、duplex（LLDP 沒有 VTP 資訊）。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| Layer 2 discovery protocol | 第二層探索協定 | A protocol that shares device information with directly connected neighbors at Layer 2. |
| CDP (Cisco Discovery Protocol) | Cisco 探索協定 | A Cisco-proprietary Layer 2 discovery protocol, enabled by default on Cisco IOS devices. |
| neighbor table | 鄰居表 | The table of devices learned from CDP or LLDP messages. |
| holdtime | 保存時間 | How long a device keeps neighbor information without receiving a new message (CDP default: 180 seconds). |
| Local Interface / Port ID | 本機介面／對方埠 | The local interface on this device versus the interface on the neighbor. |
| `show cdp neighbors detail` | 顯示鄰居詳細資料 | Displays neighbor IP address, software version, VTP domain, native VLAN, and duplex. |
| `no cdp run` / `no cdp enable` | 全域關閉／介面關閉 | Disables CDP globally / on a single interface. |

## 記憶口訣

**「六十、一八〇、預設就開；`neighbors` 只看大概，`detail` 才有 IP 跟版本。」**

## Check-in

**Q1.** R1 shows this line in `show cdp neighbors`: `SW1  Gig 0/0  156  S I  WS-C2960-  Gig 0/1`. Which statement is true?
A. R1 Gi0/0 connects to SW1 Gi0/1　B. R1 Gi0/1 connects to SW1 Gi0/0　C. SW1 Gi0/0 connects to R1 Gi0/1　D. SW1 is a router

**Q2.** Which command displays the IP address and IOS version of a directly connected neighbor?
A. `show cdp`　B. `show cdp neighbors`　C. `show cdp neighbors detail`　D. `show cdp traffic`

**Q3.** An engineer wants to stop CDP only on Fa0/10, which connects to a PC, and keep CDP on all other interfaces. Which configuration does this?
A. `no cdp run` in global configuration mode　B. `no cdp enable` in interface configuration mode　C. `cdp timer 0` in global configuration mode　D. `shutdown` on Fa0/10

<!-- AI-ONLY -->
**Q1 答案：A。** Local Intrfce（Gig 0/0）是 R1 本機，Port ID（Gig 0/1）是 SW1 的埠。B、C 把兩邊看反；D 錯，Capability 是 S I，代表交換器。
中文大意：這一行 CDP 輸出代表哪條連線？

**Q2 答案：C。** `show cdp neighbors` 不含 IP 與版本；`show cdp` 只看全域計時器；`traffic` 是封包統計。
中文大意：哪個指令能看到鄰居的 IP 與 IOS 版本？

**Q3 答案：B。** 介面層級 `no cdp enable` 只關該介面；A 會全域關閉；C 不是合法用法；D 會關掉介面。
中文大意：只在接 PC 的 Fa0/10 停止 CDP，其他介面保留，要怎麼做？
答錯補救：問「local 是哪一邊？」讓玩家用手指在拓樸圖上比。
<!-- /AI-ONLY -->

## 來源

- Cisco IOS Configuration Fundamentals（CDP、`show cdp` 輸出：60 秒／180 秒）— https://www3-realm.cisco.com/en/US/docs/ios/12_2/configfun/configuration/guide/fcf015.html
- Cisco CDP 說明（`cdp run`／`no cdp enable` 預設啟用）— https://cisco.com/c/en/us/support/docs/network-management/discovery-protocol-cdp/43485-cdponios43485.html
- `cdp timer`（範圍 5–254、預設 60）、`show cdp neighbors` 指令參考 — https://www.cisco.com/E-Learning/bulk/public/tac/cim/cib/using_cisco_ios_software/cmdrefs/cdp_timer.htm 、https://www.cisco.com/E-Learning/bulk/public/tac/cim/cib/using_cisco_ios_software/cmdrefs/show_cdp_neighbors.htm
- CDP 目的 MAC `01:00:0C:CC:CC:CC`（SNAP type 0x2000；與 UDLD 共用 MAC）— https://wiki.wireshark.org/CDP 、https://networklessons.com/network-fundamentals/cisco-discovery-protocol-cdp-packet-header （二手來源，Cisco 官方未直接查到）
- `%CDP-4-NATIVE_VLAN_MISMATCH` 訊息格式：https://community.cisco.com/t5/networking-knowledge-base/cdp-4-native-vlan-mismatch-native-vlan-mismatch/ta-p/3817515 （`DUPLEX_MISMATCH` 格式未能查證，以官方文件為準）
- 考綱 2.3 CDP 與 LLDP：https://learningcontent.cisco.com/documents/200-301-CCNA-v1.0.pdf
- 已刪除（無法驗證）：「防火牆、IP 電話預設啟用 CDP」。輸出範例的欄位對齊與 Capability／Platform 截斷為依經驗還原，以真機為準。
