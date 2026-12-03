---
id: ch12-c02
type: troubleshoot
xp: 30
topics: [stp, hsrp, lan-architecture, two-tier]
---

# 挑戰 02：流量為什麼多繞一跳？（STP × HSRP 對齊）

## 任務

Rooty 收到客訴：「業務部（VLAN 10）的上網速度慢，D1 到 D2 之間的連線永遠塞滿。」你要用 `show` 指令找出原因，再下指令修好，讓 VLAN 10 的流量不必在 D1、D2 之間多繞一跳。

English task: *Troubleshoot suboptimal traffic forwarding in VLAN 10 caused by misaligned STP root bridge and HSRP active router placement. Align both roles on the same distribution switch and verify with `show spanning-tree vlan 10` and `show standby brief`.*

## 拓樸

```
         (Internet)
          │      │
        [D1]════[D2]      D1↔D2：互連線路
          │ ╲  ╱ │
          │  ╲╱  │        A1 的兩條上行線：
          │  ╱╲  │        一條通 D1（轉發中）
          └─[A1]─┘        一條通 D2（被 STP 擋住）
             │
           PC1 (VLAN 10, 10.0.10.50, 閘道 10.0.10.1)
```

- VLAN 10 的 SVI：D1 = 10.0.10.2、D2 = 10.0.10.3，HSRP virtual IP = **10.0.10.1**。
- 目前狀態：
  - HSRP：**D2 是 Active**（priority 110, preempt）；D1 priority 100。
  - STP：**D1 是 VLAN 10 的 Root Bridge**。
  - A1 通往 D2 的上行 port 因此被 STP 設為 Alternate（Blocking）。

## 驗收條件

1. 找出問題：說明為什麼 PC1 的封包要多繞一跳。
2. 修正後，VLAN 10 的 **STP Root 與 HSRP Active 在同一台**（任選 D1 或 D2，但要說明該怎麼設）。
3. 用 `show spanning-tree vlan 10` 與 `show standby brief` 證明已對齊。
4. （加分）設計 VLAN 20 的方案，讓 D1、D2 各自分擔一半 VLAN。

English check: *The suboptimal path is explained, and both the STP root bridge (`This bridge is the root`) and HSRP `Active` state for VLAN 10 reside on the same distribution switch (with `preempt` configured when modifying HSRP priority).*

## 提示

- **L1**：STP 決定 Layer 2 走哪條路，HSRP 決定 PC 的封包要送給誰。這兩個決定是各做各的。
- **L2**：比較 `show spanning-tree vlan 10`（誰是 Root）與 `show standby brief`（誰是 Active）。要讓它們一致，你可以改 Root，也可以改 HSRP priority。
- **L3**：把 D2 設成 VLAN 10 的 Root：`spanning-tree vlan 10 root primary`（在 D2）；或把 D1 的 HSRP priority 調到高於 D2 並啟用 `preempt`。

## AI-ONLY

### 診斷證據

```
D1# show spanning-tree vlan 10 | include root
             This bridge is the root

D2# show standby brief
Interface   Grp  Pri P State   Active          Standby         Virtual IP
Vl10        10   110 P Active  local           10.0.10.2       10.0.10.1
```

結論：STP Root = D1，HSRP Active = D2 → A1 到 D2 的 port 被擋，PC1 的封包流程 PC1 → A1 → D1 → (D1↔D2) → D2（Active）→ Internet，多一跳。

### 解法（二選一）

**A. 讓 D2 變 STP Root（和 Active 同一台）：**

```
D2(config)# spanning-tree vlan 10 root primary
D1(config)# spanning-tree vlan 10 root secondary
```

**B. 讓 D1 變 HSRP Active（和 Root 同一台）：**

```
D1(config)# interface vlan 10
D1(config-if)# standby 10 priority 120
D1(config-if)# standby 10 preempt
```

### 預期驗證（採解法 B）

```
D1# show standby brief
Interface   Grp  Pri P State   Active          Standby         Virtual IP
Vl10        10   120 P Active  local           10.0.10.3       10.0.10.1
```

加上 `show spanning-tree vlan 10` 在 D1 上仍顯示 `This bridge is the root`。

### 加分：負載平衡

- VLAN 10：D1 Root primary + HSRP priority 120。
- VLAN 20：D2 Root primary（D1 secondary）+ D2 的 VLAN 20 HSRP priority 120。

### 常見錯誤

| 錯誤 | 說明 |
|---|---|
| 只調高 D1 的 HSRP priority，卻沒設 `preempt` | D2 已是 Active，D1 不會搶回，Root 與 Active 仍不同台 |
| 以為 HSRP 會自動跟 STP 同步 | 不會，兩者要人工對齊 |
| 把 D1、D2 的 HSRP priority 設成相同 | 同分時比 IP，較高 IP 當 Active，結果不可預期 |
<!-- /AI-ONLY -->
