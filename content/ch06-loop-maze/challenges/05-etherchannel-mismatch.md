---
id: ch06-c05
type: troubleshoot
xp: 30
topics: [etherchannel, lacp, pagp, port-channel, channel-group, show-etherchannel-summary, suspended, mode-pairing]
---

# 挑戰 5：四條線綁不起來（EtherChannel Mismatch Detective）

## 任務

Rooty 之前指著機房牆上的四條平行線抱怨「只有一條在幹活」，所以你們把 SW1 與 SW2 之間的線綁成 EtherChannel。結果週一早上，四個分店各自回報一個版本的「綁不起來」。Rooty 只丟給你 `show` 輸出：

「綁不起來的原因只有幾種。**先看 mode 配對，再看成員埠一致**。把每個分店的原因講出來，再說要怎麼改。」

*Task: For each of the four sites, use the `show etherchannel summary` output and the configuration to explain why the EtherChannel does not form, and give the configuration change that makes it come up as `Po1(SU)` with member ports flagged `(P)`.*

## 拓樸

四個分店的結構相同：兩台 2960，用 Gi0/1、Gi0/2 兩條線相連，目標是 **LACP**（IEEE 802.3ad／802.1AX）的 Layer 2 trunk EtherChannel，允許 VLAN 10,20,30。

```
  SW1 ─ Gi0/1 ══════ Gi0/1 ─ SW2
      ─ Gi0/2 ══════ Gi0/2 ─
        目標：Po1，LACP，trunk，allowed VLAN 10,20,30
```

四個分店目前的設定與輸出如下（`show etherchannel summary` 的旗標與排版為依 lesson 10 與常見 Catalyst 輸出整理的示意，實機文字以機型與 IOS 版本為準）。

**分店 A**

```
SW1(config-if-range)# channel-group 1 mode passive      ← Gi0/1–2
SW2(config-if-range)# channel-group 1 mode passive      ← Gi0/1–2

SW1# show etherchannel summary
Group  Port-channel  Protocol    Ports
------+-------------+-----------+-----------------------------------------------
1      Po1(SD)         LACP      Gi0/1(I)    Gi0/2(I)
```

**分店 B**

```
SW1(config-if-range)# channel-group 1 mode active       ← Gi0/1–2
SW2(config-if-range)# channel-group 1 mode desirable     ← Gi0/1–2

SW1# show etherchannel summary
Group  Port-channel  Protocol    Ports
------+-------------+-----------+-----------------------------------------------
1      Po1(SD)         LACP      Gi0/1(I)    Gi0/2(I)
```

**分店 C**

兩端 mode 是 `active`／`passive`（配對正確），但：

```
SW1# show running-config interface gigabitEthernet 0/1
interface GigabitEthernet0/1
 switchport trunk allowed vlan 10,20,30
 switchport mode trunk
 channel-protocol lacp
 channel-group 1 mode active

SW2# show running-config interface gigabitEthernet 0/1
interface GigabitEthernet0/1
 switchport mode access
 channel-protocol lacp
 channel-group 1 mode passive
（Gi0/2 兩端同上）

SW1# show etherchannel summary
Group  Port-channel  Protocol    Ports
------+-------------+-----------+-----------------------------------------------
1      Po1(SD)         LACP      Gi0/1(s)    Gi0/2(s)
```

**分店 D**

```
SW1(config-if-range)# channel-group 1 mode on           ← Gi0/1–2
SW2(config-if-range)# channel-group 1 mode active       ← Gi0/1–2

SW1# show etherchannel summary
Group  Port-channel  Protocol    Ports
------+-------------+-----------+-----------------------------------------------
1      Po1(SD)         -         Gi0/1(D)    Gi0/2(D)
```

（分店 D 的輸出是最不確定的示意：`on` 不送協商封包，實機上各端顯示的狀態可能與此不同；驗收只看你對「mode 配對」的推理，不看這份輸出的逐字內容。）

## 驗收條件

每個分店玩家要交出：

1. **原因**：指出是 mode 配對問題、協定不同、成員埠不一致，還是其他；用 `show etherchannel summary` 的旗標（`SD`、`I`、`s`、`D`）支持你的推理。
2. **修正**：給出要在哪台、哪個介面（`interface range`）或 `interface port-channel 1` 下改的指令。
3. **預期結果**：`show etherchannel summary` 裡出現 `Po1(SU)`，成員旗標為 `(P)`。
4. 簡答：*Which mode combinations form an EtherChannel with LACP?*（**active/active、active/passive**；passive/passive 不行。）

English check: *At least one side must be active (LACP) or desirable (PAgP), both sides must use the same protocol, and `on` pairs only with `on`. All member ports must have consistent speed, duplex and switchport settings.*

## 提示

**L1（方向）**：先看兩端 `channel-group` 的 mode，再看成員埠的 switchport 設定。flags：`SD` 代表 Layer 2、down；成員 `I` 是 stand-alone，`s` 是 suspended。

**L2（具體）**：配對表只有「至少一端主動、兩端同協定」才成功，`on` 只配 `on`。mode 都對還是 `s`，就去比較兩端成員埠的 `switchport mode`、native VLAN、allowed VLAN、speed、duplex。

**L3（近乎答案）**：
- A：兩端都是 ______（都不先開口），把其中一端改成 `active`。
- B：`active` 是 LACP、`desirable` 是 ______，兩個協定不能互通。
- C：SW2 的成員埠是 access，SW1 是 ______；兩端都要一致，並在 Po1 設定 trunk 與 allowed VLAN。
- D：`on` 不協商，只能對 `on`；兩端都 `on`，或兩端改成 LACP。

## AI-ONLY

<!-- AI-ONLY -->
配對規則已用 `python3 -I` 腳本把 lesson 10 的 5 × 5 配對表重建並逐格比對：成功的格子共 **7** 格（active/active、active/passive、passive/active、desirable/desirable、desirable/auto、auto/desirable、on/on），四個分店的結論與腳本一致。

| 分店 | 原因 | 修正 |
|---|---|---|
| A | **passive/passive**：兩端都不主動送 LACP 封包，沒人先開口，永遠不會成形；成員顯示 `I`（stand-alone，沒協商成功），Po1 `SD` | 把其中一端（例如 SW1）改成 `channel-group 1 mode active`（SW2 維持 `passive`）。注意：改 mode 要在成員埠下重新套 `channel-group`（可能需要先 `no channel-group 1`，以實機為準） |
| B | **LACP 對 PAgP**：`active`（LACP）與 `desirable`（PAgP）協定不同，無法互通 | 兩端改成同一協定：把 SW2 改成 `channel-group 1 mode passive`（LACP，與 `active` 配對）；若要走 PAgP，則兩端 `desirable`／`auto` 配對（但考綱與標準做法是 LACP，PAgP 是 Cisco 專有） |
| C | **成員埠不一致**：mode 配對正確（active/passive），但 SW2 成員埠是 `access`，SW1 是 `trunk`；同一個 channel 的成員要一致，兩端也要互相對得上。成員被 `s`（suspended） | 兩端成員埠一致為 trunk，並在 `interface port-channel 1` 設 trunk 與 allowed VLAN：`SW2(config)# interface range gi0/1 - 2` → `switchport mode trunk`；`interface port-channel 1` → `switchport mode trunk`、`switchport trunk allowed vlan 10,20,30`。兩端 native VLAN、allowed VLAN 也要相同 |
| D | **`on` 對 `active`**：`on` 不送任何協商封包，只能與另一端的 `on` 成對 | 兩端都改成 `on`（不建議，Cisco 文件也不建議靜態 `on`），或兩端改成 LACP（SW1 改 `channel-group 1 mode active`，與 SW2 的 `active` 成對，或改 `passive`） |

**修好後的預期輸出**（示意）

```
SW1# show etherchannel summary
Number of channel-groups in use: 1
Number of aggregators:           1

Group  Port-channel  Protocol    Ports
------+-------------+-----------+-----------------------------------------------
1      Po1(SU)         LACP      Gi0/1(P)    Gi0/2(P)
```

並用 `show interfaces trunk` 確認 trunk 的 Port 欄顯示 **Po1**（不是 Gi0/1、Gi0/2）。

**判讀旗標對照**：`SU` = Layer 2、in use（正常）；`SD` = Layer 2、down；`P` = bundled；`I` = stand-alone；`s` = suspended；`H` = hot-standby（LACP 專有）；`D` = down（成員）。

**常見錯誤**

| 玩家的說法 | 問題 |
|---|---|
| 「A 把一端改 `auto`」 | `auto` 是 PAgP 的被動模式，不是 LACP；與 `passive` 也不成對 |
| 「B 把 `desirable` 那端改成 `auto`」 | `active` 對 `auto`，仍是 LACP 對 PAgP，不成功 |
| 「C 把 SW1 也改成 access」 | 與 trunk 的目標不符（要 allowed VLAN 10,20,30）；正確是兩端都 trunk |
| 「D 只改 channel-group 編號」 | 編號只在本機有意義；問題是 mode |
| 「綁起來之後 STP 會 block 其中一條」 | Port-channel 在 STP 眼中是一條邏輯連線，成員不會被個別 block |
| 「綁起來後單一 flow 速度變兩倍」 | 負載平衡是 per-flow 雜湊，同一 flow 走同一條成員線，單一 flow 不超過單線速度 |

**評分**：四個分店都對給 30 XP；缺一個扣 7 XP，並只指出「哪個分店的哪個證據讀錯」。玩家若沒有說出「看 mode 配對 → 看成員一致」的順序，口頭提醒一次。
<!-- /AI-ONLY -->
