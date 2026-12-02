---
id: ch05-l04
title: 設定 trunk：allowed VLAN、native VLAN 與 show interfaces trunk
days: [17]
videos: [Jl9OOzNaBDU, iRkFE_lpYgc]
exam: [2.1, 2.2]
xp: 10
---

## 故事鉤子

你已經知道 trunk 是什麼了，Rooty 把拓樸圖丟到桌上：「SW1 在樓上、SW2 在樓下，下面接路由器。把 trunk 設起來，而且——只准該走的 VLAN 走。」叮！Switchy 戳了戳你：「小心喔，指令都對了，還是有一個 VLAN 會『隱形』。」

## 比喻

主幹（trunk）像**社區大門的訪客名單**。`allowed vlan` 就是保全手上那張名單：沒在名單上的 VLAN，進不了這條路。但還有一個陷阱：名單上寫了 VLAN 30，但**這棟樓根本沒有 30 號住戶登記（VLAN 沒建立）**，保全一樣不會放行。

（比喻在此為止：真實的 trunk 不是保全人工比對，而是交換器依 allowed 清單與本機 VLAN 資料庫，決定哪些 VLAN 的 frame 可以從這個埠送出或收進來；而且名單是**逐埠**設定的。）

## 正式說明

本課使用的拓樸（Day 17 Lab）：

```
 PC1(V10) Fa0/1 ─┐                                  ┌─ Fa0/1  PC5(V20)
 PC2(V10) Fa0/2 ─┤                                  ├─ Fa0/2  PC6(V10)
 PC3(V30) Fa0/3 ─┤ SW1 Gi0/1 ══trunk══ Gi0/1 SW2    ┴─ Fa0/3  PC7(V10)
 PC4(V30) Fa0/4 ─┘                         Gi0/2
                                              ║ trunk (router-on-a-stick)
                                           Gi0/0
                                              R1
```

- SW1 只有 VLAN 10 與 30 的主機 → SW1–SW2 的 trunk 只需要允許 10、30。
- SW2 有 VLAN 10 與 20 的主機，加上要連路由器 → SW2–R1 的 trunk 要允許 10、20、30。
- VLAN 20 不必過 SW1：VLAN 20 的主機要找 VLAN 10/30 的主機，是**先送路由器，再由路由器以 VLAN 10 或 30 的身份送回 SW2**，再走 trunk 到 SW1。

**trunk 設定的步驟**

1. （只有同時支援 ISL 與 dot1q 的交換器才需要）先 `switchport trunk encapsulation dot1q`。
   在這類平台（例如 Catalyst 3560、3750）省略它、直接下 `switchport mode trunk`，會被拒絕：
   `Command rejected: An interface whose trunk encapsulation is "Auto" can not be configured to "trunk" mode.`
   只支援 802.1Q（dot1q）的交換器（例如 Catalyst 2960，以及 Packet Tracer 的 2960）沒有這個子指令，因為根本沒有第二種封裝可選，直接跳下一步。
   Packet Tracer 的 3560 與真實 3560 一樣接受這個指令；實際以你的平台為準，用 `switchport trunk ?` 查看。
2. `switchport mode trunk`
3. `switchport trunk allowed vlan ...`（限制允許的 VLAN，安全＋效能）
4. `switchport trunk native vlan ...`（改成未使用的 VLAN，兩端一致）
5. 確認所有需要的 VLAN **都在這台交換器上建立**。

**`switchport trunk allowed vlan` 的選項**

| 指令 | 效果 |
|---|---|
| `... allowed vlan 10,30` | **取代**整份清單，變成只有 10、30 |
| `... allowed vlan add 20` | 在**現有清單**後面加上 20 |
| `... allowed vlan remove 20` | 從現有清單移除 20 |
| `... allowed vlan all` | 全部允許（1–4094），也是**預設值** |
| `... allowed vlan except 1-5,10` | 除了這些，其他全部允許 |
| `... allowed vlan none` | 一個都不允許（部分平台文件的語法列表未列出 `none`，以你的平台為準） |
| `no switchport trunk allowed vlan` | 回復預設（允許全部） |

**陷阱預警**：沒有 `add` 的 `allowed vlan 20` 是「**取代**」，會把原本的 10、30 洗掉！

## 指令與輸出

SW1：

```
SW1(config)# interface gigabitEthernet 0/1
SW1(config-if)# switchport mode trunk
SW1(config-if)# switchport trunk allowed vlan 10,30
SW1(config-if)# switchport trunk native vlan 1001
```

SW2（先 trunk 到 SW1，再 trunk 到路由器）：

```
SW2(config)# interface gigabitEthernet 0/1
SW2(config-if)# switchport mode trunk
SW2(config-if)# switchport trunk allowed vlan 10,30
SW2(config-if)# switchport trunk native vlan 1001
SW2(config-if)# interface gigabitEthernet 0/2
SW2(config-if)# switchport mode trunk
SW2(config-if)# switchport trunk allowed vlan 10,20,30
SW2(config-if)# switchport trunk native vlan 1001
```

注意：SW2 上只自動建立了 VLAN 10 與 20（因為有 access 埠用到）。VLAN 30 還不存在：

```
SW2# show interfaces trunk

Port        Mode             Encapsulation  Status        Native vlan
Gi0/1       on               802.1q         trunking      1001
Gi0/2       on               802.1q         trunking      1001

Port        Vlans allowed on trunk
Gi0/1       10,30
Gi0/2       10,20,30

Port        Vlans allowed and active in management domain
Gi0/1       10
Gi0/2       10,20

Port        Vlans in spanning tree forwarding state and not pruned
Gi0/1       10
Gi0/2       10,20
```

`allowed` 有 30，但 `allowed and active` 沒有 30 —— **VLAN 30 的流量到了 SW2 就會被卡住**。補建 VLAN：

```
SW2(config)# vlan 30
SW2(config-vlan)# exit
SW2# show interfaces trunk | begin active
Port        Vlans allowed and active in management domain
Gi0/1       10,30
Gi0/2       10,20,30
```

### 看 trunk 的各欄位

（以下 `show interfaces trunk` 的版面為依常見輸出整理的示意，確切排版以官方文件與實機為準。）

- `Mode on`：手動設成 trunk（下一個 lesson 的 DTP 會看到 `desirable`、`auto` 等）。
- `Encapsulation 802.1q`、`Status trunking`、`Native vlan`。
- Lab 用的是 Packet Tracer 的 2960 交換器，它只支援 dot1q，輸入 `switchport trunk ?` 看不到 `encapsulation` 選項，所以可以直接 `switchport mode trunk`。
- `Negotiation of Trunking: On` 是因為 `switchport mode trunk` 並不會關掉 DTP（Dynamic Trunking Protocol，動態主幹協定，下一課之後才會教）；要關掉才需再加 `switchport nonegotiate`。
- 第二段 `Vlans allowed on trunk`：你**設定允許**的清單。
- 第三段 `allowed and active in management domain`：**允許** AND **本機已建立** 的 VLAN。
- 第四段 spanning tree forwarding 與未被 prune 的 VLAN（STP 之後章節再教）。

另外：**trunk 埠不會出現在 `show vlan brief`**，要用 `show interfaces trunk` 確認。

還想看單一埠細節：

```
SW1# show interfaces gigabitEthernet 0/1 switchport
Name: Gi0/1
Switchport: Enabled
Administrative Mode: trunk
Operational Mode: trunk
Administrative Trunking Encapsulation: dot1q
Operational Trunking Encapsulation: dot1q
Negotiation of Trunking: On
Access Mode VLAN: 1 (default)
Trunking Native Mode VLAN: 1001
Trunking VLANs Enabled: 10,30
...
```

## 考試會怎麼考

1. **陷阱**：`allowed vlan 20`（沒有 add）會**取代**清單；要加要用 `add`。
2. 預設允許所有 VLAN（1–4094）；把清單改回預設用 `switchport trunk allowed vlan all` 或 `no switchport trunk allowed vlan`（沒有 `default` 這個關鍵字）。
3. **陷阱**：trunk 上允許了 VLAN 10，但本機沒建立 VLAN 10 → 不會出現在 `allowed and active`，流量不通。
4. native VLAN 兩端不一致、或 allowed list 兩端不一致，是最常見的 trunk 排錯情境。
5. `show vlan brief` 不顯示 trunk 埠；用 `show interfaces trunk` 或 `show interfaces <int> switchport`。
6. native VLAN 是**逐埠**設定；兩端相連的 trunk 要一致。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| `switchport mode trunk` | 手動設為主幹模式 | Manually configures the interface as a trunk. |
| `switchport trunk allowed vlan` | 允許 VLAN 清單 | Specifies the VLANs that may be carried on the trunk (default: all VLANs). |
| `switchport trunk native vlan` | 設定原生 VLAN | Changes the VLAN whose frames are sent untagged on the trunk. |
| allowed and active | 允許且已建立 | A VLAN that is both permitted on the trunk and created on the local switch. |
| `show interfaces trunk` | 顯示主幹資訊 | Displays trunk ports, native VLAN, and allowed VLANs. |

## 記憶口訣

**「五步驟：封裝（有的才要）、mode、allowed、native、別忘了建 VLAN。」** 以及 **`add` 是加，`allowed vlan 數字` 是換。**

## Check-in

**Q1.** A trunk currently allows VLANs 10 and 30. You enter `switchport trunk allowed vlan 20` on it. Which VLANs does the trunk allow now?
A. 10, 20, 30　B. 20 only　C. 10 and 30 only　D. 1–4094 except 20

**Q2.** Refer to the output. Which VLAN's traffic is blocked on this switch, and why?
```
Port        Vlans allowed on trunk
Gi0/1       10,20,30
Port        Vlans allowed and active in management domain
Gi0/1       10,20
```
A. VLAN 10, because it is the native VLAN
B. VLAN 20, because it is not in the spanning tree
C. VLAN 30, because it is allowed but not created on this switch
D. None; all three VLANs are forwarded

**Q3.** On a Catalyst 3560 that supports both ISL and 802.1Q, `switchport mode trunk` is rejected with "trunk encapsulation is Auto". Which command must be entered first?
A. `switchport trunk native vlan 1`　B. `switchport trunk encapsulation dot1q`　C. `switchport nonegotiate`　D. `switchport trunk allowed vlan all`

<!-- AI-ONLY -->
**Q1 答案：B。** 中文大意：trunk 目前允許 10、30，輸入沒有 `add` 的 `allowed vlan 20` 後允許哪些 VLAN？沒有 `add` 是「取代」整份清單，所以只剩 20。A 是用了 `add` 才會有的結果；C 是沒變；D 是 `except` 的效果。要保留原清單要用 `switchport trunk allowed vlan add 20`。
**Q2 答案：C。** 中文大意：哪個 VLAN 被這台交換器擋住、為什麼？30 在 allowed 清單，但本機沒建立，不在 allowed and active，所以流量不會被轉發。解法：`vlan 30`。A：native VLAN 與此輸出無關；B：本輸出沒有 spanning tree 資訊（STP 之後章節才教）；D：與輸出不符。
**Q3 答案：B。** 中文大意：支援 ISL 與 802.1Q 的 3560 拒絕 trunk 模式，要先下什麼？先指定封裝 dot1q，再 `switchport mode trunk`。A、D 與封裝無關；C 是關閉 DTP，不能解決這個錯誤。2960 沒有這個指令。
答錯補救：請玩家重述「allowed 與 active 差在哪」，用保全名單比喻。
<!-- /AI-ONLY -->

## 來源

- Cisco Community：2960 只支援 802.1Q，沒有 `switchport trunk encapsulation`（社群回覆，非官方文件）— https://community.cisco.com/t5/other-network-architecture/2960-will-not-allow-quot-switchport-trunk-encapsulation-dot1q/m-p/3220787
- Cisco Community：錯誤訊息 "trunk encapsulation is Auto" 與需先指定 dot1q（社群）— https://community.cisco.com/t5/switching/trunking-on-older-switches/m-p/2781675
- Catalyst 2960 Software Configuration Guide（鏡像頁）：`allowed vlan {add | all | except | remove}`、預設允許 1–4094、`no switchport trunk allowed vlan` 還原預設 — https://www.manualsonline.com/manuals/mfg/cisco_systems/2960_12.html?p=240
- `none` 關鍵字：O'Reilly《CCNA Data Center》摘錄 — https://www.oreilly.com/library/view/ccna-data-center/9780133787511/ch10lev3sec3.html
- 考綱 2.1／2.2（含 2.2.a trunk ports、2.2.b 802.1Q、2.2.c native VLAN）：CCNA 200-301 官方認證指南章節列出的考綱 — https://oreilly.com/library/view/ccna-200-301-official/9780135768464/ch08.xhtml
- 未能逐條查證：`show interfaces trunk` 各欄位的確切排版、`show vlan brief` 不列 trunk 埠（業界通則）、`allowed vlan none` 在各平台的行為。
