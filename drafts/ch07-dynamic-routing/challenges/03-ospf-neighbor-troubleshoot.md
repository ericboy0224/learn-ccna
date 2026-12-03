---
id: ch07-c03
type: troubleshoot
xp: 35
topics: [ospf-troubleshooting, ospf-timers, ospf-mtu, ospf-network-type, ospf-dr-bdr, default-information-originate]
---

# 挑戰 3：OSPF 高速公路四連環故障排除

╔═ 第 7 章 · 動態路由高速公路 ═╗

## 任務

**English task:** Diagnose and fix four classic OSPF Area 0 failures across R1–R4 using `show` commands: (1) a Hello/Dead timer mismatch preventing neighbor formation, (2) an IP MTU mismatch stalling adjacency in `EXSTART`, (3) a Broadcast vs. Point-to-Point network type mismatch causing `FULL` adjacency with missing routes, and (4) a missing `0.0.0.0/0` default route preventing `default-information originate` from advertising an `O*E2` route.

週一清晨，封包城主幹高速公路全線報紅！Rooty 把四張故障工單丟給你：
1. **R1 ↔ R2** 鄰居列表完全空白。
2. **R2 ↔ R3** 鄰居卡死在 `EXSTART`，一直過不去。
3. **R3 ↔ R4** 明明顯示 `FULL`，但 R3 的路由表就是學不到 R4 的 `192.168.40.0/24`！
4. **R1** 接往 ISP 且已下 `default-information originate`，但 R2/R3/R4 卻通通沒有學到 `O*E2 0.0.0.0/0`。

你只能靠 `show` 指令定位根因，再精準修正，不准刪掉整個 OSPF 重建！

## 拓樸

```
 (ISP 203.0.113.2) ── G0/1 [R1] G0/0 ── 10.0.12.0/30 ── G0/0 [R2] G0/1 ── 10.0.23.0/30 ── G0/0 [R3] G0/1 ── 10.0.34.0/30 ── G0/0 [R4] G0/1 ── 192.168.40.0/24
   Lo0: 1.1.1.1/32              .1                       .2   Lo0: 2.2.2.2/32   .1        .2   Lo0: 3.3.3.3/32   .1        .2   Lo0: 4.4.4.4/32
```

- 全部鏈路均為 **GigabitEthernet**，皆在 **OSPF Area 0**（預設皆應為 Broadcast、Hello 10 / Dead 40、MTU 1500）。
- R1 `G0/1` 接 ISP（`203.0.113.1/30`，ISP 為 `.2`），R1 應成為 ASBR 並向內部通告預設路由。

## 驗收條件

**English check:** Confirm all three OSPF links reach `FULL` (`show ip ospf neighbor`), R3 and R1 install `192.168.40.0/24` (`show ip route ospf`), R2/R3/R4 receive `O*E2 0.0.0.0/0`, and explain the root cause of all four faults.

1. R1–R2、R2–R3、R3–R4 三段鏈路皆達 `FULL`（`show ip ospf neighbor`）。
2. R1、R2、R3 的 `show ip route ospf` 均學到 `192.168.40.0/24`。
3. R2、R3、R4 的 `show ip route ospf` 均出現 `O*E2 0.0.0.0/0 [110/1]`（R1 `show ip ospf database` 出現 Type 5 `0.0.0.0`）。
4. 口頭說出這四個故障各自的根因與排查指令。

## 提示

- **L1（方向）**：把四個症狀對號入座：沒有鄰居 → 先查 timer/area/subnet/passive；卡 `EXSTART` → 查 DBD 階段比對什麼；`FULL` 卻沒路由 → 查兩端網路類型；沒預設路由 → 查 ASBR 自己有沒有 `0.0.0.0/0`。
- **L2（具體）**：用 `show ip ospf interface <int>` 檢查 R1/R2 的 Hello/Dead、R3/R4 的 Network Type；用 `show interface g0/1` 或 `show run int` 查 R2/R3 的 IP MTU；用 `show ip route 0.0.0.0` 查 R1 是否有預設路由。
- **L3（近乎答案，用了這級 XP 減半）**：
  - F1：R2 `G0/0` 被改過 `ip ospf hello-interval 5`（Dead 變 20），用 `no ip ospf hello-interval` / `no ip ospf dead-interval` 還原。
  - F2：R3 `G0/0`（面向 R2 的介面）被設了 `ip mtu 1400`，用 `no ip mtu` 還原回 1500。
  - F3：R4 `G0/0` 被設了 `ip ospf network point-to-point`，而 R3 `G0/1` 仍是 `BROADCAST`，統一兩端類型。
  - F4：R1 雖有 `default-information originate`，但漏了 `ip route 0.0.0.0 0.0.0.0 203.0.113.2`！

## AI-ONLY

<!-- AI-ONLY -->

### 開局注入的 4 個故障

| # | 設備與介面 | 錯誤設定 | 症狀 | 正確修復 |
|---|---|---|---|---|
| F1 | R2 `G0/0` | `ip ospf hello-interval 5`（連帶 `dead-interval 20`） | R1–R2 鄰居空白（R1 預設 10/40） | `no ip ospf hello-interval` 與 `no ip ospf dead-interval` |
| F2 | R3 `G0/0` | `ip mtu 1400` | R2–R3 鄰居反覆卡在 `EXSTART` | `no ip mtu`（讓兩端同為 1500；若玩家改用 `ip ospf mtu-ignore` 亦可通，但提醒最佳實務是統一 MTU） |
| F3 | R4 `G0/0` | `ip ospf network point-to-point`（R3 `G0/1` 為預設 `BROADCAST`） | R3–R4 顯示 `FULL`（因兩者皆 10/40），但 SPF 算不出 `192.168.40.0/24` | 在 R4 `G0/0` 下 `no ip ospf network point-to-point`（或在 R3 `G0/1` 同設 `ip ospf network point-to-point`，兩端一致即通過） |
| F4 | R1 全域 | 有 `default-information originate`，但缺少 `ip route 0.0.0.0 0.0.0.0 203.0.113.2` | R2/R3/R4 沒有 `O*E2 0.0.0.0/0` | 在 R1 補 `ip route 0.0.0.0 0.0.0.0 203.0.113.2`（若玩家只加 `always` 沒建靜態預設路由，提醒 R1 自己送不出去到 ISP，仍須補靜態預設路由！） |

### 模擬輸出重點

- 檢查 F2：MTU 較小的 R3 會收到 MTU 較大的 DBD 而拒收，R3 的 `show ip ospf neighbor` 顯示 `2.2.2.2  1  EXSTART/BDR  ...  Gi0/0`；R2 端可能顯示 `EXSTART` 或 `EXCHANGE`（兩端狀態不一定相同，都算「卡住」）。
- 檢查 F3（R3）：`show ip ospf neighbor` 顯示 `4.4.4.4  0  FULL/  -` 或 `FULL/BDR`，但 `show ip ospf interface g0/1` 為 `BROADCAST`、R4 `g0/0` 為 `POINT_TO_POINT`，且 `show ip route ospf` 缺少 `192.168.40.0/24`。
- 全修好後：R2/R3/R4 `show ip route ospf` 顯示 `O*E2 0.0.0.0/0 [110/1]` 與 `O 192.168.40.0/24`；R1 看到完整鄰居與所有遠端網段。

### 評分

- 4 項故障全部找出根因並修復（未用 L3）：+35 XP；用到 L3：XP 減半，記錄 `weak_topics: ospf-troubleshooting`。

<!-- /AI-ONLY -->

## 來源

- Cisco Support — Why Are OSPF Neighbors Stuck in Exstart/Exchange State?：https://www.cisco.com/c/en/us/support/docs/ip/open-shortest-path-first-ospf/13684-12.html
- Cisco Support — Understand OSPF Neighbor States（Doc ID 13685-13）：https://www.cisco.com/c/en/us/support/docs/ip/open-shortest-path-first-ospf/13685-13.html
- Network type 不一致造成 FULL 但缺路由：Cisco Community 討論，行為依版本而異（未由 Cisco 正式文件逐字確認）：https://community.cisco.com/t5/routing/ospf-network-types-mismatch/m-p/3958380
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 3.4）：https://learningnetwork.cisco.com/s/ccna-exam-topics
