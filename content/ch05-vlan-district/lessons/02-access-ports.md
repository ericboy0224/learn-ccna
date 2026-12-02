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

交換器的每個埠像**宿舍門牌**。出廠時所有房間都貼著「VLAN 1：預設大廳」。你要做的是把門牌換成「工程部（10）」「人資部（20）」「業務部（30）」。換門牌的指令叫 `switchport access vlan`；而「這個房間只住一個部門的人」就是存取埠（**access port**）。

（比喻在此為止：真實的埠不會「看人」，它只是在交換器內部被標記成屬於某個 VLAN；門牌也不會讓人走錯房，隔離是交換器轉發時強制執行的。）

## 正式說明

- **預設 VLAN（default VLAN）= VLAN 1（名稱 `default`）**：所有埠出廠時都在這裡。
- 預設就存在、**不能刪除**的 VLAN：**1** 與 **1002–1005**（保留給 FDDI 與 Token Ring 這兩種老技術，名稱是 `fddi-default`、`token-ring-default`、`fddinet-default`、`trnet-default`；考試只要知道它們存在且刪不掉；「1002–1005 不能刪除」的原文出自較大型 Catalyst 平台的文件，2960 上以官方文件為準）。
- **存取埠（access port）**：只屬於**單一 VLAN**、通常接 PC、印表機等終端裝置的埠。
- **主幹埠（trunk port）**：可以同時載運**多個 VLAN** 的埠（下一課）。
- **normal range** VLAN 是 1–1005；本章只設定 normal range（考綱 2.1 寫的是 normal range）。
- 以 `switchport mode access` **明確指定**埠模式，不要依賴自動協商。
- `switchport access vlan 10`：把埠放進 VLAN 10。**如果 VLAN 10 不存在，交換器會自動建立它**（名稱預設為 `VLAN0010`；上面範例的提示文字 `% Access VLAN does not exist. Creating vlan 10` 為常見輸出，確切措辭以官方文件與實機為準）。
- 也可以先用 `vlan 10` 手動建立，再用 `name ENGINEERING` 改名（名稱純屬標籤，不影響功能）。

### VLAN 規劃圖（Day 16 Lab 的拓樸，已改成 2960-24 的實際埠號）

```
 PC1 .1   ─ Fa0/1 ┐                  ┌─ Fa0/7 ──── R1 Gi0/0 (10.0.0.62/26)  ← VLAN10
 PC2 .2   ─ Fa0/2 ┘ VLAN10           │
 PC3 .65  ─ Fa0/3 ┐                  │
 PC4 .66  ─ Fa0/4 ┘ VLAN20   SW1 ────┼─ Fa0/8 ──── R1 Gi0/1 (10.0.0.126/26) ← VLAN20
 PC5 .129 ─ Fa0/5 ┐                  │
 PC6 .130 ─ Fa0/6 ┘ VLAN30           └─ Fa0/9 ──── R1 Gi0/2 (10.0.0.190/26) ← VLAN30
```

Lab 的做法是：每個 VLAN 在交換器上拉一條線到 R1 的不同介面（R1 Gi0/0、Gi0/1、Gi0/2 分別設成各子網的閘道 `10.0.0.62`、`10.0.0.126`、`10.0.0.190`，遮罩 `255.255.255.192`）。這樣 R1 在三個 VLAN 各有一隻腳，就能當 inter-VLAN routing 的中繼站。這浪費介面，後面會學更有效率的 router-on-a-stick。連 R1 的三個埠（Fa0/7–9）要到「挑戰 1」才設定，所以下面的輸出它們仍在 VLAN 1。

## 指令與輸出

出廠狀態：

```
SW1# show vlan brief

VLAN Name                             Status    Ports
---- -------------------------------- --------- -------------------------------
1    default                          active    Fa0/1, Fa0/2, Fa0/3, Fa0/4
                                                Fa0/5, Fa0/6, Fa0/7, Fa0/8
                                                Fa0/9, Fa0/10, Fa0/11, Fa0/12
                                                Fa0/13, Fa0/14, Fa0/15, Fa0/16
                                                Fa0/17, Fa0/18, Fa0/19, Fa0/20
                                                Fa0/21, Fa0/22, Fa0/23, Fa0/24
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
1    default                          active    Fa0/7, Fa0/8, Fa0/9, Fa0/10
                                                Fa0/11, Fa0/12, Fa0/13, Fa0/14
                                                Fa0/15, Fa0/16, Fa0/17, Fa0/18
                                                Fa0/19, Fa0/20, Fa0/21, Fa0/22
                                                Fa0/23, Fa0/24, Gi0/1, Gi0/2
10   ENGINEERING                      active    Fa0/1, Fa0/2
20   HR                               active    Fa0/3, Fa0/4
30   SALES                            active    Fa0/5, Fa0/6
1002 fddi-default                     act/unsup
1003 token-ring-default               act/unsup
1004 fddinet-default                  act/unsup
1005 trnet-default                    act/unsup
```

注意：`show vlan brief` 一共 **8 個 VLAN**（1、10、20、30、1002–1005）。上面的輸出是 Catalyst 2960 常見格式；埠的排版與 IOS 版本有關，以你的設備為準。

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

驗證廣播範圍（Lab 做法，在 Packet Tracer 的 Simulation 模式觀察封包）：PC1 `ping 10.0.0.63`（VLAN 10 子網的 broadcast IP）時，frame 的目的 MAC 是廣播，交換器只把它轉給同 VLAN 的埠（PC2 與接 R1 的 Fa0/7；Fa0/7 要先設好才會轉），PC3~PC6 收不到。實際 PT 版本的 ping 行為以你手上的結果為準。

## 考試會怎麼考

1. 在 `show vlan brief` 中，**trunk 埠不會出現在任何 VLAN 的 Ports 欄**（下一課會再看到）。這裡只有 access 埠。
2. **陷阱**：在 Catalyst IOS 上給不存在的 VLAN 指派 access 埠 → 交換器**自動建立**該 VLAN（不是報錯、也不是停用埠）。（若交換器處於 VTP client 模式則不能建立 VLAN，VTP 在後面的 lesson 才教。）
3. **陷阱**：建立 10、20、30 三個 VLAN 後，`show vlan brief` 顯示 **8 個** VLAN，不是 3 個。
4. VLAN 1 與 1002–1005 不能刪除；VLAN 1 是所有埠的預設 VLAN。
5. 想把某埠「還給」預設 VLAN，用 `no switchport access vlan`（或指派回 vlan 1）。刪掉 VLAN（`no vlan 10`）**不會**把埠移回 VLAN 1，那些埠仍指向已不存在的 VLAN，狀態為 inactive、收到的流量被丟棄（`show interfaces status` 可看到 inactive）。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| access port | 存取埠 | A switchport that belongs to a single VLAN and usually connects to an end host. |
| trunk port | 主幹埠 | A switchport that carries multiple VLANs. |
| default VLAN | 預設 VLAN | VLAN 1, to which all interfaces belong by default. |
| show vlan brief | 顯示 VLAN 摘要 | Displays the VLANs on the switch and the access ports assigned to each. |
| switchport mode access | 設為存取模式 | Statically configures the interface as an access port. |

## 記憶口訣

**「mode 先講，vlan 再放」**：`switchport mode access` → `switchport access vlan N`。

## Check-in

**Q1.** On a new switch, an engineer enters `switchport access vlan 50` on Fa0/1. VLAN 50 was never created. What happens?

A. The command is rejected with an error and Fa0/1 stays in VLAN 1
B. The switch creates VLAN 50 automatically and places Fa0/1 in it
C. Fa0/1 is placed in VLAN 50 but is error-disabled until VLAN 50 is created
D. The switch creates VLAN 50 only if VTP is enabled

**Q2.** On a new switch, an engineer creates VLANs 10, 20 and 30 and assigns no ports. How many VLANs does `show vlan brief` display?

A. 3　B. 4　C. 8　D. 1005

**Q3.** Refer to the output. Fa0/9 is not in the Ports column of any VLAN. What is the most likely reason?

```
SW1# show vlan brief
VLAN Name        Status    Ports
1    default     active    Fa0/7, Fa0/8, Fa0/10
10   ENGINEERING active    Fa0/1, Fa0/2
```

A. Fa0/9 is a trunk port
B. Fa0/9 is administratively shut down
C. Fa0/9 belongs to VLAN 1 by default and is hidden
D. Fa0/9 is an access port in VLAN 1002

<!-- AI-ONLY -->
**Q1 答案**：B。交換器顯示 `% Access VLAN does not exist. Creating vlan 50`，自動建立 VLAN 50（名稱 VLAN0050）並放入 Fa0/1。A 錯；C、D 是捏造行為（VTP 與此無關，VTP 屬後面章節）。
中文大意：對不存在的 VLAN 50 指派 access 埠，會發生什麼事？

**Q2 答案**：C。1、10、20、30、1002、1003、1004、1005 共 8 個。A 忽略預設 VLAN；D 是 normal range 的上限，不是顯示數量。
中文大意：建立 VLAN 10/20/30 後 show vlan brief 列出幾個 VLAN？

**Q3 答案**：A。Trunk 埠不列在 show vlan brief 的 Ports 欄，所以缺少的埠最常見是 trunk。B 錯：被 shutdown 的 access 埠仍會列在它所屬的 VLAN；C 錯：VLAN 1 的埠會被列出（如 Fa0/7、Fa0/8、Fa0/10）；D 錯：access 埠不會被列在 1002–1005 這種保留 VLAN 下作為此題的合理原因（出題重點是 trunk）。其他可能（例如埠指向不存在的 VLAN）也會讓埠沒列出，驗證用 `show interfaces fa0/9 switchport` 看 Administrative Mode。
中文大意：Fa0/9 沒出現在任何 VLAN 的 Ports 欄，最可能的原因？

答錯補救：用「門牌」比喻，再請玩家實際敲 `show interfaces fa0/9 switchport` 看 Administrative Mode。
<!-- /AI-ONLY -->

## 來源

- VLAN 編號範圍（normal 1–1005、extended 1006–4094）、VLAN 1 不能刪除、1002–1005 為 FDDI／Token Ring 預設 VLAN 且不能刪除：Cisco IOS／Catalyst 設定指南（搜尋結果摘要確認；其中「不能刪除 1002–1005」的原文出自 Catalyst 4500/6500 時代的 IOS 指南，未能在 2960 專屬文件確認，視為通則，以官方文件為準）— https://www.cisco.com/en/US/docs/general/Test/dwerblo/broken_guide/vlans.html
- 「刪除 VLAN 後，原屬埠變 inactive、不會移回 VLAN 1」：Cisco Catalyst 2960 Software Configuration Guide, Configuring VLANs（先前草稿引用；本次僅以社群討論交叉確認「埠仍指向不存在的 VLAN、流量被丟棄」）— https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst2960/software/release/15-0_2_se/configuration/guide/scg2960/swvlan.pdf ；https://community.cisco.com/t5/switching/effect-of-vlan-deletion-on-access-port-traffic/td-p/2917830
- 「switchport access vlan 對不存在的 VLAN 會自動建立」：Cisco Press 文章（僅確認行為；`% Access VLAN does not exist. Creating vlan N` 訊息格式與 `VLANnnnn` 預設名稱來自逐字稿與常見 IOS 輸出，未在官方文件逐字確認）— https://ciscopress.com/articles/article.asp?p=2350406
- 考綱編號：https://learningcontent.cisco.com/documents/200-301-CCNA-v1.0.pdf
- 其餘事實來自逐字稿 cjFzOnm6u1g、-tq7f3xtyLQ。
