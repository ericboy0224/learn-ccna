---
id: ch12-l02
title: STP 與 HSRP 要站同一邊：別讓封包繞遠路
days: [52]
videos: [PvyEcLhmNBk, BgIEhyoETgU]
exam: [1.2, 2.5, 3.5]
xp: 10
---

# STP 與 HSRP 要站同一邊

## 故事鉤子

叮！Rooty 盯著監控螢幕皺眉：「2 樓的 PC 明明只隔一台 Switch 就能到閘道，怎麼 traceroute 顯示它多繞了一跳？」答案藏在兩個你已經學過的好朋友身上：**STP（Spanning Tree Protocol）** 跟 **HSRP（Hot Standby Router Protocol）**，他們各選各的老大，卻沒互相通氣。

## 比喻

叮！想像公司有兩個出入口：**北門**與**南門**。

- STP 是「保全隊長」，決定哪條走廊開放、哪條上鎖（誰是根橋〈root bridge〉、哪些 port 被 block）。
- HSRP 是「櫃台小姐」，決定員工出門要找哪一位當代表（誰是作用中路由器〈active router〉）。

如果保全隊長規定「大家只能走北門」，櫃台卻叫大家去找「南門的代表」，員工就得先走到北門、穿過連通走廊，再繞去南門，白白多走一段。

> 比喻在此為止：STP 不是靠「隊長下令」，而是各 switch 用 BPDU 選舉 root bridge；HSRP 也是 hello 選舉 active，兩個選舉互不相干，才會需要人工對齊。

## 正式說明

兩層式架構的 Distribution 層（D1、D2）同時跑 STP 與 **FHRP（First Hop Redundancy Protocol，第一跳備援協定）**（這裡以 HSRP 為例）：

> 本情境中 D1↔D2 必須在這個 VLAN 內互通（通常是 Layer 2 trunk），否則 D1 收到的封包無法轉給持有 virtual IP 的 D2，HSRP 的 hello 也無法互通。這和 lesson 01 簡化圖把 D↔D 畫成 Layer 3 不同；實際以題目拓樸為準。

```
        [ D1 ]=========[ D2 ]
          \              /
           \            /
            [   A1   ]
               |
              PC1
```

- **STP root bridge**：決定 Layer 2 流量走哪條路。VLAN 10 的 Root 設在 D1，A1 通往 D2 的上行 port 就可能被 STP 擋住（Blocking／Alternate；哪個 port 被擋取決於 bridge ID 與 cost，這裡是典型情況）。
- **HSRP Active**：決定哪台路由器真正回應 virtual IP（預設閘道）。若 D2 是 VLAN 10 的 Active，PC1 的封包要先送到 D2，但 A1 → D2 被 STP 擋了，封包只能 A1 → D1 → D2，再往外送。**多一跳，還吃掉 D1↔D2 的頻寬。**

**最佳實務：同一個 VLAN 的 STP Root Bridge 與 HSRP Active 設在同一台設備。** 要做負載平衡也可以：VLAN 10 以 D1 為 Root + Active，VLAN 20 以 D2 為 Root + Active，兩台各扛一半。

### 怎麼設定（以 D1 為 VLAN 10 的 Root 與 Active 為例）

```
D1(config)# spanning-tree vlan 10 root primary
D1(config)# interface vlan 10
D1(config-if)# ip address 10.0.10.2 255.255.255.0
D1(config-if)# standby version 2
D1(config-if)# standby 10 ip 10.0.10.1
D1(config-if)# standby 10 priority 110
D1(config-if)# standby 10 preempt

D2(config)# spanning-tree vlan 10 root secondary
D2(config)# interface vlan 10
D2(config-if)# ip address 10.0.10.3 255.255.255.0
D2(config-if)# standby version 2
D2(config-if)# standby 10 ip 10.0.10.1
D2(config-if)# standby 10 preempt
```

> `standby 10 priority 110`：HSRP 預設 priority 是 100（範圍 **0–255**，設為 0 亦為合法值），數字大者當 Active；`preempt` 讓優先權較高的設備回來時搶回 Active（Cisco 建議每個 HSRP 介面都設 preempt）。`standby version 2` 為選用；IOS 預設是 HSRP v1，同一 group 的兩台必須同版本。（來源見文末）

## 指令與輸出

驗證 D1 是 VLAN 10 的 Root：

```
D1# show spanning-tree vlan 10

VLAN0010
  Spanning tree enabled protocol ieee
  Root ID    Priority    24586
             Address     0001.4321.AAAA
             This bridge is the root
             Hello Time   2 sec  Max Age 20 sec  Forward Delay 15 sec

  Bridge ID  Priority    24586  (priority 24576 sys-id-ext 10)
             Address     0001.4321.AAAA
             Hello Time   2 sec  Max Age 20 sec  Forward Delay 15 sec
             Aging Time  300 sec
```

驗證 D1 是 HSRP Active：

```
D1# show standby brief
                     P indicates configured to preempt.
                     |
Interface   Grp  Pri P State   Active          Standby         Virtual IP
Vl10        10   110 P Active  local           10.0.10.3       10.0.10.1
```

> Root Bridge 的 Priority 24586 = 24576 + VLAN 10。依 Cisco 文件，`root primary` 在現有 root 的 priority 為預設 32768 時，會把本機 priority 設成 24576；若現有 root 的 priority 低於 24576，則設成比它再小 4096。`root secondary` 設成 28672。`sys-id-ext`（extended system ID）就是 VLAN 號。真實輸出在 Bridge ID 之後還有各 port 的 Role／Sts／Cost／Prio.Nbr／Type 清單，此處省略。

## 考試會怎麼考

1. **為什麼要讓 STP Root 與 HSRP Active 在同一台？** → 避免流量多繞一跳、浪費 D1↔D2 頻寬。
2. **兩者是同一個協定嗎？** 不是。STP 在 Layer 2 決定路徑，HSRP 在 Layer 3 決定誰是預設閘道，兩者**不會自動同步**，要人工設定。
3. **陷阱**：`spanning-tree vlan X root primary` 只管 STP；HSRP 的 `priority`、`preempt` 要另外設。
4. 要做負載平衡 → 不同 VLAN 用不同的 Root/Active 搭配（odd/even 分給兩台）。

## Exam Keywords

| English term | 中文 | 一句英文定義（考試措辭） |
|---|---|---|
| root bridge | 根橋 | The switch with the lowest bridge ID (priority plus MAC address) that all other switches use as the STP reference point. |
| bridge priority | 橋優先權 | The configurable part of the bridge ID; a lower value is preferred, default 32768 plus the VLAN ID. |
| FHRP | 第一跳備援協定 | First Hop Redundancy Protocol: provides a virtual default gateway so hosts keep working if one router fails. |
| HSRP active router | HSRP 作用中路由器 | The router in an HSRP group that forwards traffic sent to the virtual IP address; the highest priority wins. |
| standby router | 備用路由器 | The router that takes over as active if the active router fails. |
| preempt | 搶占 | An HSRP option that lets a higher-priority router take over the active role when it comes online. |
| virtual IP address | 虛擬 IP 位址 | The shared default gateway address that hosts are configured to use in an FHRP group. |
| suboptimal path | 次佳路徑 | A forwarding path that is longer than necessary, for example when the STP root and the HSRP active router are on different switches. |

## 記憶口訣

**「Root 在哪，Active 就在哪」**，一國兩制，別分家。

## Check-in

**Q1.** For VLAN 10, D1 is the STP root bridge and D2 is the HSRP active router. The uplink from access switch A1 to D2 is blocked by STP. What path does traffic from PC1 on A1 take to reach the default gateway?
A. PC1 → A1 → D2 directly
B. PC1 → A1 → D1 → D2 (suboptimal extra hop across the D1–D2 link)
C. Traffic is permanently dropped by A1
D. HSRP automatically moves the STP root bridge to D2

**Q2.** In the output of `show standby brief`, an interface displays `Standby` under the `State` column. What does this indicate?
A. The router is currently forwarding traffic sent to the virtual IP address
B. The router is the backup gateway and will take over if the Active router fails
C. HSRP is disabled on this interface
D. The router has the highest bridge priority for STP

**Q3.** Which global configuration command configures D1 to become the primary STP root bridge for VLAN 20 (assuming other switches use the default priority)?
A. `standby 20 root primary`
B. `spanning-tree vlan 20 root primary`
C. `spanning-tree vlan 20 priority 40000`
D. `interface vlan 20 root primary`

<!-- AI-ONLY -->
**Q1 答案：B。** 中文大意：VLAN 10 的 STP Root 是 D1、HSRP Active 是 D2，且 A1 到 D2 的上行線被 STP 擋住，PC1 送到預設閘道的封包會怎麼走？封包只能沿 STP 放行的路徑 PC1 → A1 → D1，再跨 D1↔D2 互連線送到 D2（Active），多繞一跳且浪費互連頻寬。STP 與 HSRP 不會自動同步（D 錯）。
**Q2 答案：B。** 中文大意：`show standby brief` 顯示 State 為 `Standby` 代表什麼？代表該路由器目前是備援閘道，當 Active 路由器失效時會接手轉送。
**Q3 答案：B。** 中文大意：哪條全域指令能把 D1 設成 VLAN 20 的主要 STP Root Bridge？正確語法是 `spanning-tree vlan 20 root primary`（或直接指定較小且為 4096 倍數的 priority）。
<!-- /AI-ONLY -->

## 來源

- Cisco，Configuring STP（`spanning-tree vlan root primary/secondary`、24576、extended system ID）：https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst2960x/software/15-2_3_e/consolidated_guide/b_1523e_consolidated_2960x_cg/m_lay2_stp_cg_old.html
- Cisco，Configuring HSRP（預設 priority 100、範圍 0–255、preempt、預設 v1）：https://www.cisco.com/c/en/us/td/docs/routers/ios/config/17-x/ntw-servs/b-network-services/m_fhp-hsrp-0.html （經 WebSearch 摘要確認）
- Cisco，HSRP Version 2：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/ipapp_fhrp/configuration/15-mt/fhp-15-mt-book/fhp-hsrp-v2.html
- 「STP root 與 HSRP active 同台」屬業界常見最佳實務（Cisco Community 討論、Cisco vPC 設計指南皆有提及），未找到單一官方章節逐字規定，故本課稱「常見最佳實務」。

