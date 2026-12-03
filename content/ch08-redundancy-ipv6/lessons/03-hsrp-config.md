---
id: ch08-l03
title: 動手設 HSRP：standby 指令全家桶
days: [29]
videos: [43WnpwQMolo, uho5Z2nFhb8]
exam: [3.5]
xp: 10
---

# 動手設 HSRP：standby 指令全家桶

## 故事鉤子

叮！Rooty 說：「考綱只要你『描述』FHRP，不用你會設定。但沒摸過，永遠不會真懂。」於是他把 R1、R2 的機房鑰匙丟給你。目標：讓 R1 當主閘道，R2 待命，R1 回來時要能把位子搶回來。

## 比喻

HSRP 設定就像排班表：先寫「櫃台分機號碼」（`standby ip`），再給每個人「資歷分數」（`priority`，分數高的先上），最後決定「資深員工銷假回來要不要把位子拿回來」（`preempt`）。

> **比喻在此為止：** 排班表是人寫好、人執行；HSRP 是兩台路由器靠 Hello 即時比較 priority（相同再比介面 IP），而且 **兩台的 group 號碼、版本、VIP 必須一致**，這些細節排班表比喻不會告訴你。

## 正式說明

HSRP 直接設在 **連接該子網的介面** 上。常用指令：

| 指令 | 作用 |
|---|---|
| `standby version 2` | 改用 HSRP v2（預設 v1）。兩台必須一致 |
| `standby <group> ip <vip>` | 設定虛擬 IP，同時啟動 HSRP |
| `standby <group> priority <0-255>` | 優先權，預設 **100**，越高越優先 |
| `standby <group> preempt` | 啟用搶佔 |

**選誰當 Active？**

1. Priority 最高者。
2. Priority 相同，**介面 IP 較高者**。

**重點細節：**

- **Group 號碼兩台必須相同**。若省略 group 號碼，預設是 group 0。
- `standby version` 套用在整個介面，不用指定 group。
- `preempt` 只要設在「想當 Active 的那台」就能搶；另一台不必設。
- **版本不一致**：兩台無法協商，結果是兩台都認為自己是 Active（`show standby brief` 兩台都顯示 Active）；v2 封包會被 v1 路由器忽略，且切換版本會讓 group 重新初始化（虛擬 MAC 改變）。
- 預設 timers：hello **3 秒**、hold **10 秒**。
- 在 Layer 3 switch 上，HSRP 設在 SVI（`interface vlan N`）；Layer 2 switch 沒有路由表，管理用的預設閘道要用 `ip default-gateway`。

## 指令與輸出

R1（想當 Active，介面 IP `10.0.1.253`）：

```
R1(config)# interface g0/0
R1(config-if)# standby version 2
R1(config-if)# standby 1 ip 10.0.1.254
R1(config-if)# standby 1 priority 200
R1(config-if)# standby 1 preempt
```

R2（介面 IP `10.0.1.252`）：

```
R2(config)# interface g0/0
R2(config-if)# standby version 2
R2(config-if)# standby 1 ip 10.0.1.254
R2(config-if)# standby 1 priority 50
```

驗證：

```
R1# show standby brief
                     P indicates configured to preempt.
                     |
Interface   Grp  Pri P State   Active          Standby         Virtual IP
Gi0/0       1    200 P Active  local           10.0.1.252      10.0.1.254
```

```
R2# show standby brief
                     P indicates configured to preempt.
                     |
Interface   Grp  Pri P State   Active          Standby         Virtual IP
Gi0/0       1    50    Standby 10.0.1.253      local           10.0.1.254
```

`show standby`（節錄）：

```
R1# show standby
GigabitEthernet0/0 - Group 1 (version 2)
  State is Active
  Virtual IP address is 10.0.1.254
  Active virtual MAC address is 0000.0c9f.f001 (MAC In Use)
  Hello time 3 sec, hold time 10 sec
  Preemption enabled
  Active router is local
  Standby router is 10.0.1.252, priority 50
  Priority 200 (configured 200)
  Group name is "hsrp-Gi0/0-1" (default)
```

PC 端驗證：default gateway 要填 `10.0.1.254`。`tracert 8.8.8.8` 的第一跳顯示的是 Active 路由器的 **真實介面 IP**（`10.0.1.253`），不是 VIP。R1 關機後第一跳變成 `10.0.1.252`；R1 開機且有 preempt，第一跳會回到 `10.0.1.253`。

## 考試會怎麼考

- 看 `show standby brief` 判斷：誰是 Active、誰是 Standby、VIP 是什麼、哪台有 `P`（preempt）。
- 「R1 priority 100、R2 priority 100，誰當 Active？」→ IP 較高者。
- 「R1 回來為什麼沒搶回 Active？」→ 沒設 preempt。
- **陷阱**：priority 是越大越好（與 STP 的 bridge priority 越小越好相反）。
- **陷阱**：group 號碼不一致，兩台各自為政。
- **陷阱**：v1 與 v2 不相容。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| standby ip | 設定虛擬 IP | Interface command that defines the HSRP virtual IP and starts HSRP for that group. |
| Priority | 優先權 | HSRP value (0-255, default 100); the highest priority becomes active. |
| Preempt | 搶佔 | Allows a router to take over the active role when it has higher priority than the current active. |
| HSRP group | HSRP 群組 | A number that must match on all routers sharing the same virtual IP. |
| show standby brief | 簡要顯示 HSRP 狀態 | Command that shows interface, group, priority, state, active/standby routers, and virtual IP. |
| Default gateway | 預設閘道 | The address hosts send off-subnet traffic to; with HSRP it is the virtual IP. |

## 記憶口訣

**「VIP 對上，Group 同號，版本一致，大者為王，搶回要 preempt。」**

## Check-in

**Q1.** Router R1 (`G0/0` IP `10.0.1.2`, priority `100`) and Router R2 (`G0/0` IP `10.0.1.3`, priority `100`) boot simultaneously in HSRP group 1 without preemption configured. Which router becomes Active?
- A. R1, because it has the lower IP address
- B. R2, because it has the higher interface IP address to break the priority tie
- C. Both become Active
- D. Neither becomes Active until preemption is enabled

**Q2.** Refer to the following `show standby brief` output:
```
Interface   Grp  Pri P State   Active          Standby         Virtual IP
Gi0/1       10   120 P Standby 192.168.1.1     local           192.168.1.254
```
Which statement accurately describes the local router?
- A. It is the Active router with virtual IP `192.168.1.1`
- B. It is the Standby router for group 10, configured with priority 120 and preemption enabled, sharing VIP `192.168.1.254`
- C. It is in group 120 with preemption disabled
- D. It uses `192.168.1.254` as its physical interface IP

**Q3.** R1 has HSRP priority `200` with `standby 1 preempt`, while R2 has priority `50` without `preempt`. After R1 reboots and recovers, what happens?
- A. R1 stays Standby because R2 did not configure `preempt`
- B. R1 reclaims the Active role because preemption only needs to be configured on the router that wants to preempt
- C. HSRP enters a duplicate-address conflict
- D. R2 raises its priority to 200 automatically

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：R1（`10.0.1.2`，priority 100）與 R2（`10.0.1.3`，priority 100）同時開機，誰會當 HSRP Active？
解析：Priority 相同時比介面 IP，**較高者勝出**（`10.0.1.3` > `10.0.1.2`），因此 R2 當 Active。

**Q2 答案：B。**
中文大意：依 `show standby brief` 輸出，本機路由器的狀態與參數為何？
解析：State 欄為 `Standby`（Standby 欄顯示 `local`），Grp = 10，Pri = 120，`P` 代表已開 `preempt`，目前 Active 是 `192.168.1.1`，VIP 是 `192.168.1.254`。

**Q3 答案：B。**
中文大意：R1（priority 200＋開 preempt）重開機回來，R2（priority 50、沒開 preempt）目前是 Active，會發生什麼事？
解析：R1 會搶回 Active。`preempt` 只需要設在「想搶回位子的高優先權路由器」上，R2 不需設定。

**答錯引導：** Q1 若選 A，提醒「STP 是數字越小越優先，但 HSRP 剛好相反：priority 與介面 IP 都是越大越優先！」
<!-- /AI-ONLY -->

## 來源

- Cisco Catalyst 9200 IP Configuration Guide — Configuring HSRP（`standby` 指令、priority 預設 100、Hello 3s / Hold 10s、`show standby brief`）：https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9200/software/release/17-18/configuration_guide/ip/b_1718_ip_9200_cg/configuring___hsrp.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 3.5）：https://learningnetwork.cisco.com/s/ccna-exam-topics
