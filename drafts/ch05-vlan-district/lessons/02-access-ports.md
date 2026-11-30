---
id: ch05-l02
title: 建立 VLAN 與 access port：把埠分配進各部門
days: [16]
videos: [cjFzOnm6u1g, -tq7f3xtyLQ]
exam: [2.1]
xp: 10
---

## 故事鉤子

牆的概念懂了，現在 Rooty 把一台全新的 SW1 丟給你：「24 個埠全擠在 VLAN 1。三個部門，天亮前分好。」叮！Switchy 遞給你一盒標籤：「每個埠貼上部門名字就行啦！」

## 比喻

交換器的每個埠像**宿舍門牌**。出廠時所有房間都貼著「VLAN 1：預設大廳」。你要做的是把門牌換成「工程部（10）」「人資部（20）」「業務部（30）」。換門牌的指令叫 `switchport access vlan`；而「這個房間只住一個部門的人」就是 **access port**。

## 正式說明

- **VLAN 1（名稱 `default`）**：所有埠出廠時都在這裡。
- 預設就存在、**不能刪除**的 VLAN：**1** 與 **1002–1005**（FDDI、Token Ring 的老技術，CCNA 不考細節，只要知道它們存在且刪不掉）。
- **access port**：只屬於**單一 VLAN**、通常接 PC、印表機等終端裝置的埠。
- **trunk port**：可以同時載運**多個 VLAN** 的埠（下一課）。
- 以 `switchport mode access` **明確指定**埠模式，不要依賴自動協商。
- `switchport access vlan 10`：把埠放進 VLAN 10。**如果 VLAN 10 不存在，交換器會自動建立它**（名稱預設為 `VLAN0010`）。
- 也可以先用 `vlan 10` 手動建立，再用 `name ENGINEERING` 改名（名稱純屬標籤，不影響功能）。

### VLAN 規劃圖（Day 16 Lab 的拓樸）

```
 PC1 .1   ─┐                      ┌─ Gi0/1 ──── R1 Gi0/0 (10.0.0.62/26)  ← VLAN10
 PC2 .2   ─┘ VLAN10               │
 PC3 .65  ─┐                      │
 PC4 .66  ─┘ VLAN20     ═══ SW1 ═══╪─ Gi1/1 ──── R1 Gi0/1 (10.0.0.126/26) ← VLAN20
 PC5 .129 ─┐                      │
 PC6 .130 ─┘ VLAN30               └─ Gi2/1 ──── R1 Gi0/2 (10.0.0.190/26) ← VLAN30
```

Lab 的做法是：每個 VLAN 在交換器上拉一條線到 R1 的不同介面（R1 Gi0/0、Gi0/1、Gi0/2 分別設成各子網的閘道 `10.0.0.62`、`10.0.0.126`、`10.0.0.190`，遮罩 `255.255.255.192`）。這樣 R1 在三個 VLAN 各有一隻腳，就能當 inter-VLAN routing 的中繼站。這浪費介面，後面會學更有效率的 router-on-a-stick。

## 指令與輸出

出廠狀態：

```
SW1# show vlan brief

VLAN Name                             Status    Ports
---- -------------------------------- --------- -------------------------------
1    default                          active    Fa0/1, Fa0/2, Fa0/3, Fa0/4
                                                Fa0/5, Fa0/6, Fa0/7, Fa0/8
                                                Gi0/1, Gi0/2
1002 fddi-default                     act/unsup
1003 token-ring-default               act/unsup
1004 fddinet-default                  act/unsup
1005 trnet-default                    act/unsup
```

設定（用 `interface range` 一次設多個埠）：

```
SW1# configure terminal
SW1(config)# interface range fastEthernet 0/1 - 2
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# switchport access vlan 10
% Access VLAN does not exist. Creating vlan 10
SW1(config-if-range)# exit
SW1(config)# interface range fastEthernet 0/3 - 4
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# switchport access vlan 20
% Access VLAN does not exist. Creating vlan 20
SW1(config-if-range)# exit
SW1(config)# interface range fastEthernet 0/5 - 6
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# switchport access vlan 30
% Access VLAN does not exist. Creating vlan 30
SW1(config-if-range)# exit
SW1(config)# vlan 10
SW1(config-vlan)# name ENGINEERING
SW1(config-vlan)# vlan 20
SW1(config-vlan)# name HR
SW1(config-vlan)# vlan 30
SW1(config-vlan)# name SALES
SW1(config-vlan)# end
```

驗證：

```
SW1# show vlan brief

VLAN Name                             Status    Ports
---- -------------------------------- --------- -------------------------------
1    default                          active    Fa0/7, Fa0/8, Gi0/1, Gi0/2
10   ENGINEERING                      active    Fa0/1, Fa0/2
20   HR                               active    Fa0/3, Fa0/4
30   SALES                            active    Fa0/5, Fa0/6
1002 fddi-default                     act/unsup
1003 token-ring-default               act/unsup
1004 fddinet-default                  act/unsup
1005 trnet-default                    act/unsup
```

注意：`show vlan brief` 一共 **8 個 VLAN**（1、10、20、30、1002–1005）。

看單一埠的設定：

```
SW1# show interfaces fastEthernet 0/1 switchport
Name: Fa0/1
Switchport: Enabled
Administrative Mode: static access
Operational Mode: static access
Administrative Trunking Encapsulation: dot1q
Operational Trunking Encapsulation: native
Negotiation of Trunking: Off
Access Mode VLAN: 10 (ENGINEERING)
Trunking Native Mode VLAN: 1 (default)
...
```

驗證廣播範圍（Lab 做法，Packet Tracer 模擬模式）：PC1 `ping 10.0.0.63`（VLAN 10 子網的 broadcast IP）時，交換器只把它轉給同 VLAN 的 R1 與 PC2，PC3~PC6 完全收不到。

## 考試會怎麼考

1. 在 `show vlan brief` 中，**trunk 埠不會出現在任何 VLAN 的 Ports 欄**（下一課會再看到）。這裡只有 access 埠。
2. **陷阱**：給不存在的 VLAN 指派埠 → 交換器**自動建立**該 VLAN（不是報錯、也不是停用埠）。
3. **陷阱**：建立 10、20、30 三個 VLAN 後，`show vlan brief` 顯示 **8 個** VLAN，不是 3 個。
4. VLAN 1 與 1002–1005 不能刪除；VLAN 1 是所有埠的預設 VLAN。
5. 想把某埠「還給」預設 VLAN，用 `no switchport access vlan`（或指派回 vlan 1）。刪掉 VLAN（`no vlan 10`）**不會**把埠移回 VLAN 1，那些埠會變成非活動狀態，要特別留意。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| access port | 存取埠 | A switchport that belongs to a single VLAN and usually connects to an end host. |
| trunk port | 主幹埠 | A switchport that carries multiple VLANs. |
| default VLAN | 預設 VLAN | VLAN 1, to which all interfaces belong by default. |
| `show vlan brief` | 顯示 VLAN 摘要 | Displays the VLANs on the switch and the access ports assigned to each. |
| `switchport mode access` | 設為存取模式 | Statically configures the interface as an access port. |

## 記憶口訣

**「mode 先講，vlan 再放」**：`switchport mode access` → `switchport access vlan N`。

## Check-in

**Q1.** 你在全新的交換器上，直接對 Fa0/1 輸入 `switchport access vlan 50`，而且從沒建立過 VLAN 50。會發生什麼事？

**Q2.** 一台全新交換器，你建立了 VLAN 10、20、30，`show vlan brief` 會列出幾個 VLAN？

**Q3.** 下面輸出中，Fa0/9 這個埠目前屬於哪個 VLAN？為什麼？
```
SW1# show vlan brief
VLAN Name        Status    Ports
1    default     active    Fa0/7, Fa0/8, Fa0/10
10   ENGINEERING active    Fa0/1, Fa0/2
```

<!-- AI-ONLY -->
**Q1 答案**：交換器顯示 `% Access VLAN does not exist. Creating vlan 50`，自動建立 VLAN 50（名稱 VLAN0050），並把 Fa0/1 放進去。指令不會失敗。
**Q2 答案**：8 個（1、10、20、30、1002、1003、1004、1005）。
**Q3 答案**：看不出來／不在這兩個 VLAN 的清單中。Fa0/9 沒出現在任何 VLAN 的 Ports 欄，最常見原因是它是 **trunk 埠**（trunk 不列在 show vlan brief）。也有可能被指派到一個已被刪除的 VLAN。正解重點：「沒列出的埠通常是 trunk」，不是「VLAN 1」。
答錯補救：用「門牌」比喻，再請玩家實際敲 `show interfaces fa0/9 switchport` 看 Administrative Mode。
<!-- /AI-ONLY -->


## 來源

- 「刪除 VLAN 後，原屬埠變 inactive、不會移回 VLAN 1」：Cisco Catalyst 2960 Software Configuration Guide, Configuring VLANs — https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst2960/software/release/15-0_2_se/configuration/guide/scg2960/swvlan.pdf
- 其餘事實來自逐字稿 cjFzOnm6u1g、-tq7f3xtyLQ。
