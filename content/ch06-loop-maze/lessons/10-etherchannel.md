---
id: ch06-l10
title: EtherChannel：把多條線綁成一條（LACP、PAgP 與 on）
days: [23]
videos: [xuo69Joy_Nc, 8gKF2fMMjA8]
exam: [2.4]
xp: 10
---

## 故事鉤子

Rooty 指著機房牆上兩台交換器之間的四條網路線：「四條線，STP 讓三條裝死，只有一條在幹活。你們花了四條線的錢，只拿到一條線的頻寬。」叮！Switchy 舉手：「那如果我們叫 STP 別把它們當成四條，而是當成**同一條**呢？」Rooty 難得抬了抬眉毛：「說說看，怎麼綁？」

## 比喻

EtherChannel 像**把四條單線道併成一條四線道的高速公路**。對外它只有一個交流道編號（Port-channel），車流（flow）依規則分配到各線道，一條線道封閉，其餘線道照常通行。

（比喻在此為止：真實的分流是交換器用 frame 的位址欄位算雜湊，**同一條 flow 永遠走同一條實體線**；所以單一一條 flow 的速度不會超過單一成員線的速度，也不是每個封包輪流換線道。）

## 正式說明

### 為什麼需要 EtherChannel

- **頻寬**：把多條實體連線合併成一條邏輯連線（logical link），總頻寬增加。
- **備援**：一條成員線斷了，其餘成員繼續運作，流量重新分配。
- **與 STP 的關係**：兩台交換器之間若有多條平行線，STP（Spanning Tree Protocol，跨距樹協定，前面幾課）會把多餘的線 block。EtherChannel 把它們綁成一個邏輯介面 **Port-channel**，STP 只看到一條連線，所以不會把成員線 block。
- 邏輯介面叫 `Port-channel N`（縮寫 `Po N`）；設定套用在 Port-channel 上，會同步給成員埠。

```
        ┌── Gi0/1 ══════ Gi0/1 ──┐
  SW1 ──┼── Gi0/2 ══════ Gi0/2 ──┼── SW2        STP 看到的：
        └── Gi0/3 ══════ Gi0/3 ──┘               SW1 ── Po1 ── SW2（一條）
```

### 三種建立方式

| 方式 | 標準 | 模式（mode） | 說明 |
|---|---|---|---|
| PAgP（Port Aggregation Protocol，埠聚合協定） | Cisco 專有 | `desirable` / `auto` | 兩端用 PAgP 封包協商 |
| LACP（Link Aggregation Control Protocol，鏈路聚合控制協定） | IEEE 802.3ad，後來移到 IEEE 802.1AX，開放標準 | `active` / `passive` | 跨廠牌可用 |
| 靜態 | 無 | `on` | 不送任何協商封包，直接強制綁 |

- `desirable`、`active`：**主動**送協商封包。
- `auto`、`passive`：**被動**，只回應對方的協商封包，自己不先發。
- 考綱 2.4 明寫的是 LACP；PAgP 是 Cisco 專有，考試重點放在 LACP，但要看得懂模式名稱。

### 哪些模式配對能成功

| 一端 \ 另一端 | active | passive | desirable | auto | on |
|---|---|---|---|---|---|
| **active** | 成功 | 成功 | 失敗 | 失敗 | 失敗 |
| **passive** | 成功 | **失敗** | 失敗 | 失敗 | 失敗 |
| **desirable** | 失敗 | 失敗 | 成功 | 成功 | 失敗 |
| **auto** | 失敗 | 失敗 | 成功 | **失敗** | 失敗 |
| **on** | 失敗 | 失敗 | 失敗 | 失敗 | 成功 |

重點：

- 至少一端要**主動**（active 或 desirable）；兩端都被動（`passive/passive`、`auto/auto`）沒人先開口，永遠不會成形。
- **LACP 與 PAgP 不能互通**（協定不同）。
- `on` 不送任何協商封包，所以只能跟另一端的 `on` 成對；`on` 對 `active`/`desirable` 等不會成形，而且可能造成單邊綁、單邊沒綁的怪狀況。Cisco 文件也不建議靜態 `on`。
- 兩端的 channel-group **編號只在本機有意義**，不必一致（但習慣上設成一樣，好管理）。

### 成員埠的一致性要求

同一個 channel-group 的所有成員埠必須一致，否則協商失敗，或成員被停用：

- 速度（speed）、雙工（duplex）相同
- switchport 模式相同（都是 access，或都是 trunk）
- access 的 VLAN 相同；trunk 的 native VLAN 與 allowed VLAN 清單相同
- 兩端的設定要互相對得上

### 數量上限

- PAgP 與 `on`：最多 **8** 條成員線同時 active。
- LACP：最多 **16** 條成員線設進 channel-group，其中**最多 8 條 active，其餘 hot-standby**（show 裡旗標為 `H`），active 的線壞掉時由 standby 補上。這個 16/8 的數字在多份教材與 Cisco 社群文件中一致，但本課未取得單一 Cisco 官方頁面逐字佐證，且各平台可能不同，以你的平台文件為準。

### 負載平衡（load balancing）

- 交換器對 frame 的位址欄位算**雜湊（hash）**，由結果決定走哪一條成員線。同一條 flow（例如同一組來源／目的位址）永遠走同一條線，所以是 **per-flow，不是 per-packet**。
- 可用的輸入依平台不同，常見有 `src-mac`、`dst-mac`、`src-dst-mac`、`src-ip`、`dst-ip`、`src-dst-ip`（有些平台還有 port 欄位的選項）。
- 全域設定：`port-channel load-balance src-dst-ip`；查看：`show etherchannel load-balance`。
- 只有一對主機互相通訊時，雜湊結果固定，只會用到一條線；來源／目的越多樣，分配越平均。

### Layer 3 EtherChannel（簡短）

成員埠與 Port-channel 都先 `no switchport` 變成路由埠，再把 IP 設在 `interface port-channel N` 上，不設 trunk。這是考綱「Layer 2/Layer 3 EtherChannel」的 Layer 3 部分（通常是多層交換器或路由器的做法；2960 不支援 Layer 3 功能，以平台為準）。

## 指令與輸出

拓樸：SW1 與 SW2 以 Gi0/1、Gi0/2 兩條線相連，用 LACP 綁成 Port-channel 1，並作為 trunk。

SW1（`active`）：

```
SW1(config)# interface range gigabitEthernet 0/1 - 2
SW1(config-if-range)# channel-protocol lacp
SW1(config-if-range)# channel-group 1 mode active
Creating a port-channel interface Port-channel 1

SW1(config-if-range)# exit
SW1(config)# interface port-channel 1
SW1(config-if)# switchport mode trunk
SW1(config-if)# switchport trunk allowed vlan 10,20,30
```

SW2（`passive`，與 active 配對成功）：

```
SW2(config)# interface range gigabitEthernet 0/1 - 2
SW2(config-if-range)# channel-protocol lacp
SW2(config-if-range)# channel-group 1 mode passive
SW2(config-if-range)# exit
SW2(config)# interface port-channel 1
SW2(config-if)# switchport mode trunk
SW2(config-if)# switchport trunk allowed vlan 10,20,30
```

- `channel-protocol lacp`：把成員埠限定只能用 LACP（`active`/`passive`）。這行是**選用**的；不下也能用 `channel-group 1 mode active` 直接選 LACP。限定協定後，若再下 `mode desirable` 會被拒絕。
- 建議**先設成員埠、再改 Port-channel**，或兩端設定一致後再接線／開埠；Port-channel 上的設定（trunk、allowed VLAN）會套用到成員埠。
- 若使用 `on`：`channel-group 1 mode on`，兩端都要是 `on`。
- 若使用 PAgP：`channel-group 1 mode desirable`（或 `auto`）。

（本課的指令輸出格式依 Cisco 文件與教材常見版面整理，實際文字以機型與 IOS 版本為準。）

驗證：

```
SW1# show etherchannel summary
Flags:  D - down        P - bundled in port-channel
        I - stand-alone s - suspended
        H - Hot-standby (LACP only)
        R - Layer3      S - Layer2
        U - in use      f - failed to allocate aggregator

        M - not in use, minimum links not met
        u - unsuitable for bundling
        w - waiting to be aggregated
        d - default port

Number of channel-groups in use: 1
Number of aggregators:           1

Group  Port-channel  Protocol    Ports
------+-------------+-----------+-----------------------------------------------
1      Po1(SU)         LACP      Gi0/1(P)    Gi0/2(P)
```

**怎麼讀**：

- `Po1(SU)`：第一個字母是**邏輯介面的層級**（`S` = Layer 2，`R` = Layer 3），第二個字母是**狀態**（`U` = in use，`D` = down）。所以 `SU` = Layer 2、使用中（正常）；`SD` = Layer 2、down；Layer 3 EtherChannel 正常則是 `RU`。
- `Gi0/1(P)`：成員旗標。`P` = bundled in port-channel，正常；`I` = stand-alone（沒跟對方綁成功，自己當單獨一條線）；`s` = suspended（被停用，常見原因是設定與其他成員不一致）；`H` = hot-standby（LACP 專有，備用線）；`w` = waiting to be aggregated（等待加入）。
- 其他旗標：`D` = down、`f` = failed to allocate aggregator、`M` = not in use（minimum links 未滿足）、`u` = unsuitable for bundling、`d` = default port。

其他 show 指令：

```
SW1# show etherchannel port-channel
SW1# show interfaces port-channel 1
SW1# show etherchannel load-balance
SW1# show interfaces trunk
```

- `show etherchannel port-channel`：列出每個 Port-channel 的細節（成員、協定、年齡等）。
- `show interfaces port-channel 1`：看邏輯介面的狀態、頻寬（BW）與計數器。成員埠合併後，頻寬為成員的總和（例如兩條 1 Gbps 成員，BW 顯示約 2000000 Kbit/sec；實際顯示依平台與版本而定）。
- `show interfaces trunk`：trunk 的 Port 欄位會看到 `Po1`，而不是 Gi0/1、Gi0/2。

### 排錯：設定不一致

```
SW1# show etherchannel summary
...
Group  Port-channel  Protocol    Ports
------+-------------+-----------+-----------------------------------------------
1      Po1(SD)         LACP      Gi0/1(s)    Gi0/2(s)
```

`SD` + 成員 `s`（suspended）：先檢查兩端 mode 配對（是否 `passive/passive`、協定是否混用）、成員埠 speed/duplex、trunk/access 模式、native VLAN、allowed VLAN 是否一致。成員顯示 `I` 則多半是對端沒有一起設或沒協商起來。

## Packet Tracer 備註

Packet Tracer 的 2960 CLI 支援 `channel-group` 與 `on`、`desirable`、`auto`、`active`、`passive`（Cisco NetAcad 的 Packet Tracer 教學實驗，例如 EtherChannel 實驗，就同時使用 `active`／`passive` 與 `desirable`／`auto`）。但 PT 不是真實 IOS：`show etherchannel summary` 的排版、旗標與計時行為可能與實機略有差異，Layer 3 EtherChannel 與負載平衡選項的支援也依 PT 版本與設備型號而異，請以你的 PT 版本與 `?` 求助的結果為準；有疑問時以官方文件和實機為準。

## 考試會怎麼考

1. **模式配對**：`active/passive` 成功；`passive/passive`、`auto/auto` 不成功；`active/desirable`（LACP 對 PAgP）不成功；`on` 只能對 `on`。
2. **LACP 是 IEEE 開放標準，PAgP 是 Cisco 專有**；考綱明列的是 LACP。
3. **成員埠設定不一致**（speed、duplex、native VLAN、allowed VLAN、access/trunk）→ 成員被 suspended（`s`）或無法綁成 `P`。
4. **讀 `show etherchannel summary`**：`SU` 正常；`SD` 有問題；`P` bundled；`s` suspended；`I` stand-alone；`H` 只出現於 LACP；`RU` 為 Layer 3。
5. **STP 只看到一條連線**：Port-channel 成員不會被個別 block；負載平衡是 per-flow 雜湊，不是 per-packet，所以只有一對主機互通時不會用滿所有成員線。
6. 設定位置：`channel-group` 在**實體介面**（常用 `interface range`）下；trunk 與 allowed VLAN 在 **`interface port-channel N`** 下設定。
7. 關於 STP 成本：STP 把 Port-channel 當一個埠計算 path cost，成本依邏輯介面頻寬而定；實際數值依平台與 STP 版本（STP 成本方法）而定，考前以 `show spanning-tree` 的輸出為準。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| EtherChannel | 乙太通道 | Bundles multiple physical links into one logical link for more bandwidth and redundancy. |
| Port-channel | 埠通道（邏輯介面） | The logical interface that represents the bundled physical ports. |
| LACP | 鏈路聚合控制協定 | An IEEE open-standard protocol (802.3ad / 802.1AX) that negotiates EtherChannel; modes are active and passive. |
| PAgP | 埠聚合協定 | A Cisco-proprietary protocol that negotiates EtherChannel; modes are desirable and auto. |
| `channel-group N mode on` | 靜態綁定 | Forms an EtherChannel without any negotiation protocol. |
| active / passive | 主動／被動 | LACP modes: active initiates negotiation, passive only responds. |
| desirable / auto | 主動／被動（PAgP） | PAgP modes: desirable initiates negotiation, auto only responds. |
| load balancing | 負載平衡 | Distributes flows across member links using a hash of address fields. |
| `show etherchannel summary` | 顯示通道摘要 | Displays each port-channel, its protocol and member port flags. |
| suspended (s) | 被停用 | A member port that is not bundled because its configuration is inconsistent. |
| hot-standby (H) | 熱備援 | An LACP member that is ready to replace a failed active link. |

## 記憶口訣

**「A 與 P 可以，P 與 P 不行；D 與 A 可以，A 與 A 不行（PAgP）；on 只配 on。」** 簡化版：**至少一邊要主動，而且兩邊要同一個協定。** 旗標口訣：**SU 正常、SD 出事；P 綁好、s 被關、I 單飛。**

## Check-in

**Q1.** Switch SW1 interfaces are configured with `channel-group 1 mode passive`. Which mode on SW2 forms an EtherChannel with SW1?
A. `passive`　B. `auto`　C. `active`　D. `on`

**Q2.** Refer to the output. What does it indicate?
```
Group  Port-channel  Protocol    Ports
------+-------------+-----------+-----------------------------------------------
1      Po1(SD)         LACP      Gi0/1(s)    Gi0/2(s)
```
A. Po1 is a working Layer 3 EtherChannel
B. Po1 is a Layer 2 port-channel that is down, and the member ports are suspended
C. Po1 is in use, and both members are bundled
D. Both members are hot-standby ports

**Q3.** Which statement about EtherChannel load balancing is true?
A. Each packet is sent on a different member link in round-robin order
B. A hash of header fields such as source and destination MAC or IP selects the link, so one flow stays on one link
C. Only PAgP supports load balancing
D. STP blocks all but one member link to balance the load

<!-- AI-ONLY -->
**Q1 答案：C。** 中文大意：SW1 設成 `passive`，SW2 設哪個模式才能組成 EtherChannel？`passive` 需要對方主動，所以只能是 `active`（LACP）。A：`passive/passive` 沒人先發封包；B：`auto` 是 PAgP，與 LACP 不互通；D：`on` 不協商，與 `passive` 無法成形。
**Q2 答案：B。** 中文大意：這個輸出代表什麼？`SD` = Layer 2、down；成員 `s` = suspended，通常是兩端設定不一致或 mode 配對錯。A：Layer 3 會顯示 `R`；C：正常會是 `SU` 與 `(P)`；D：hot-standby 的旗標是 `H`。
**Q3 答案：B。** 中文大意：關於 EtherChannel 負載平衡，哪個敘述正確？是 per-flow 雜湊（來源／目的 MAC、IP 等），同一 flow 走同一條線。A：不是 per-packet 輪流；C：LACP 與 PAgP 都能負載平衡；D：EtherChannel 的目的就是讓 STP 把成員視為一條邏輯連線，而不是 block 成員線。
答錯補救：請玩家用「同一條 flow 走同一條線道」的比喻重述，並畫出 active/passive 配對表。
<!-- /AI-ONLY -->

## 來源

- Cisco：Understanding EtherChannel Load Balancing and Redundancy on Catalyst Switches（模式、配對、一致性要求）— https://www.cisco.com/c/en/us/support/docs/lan-switching/etherchannel/12023-4.html
- Cisco：Configuring EtherChannel／PAgP／LACP on Catalyst 系列（模式語法、standby 僅 LACP）— https://www.cisco.com/c/en/us/support/docs/switches/catalyst-4000-series-switches/23408-140.html
- Cisco：Catalyst 3850 Interface and Hardware Component Command Reference，`show etherchannel summary` 旗標 — https://www3-realm.cisco.com/en/US/docs/ios-xml/ios/interface/command/ir-xe-3se-3850-cr-book_chapter_01001.html
- Cisco NetAcad：Packet Tracer Configuring EtherChannel（active/passive、desirable/auto 說明）— https://cisco.tu-sofia.bg/wp-content/uploads/courses/CCNA3/course/files/3.2.1.3%20Packet%20Tracer%20-%20Configuring%20EtherChannel%20Instructions.pdf
- IEEE 802.1AX（LACP 由 802.3ad 轉入 802.1AX）— https://1.ieee802.org/tsn/802-1ax-2014/ 、https://en.wikipedia.org/wiki/Link_aggregation
- 考綱 2.4 "Configure and verify (Layer 2/Layer 3) EtherChannel (LACP)"：官方認證指南章節 — https://www.oreilly.com/library/view/ccna-200-301-official/9780138229856/ch10.xhtml
- 負載平衡指令與 16/8 數字（次要來源）：Cisco 社群與教材 — https://community.cisco.com/t5/networking-documents/how-to-configure-etherchannel-between-a-cisco-catalyst-switch/ta-p/3131595 、https://open-exam-prep.com/study-guides/ccna/chapter-2/etherchannel
- 未能以 Cisco 官方頁面逐條查證（取自次要來源或已標註以平台為準）：LACP 16 成員／8 active 的數字、`channel-protocol lacp` 的拒絕行為、Port-channel 的 BW 與 STP 成本顯示、PT 對各模式與 Layer 3 EtherChannel 的支援細節、`show etherchannel summary` 的逐字排版。
