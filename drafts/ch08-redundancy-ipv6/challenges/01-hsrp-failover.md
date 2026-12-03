---
id: ch08-c01
type: cli-sim
xp: 30
topics: [hsrp, fhrp, standby, preempt, show-standby]
---

# 挑戰 1：讓閘道永不下班（HSRP 備援）

## 任務

**English task:** Configure HSRPv2 group 1 on R1 (`priority 200`, `preempt`) and R2 (`priority 50`) sharing virtual IP `10.0.1.254`, update PCs to use the VIP as default gateway, and test failover, recovery preemption, and HSRP version mismatch behavior.

Rooty 把你叫到機房：「商業區的 PC 都指著 R1 當閘道。昨天 R1 被清潔阿姨踢掉電源，全區斷網兩小時。給你兩台路由器 R1 與 R2，用 HSRP 做出一個『不會倒的閘道』。條件：R1 平常當 Active；R1 掛了 R2 自動接手；R1 回來要能把位子搶回去。」

## 拓樸

```
 PC1 ─┐
      ├─ SW1 ─┬─ R1 g0/0 (10.0.1.253/24) ─┐
 PC2 ─┘       │                            ├─ R3 (ISP, Lo0 = 8.8.8.8)
              └─ R2 g0/0 (10.0.1.252/24) ─┘
```

- 子網：`10.0.1.0/24`；兩台 PC 的 default gateway 目前是 `10.0.1.253`（R1）。
- R1、R2 到 R3 的上游已設好，兩台都有路徑到 `8.8.8.8`。
- R1、R2 的 g0/0 已設好 IP 且 `no shutdown`。
- 預計虛擬 IP：`10.0.1.254`。

## 驗收條件

**English check:** Confirm R1 Active (`P`) and R2 Standby with `show standby brief`, verify virtual MAC `0000.0c9f.f001` in the PC ARP table, verify `ping 8.8.8.8` survives R1 shutdown, and verify R1 reclaims Active upon recovery.

1. 使用 **HSRP version 2**，group 號碼自選但兩台要相同（建議 1）。
2. R1 priority **200**，R2 priority **50**；R1 啟用 preempt。
3. `show standby brief`：R1 是 **Active**、有 `P` 標記；R2 是 **Standby**。
4. 把兩台 PC 的 default gateway 改成 `10.0.1.254`，`ping 8.8.8.8` 成功。
5. PC ARP 表中 `10.0.1.254` 對應的 MAC 是 `0000.0c9f.f001`（取決於你選的 group）。
6. 模擬 R1 故障（`shutdown` g0/0 或關機）：R2 變 **Active**，PC 仍能 ping 通。
7. R1 恢復後，R1 搶回 **Active**。
8. 額外：R2 故意先設成 version 1，觀察會發生什麼事，再修好。

## 提示

**L1：** HSRP 是設在「哪裡」？想想連接這個子網的介面。兩台路由器哪些參數一定要一致？
**L2：** 看 `standby ?`。你需要 `version`、`ip`、`priority`、`preempt` 這四種；驗證用 `show standby brief`。
**L3：** R1 的骨架：進入 g0/0 → `standby version 2` → `standby 1 ip ...` → `standby 1 priority ...` → 最後一步是什麼讓它能搶回位子？R2 版本要和誰一致？

## AI-ONLY

<!-- AI-ONLY -->
**參考設定**

R1：
```
interface g0/0
 standby version 2
 standby 1 ip 10.0.1.254
 standby 1 priority 200
 standby 1 preempt
```

R2：
```
interface g0/0
 standby version 2
 standby 1 ip 10.0.1.254
 standby 1 priority 50
```
（R2 不需要 preempt。也可省略 priority 用預設 100，R1 仍會因 200 勝出。）

**預期驗證輸出**

```
R1# show standby brief
                     P indicates configured to preempt.
                     |
Interface   Grp  Pri P State   Active          Standby         Virtual IP
Gi0/0       1    200 P Active  local           10.0.1.252      10.0.1.254

R2# show standby brief
                     P indicates configured to preempt.
                     |
Interface   Grp  Pri P State   Active          Standby         Virtual IP
Gi0/0       1    50    Standby 10.0.1.253      local           10.0.1.254
```

PC 端：`tracert 8.8.8.8` 第一跳為 `10.0.1.253`（Active 的真實 IP，不是 VIP）。

**R1 故障後 R2：**
```
R2# show standby brief
Interface   Grp  Pri P State   Active          Standby         Virtual IP
Gi0/0       1    50    Active  local           unknown         10.0.1.254
```
tracert 第一跳變成 `10.0.1.252`。R1 恢復後，R1 `show standby brief` 回到 Active；tracert 第一跳回到 `10.0.1.253`。

**故障注入清單與錯誤現象**

| 故障 | 症狀 |
|---|---|
| R2 還在 version 1，R1 是 version 2 | 兩台無法協商，`show standby brief` 兩台都顯示 `Active`、Standby 欄位為 `unknown`；console 出現類似 `%IP-4-DUPADDR: Duplicate address 10.0.1.254 on GigabitEthernet0/0, sourced by ...` |
| Group 號碼不同（R1 用 1，R2 用 2） | 同樣兩台都 Active（各自為政），VIP 重複 |
| VIP 兩台不一致 | 兩台都 Active，或 Standby 欄位為 unknown |
| R1 沒設 preempt | R1 回來後只會變 Standby，不會搶回 Active |
| PC 的 gateway 仍是 `10.0.1.253` | R1 掛掉後 PC 仍斷網（沒有用到 VIP） |

**常見錯誤**

- 把 `standby` 指令下在 global config 而非介面。
- 以為 priority 越小越優先（相反，HSRP 越大越優先）。
- 以為 R2 也要設 preempt 才能讓 R1 搶回（不需要）。
- 驗收時別接受「懂了」：請玩家說明為什麼 tracert 第一跳不是 VIP。

**給玩家的提示限制：** 玩家要求提示時，依 L1/L2/L3 逐級給，不要直接貼參考設定。
<!-- /AI-ONLY -->
