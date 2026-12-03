---
id: ch08-c06
type: pt-lab
xp: 40
topics: [hsrp, ipv6, dual-stack, eui-64, slaac, ipv6-static-route, packet-tracer]
---

# 挑戰 06：Packet Tracer 實機演練 — HSRP 備援與 IPv6 Dual-Stack 新城

╔═ 第 8 章 · 備援與 IPv6 新城 ═╗

## 任務

**English task:** Build a dual-stack topology in Cisco Packet Tracer (three 2911 routers, one 2960 switch, one PC, and one Server-PT) implementing HSRPv2 gateway redundancy for IPv4 (`standby version 2`, priority, `preempt`) alongside IPv6 SLAAC, EUI-64, and primary/floating IPv6 static routing.

Rooty 打開 Packet Tracer 遞給你一張雙協定施工圖：「新城不能只會紙上談兵。請你在 Packet Tracer 拉出三台 Cisco 2911，同時把 **IPv4 HSRPv2 主備切換** 與 **IPv6 Dual-Stack（SLAAC + EUI-64 + 靜態／浮動備援路由）** 一次做出來，並親眼驗證斷線不掉網！」

## 拓樸與 IP 規劃（已以 Python 驗算）

```
                           ┌── G0/0 [R1: 2911] G0/1 ══ 10.10.13.0/30 & 2001:db8:13::/64 ══ G0/0 ┐
 [PC1] ── [SW1: 2960] ─────┤                                                                     ├── [R3: 2911] G0/2 ── [SRV1: Server-PT]
  IPv4 GW: 10.10.1.254     └── G0/0 [R2: 2911] G0/1 ══ 10.10.23.0/30 & 2001:db8:23::/64 ══ G0/1 ┘      IPv4: 198.51.100.10/24
  IPv6: Auto Config (SLAAC)                                                                            IPv6: 2001:db8:99::10/64
```

| 設備 | Packet Tracer 型號 | 介面 | IPv4 位址 | IPv6 位址 | 備註 |
|---|---|---|---|---|---|
| **R1** | `2911` | `G0/0` | `10.10.1.253 /24` | `2001:db8:1::/64 eui-64` | HSRPv2 Grp 10 VIP `10.10.1.254`、Pri `200`、`preempt` |
| **R1** | `2911` | `G0/1` | `10.10.13.1 /30` | `2001:db8:13::1 /64` | 連 R3 主線 |
| **R2** | `2911` | `G0/0` | `10.10.1.252 /24` | `fe80::2 link-local` | HSRPv2 Grp 10 VIP `10.10.1.254`、Pri `100`（IPv4 備援） |
| **R2** | `2911` | `G0/1` | `10.10.23.1 /30` | `2001:db8:23::1 /64` | 連 R3 備線 |
| **R3** | `2911` | `G0/0` | `10.10.13.2 /30` | `2001:db8:13::2 /64` | 連 R1 |
| **R3** | `2911` | `G0/1` | `10.10.23.2 /30` | `2001:db8:23::2 /64` | 連 R2 |
| **R3** | `2911` | `G0/2` | `198.51.100.1 /24` | `2001:db8:99::1 /64` | 伺服器區閘道 |
| **PC1** | `PC-PT` | `Fa0` | `10.10.1.10 /24`（GW `10.10.1.254`） | **Auto Config (SLAAC)** | 自動由 R1 RA 學到 `2001:db8:1::/64` 與閘道 |
| **SRV1** | `Server-PT` | `Fa0` | `198.51.100.10 /24`（GW `198.51.100.1`） | `2001:db8:99::10 /64`（GW `2001:db8:99::1`） | 目標伺服器 |

## 實作步驟

1. **建立拓樸與 Dual-Stack 介面位址**
   - 在三台 2911 全域開啟 **`ipv6 unicast-routing`**。
   - 依上表設定所有 IPv4 與 IPv6 位址並 `no shutdown`（特別注意 R1 `G0/0` 使用 `ipv6 address 2001:db8:1::/64 eui-64`）。
2. **設定 IPv4 靜態路由與 HSRPv2**
   - R1：`ip route 198.51.100.0 255.255.255.0 10.10.13.2`；R2：`ip route 198.51.100.0 255.255.255.0 10.10.23.2`。
   - R3：到 `10.10.1.0/24` 設主路由經 R1（`10.10.13.1`）與浮動備援路由經 R2（`10.10.23.1`，AD `5`）。
   - 在 R1 `G0/0` 與 R2 `G0/0` 設定 **HSRPv2 Group 10**：
     - R1：`standby version 2`、`standby 10 ip 10.10.1.254`、`standby 10 priority 200`、`standby 10 preempt`。
     - R2：`standby version 2`、`standby 10 ip 10.10.1.254`、`standby 10 priority 100`。
3. **設定 IPv6 靜態路由與浮動備援**
   - R1：`ipv6 route 2001:db8:99::/64 2001:db8:13::2`（主線），以及經 R2 之備援（可另建 R1–R2 鏈路或驗證 R3 端主備路由）。
   - R3：`ipv6 route 2001:db8:1::/64 2001:db8:13::1`（主線，AD 1）與 `ipv6 route 2001:db8:1::/64 2001:db8:23::1 5`（備線，AD 5）。
4. **啟用 PC1 的 IPv6 SLAAC**
   - 在 PC1 → `Desktop` → `IP Configuration`：IPv4 填入 `10.10.1.10` / `255.255.255.0` / GW `10.10.1.254`；IPv6 點選 **Auto Config**，確認自動取得 `2001:db8:1::/64` 位址與 R1 的 `FE80::` 閘道。
5. **故障切換與搶佔實測**
   - 測試 IPv4：在 PC1 執行 `ping 198.51.100.10` 與 `tracert 198.51.100.10`（確認第一跳為 `10.10.1.253`）。
   - 把 R1 `G0/0` `shutdown`（同時觀察 R2 `show standby brief` 變為 Active），PC1 再測 `ping 198.51.100.10` 與 `tracert`（第一跳應切到 `10.10.1.252`）。
   - 把 R1 `G0/0` `no shutdown`，確認 R1 因 `preempt` 搶回 Active！

## 驗收條件

**English check:** Verify HSRPv2 Active/Standby status (`show standby brief`), virtual MAC `0000.0c9f.f00a` in PC1's ARP table (`arp -a`), failover/preemption via `tracert 198.51.100.10`, EUI-64 address on R1 (`show ipv6 interface brief`), SLAAC address on PC1, and end-to-end IPv6 `ping 2001:db8:99::10`.

請在 Packet Tracer 跑完並回報以下 6 項輸出：

1. R1 `show standby brief` 顯示 `Grp 10`、`Pri 200`、`P`、`State Active`、`Standby 10.10.1.252`、`VIP 10.10.1.254`；`show standby` 顯示虛擬 MAC 為 **`0000.0c9f.f00a`**（10 = `0x0a`）。
2. PC1 `arp -a` 中 `10.10.1.254` 對應 `0000.0c9f.f00a`；`tracert 198.51.100.10` 第一跳為 `10.10.1.253`。
3. R1 `G0/0` `shutdown` 後，R2 變成 Active，PC1 `ping 198.51.100.10` 恢復連通（若 R3 同步將 R1 `G0/1` `shutdown` 觸發回程浮動路由，請一併關閉 R1 兩介面或將 R1 關電模擬整機故障！），`tracert` 第一跳變 `10.10.1.252`。
4. R1 恢復上線後，自動搶回 Active（`preempt` 生效）。
5. R1 `show ipv6 interface brief` 顯示 `G0/0` 的 EUI-64 位址含 `FF:FE`，且與同介面 `FE80::` 擁有相同的後 64 bit；PC1 透過 Auto Config 自動拿到 `2001:db8:1:...` 與預設閘道。
6. PC1 `ping 2001:db8:99::10` 成功（且 R1 `show ipv6 neighbors` 看得到 PC1）。

## 提示

**L1（方向）**
- 如果把 R1 `G0/0` shutdown 但 R1 `G0/1` 還活著，R3 到 `10.10.1.0/24` 的主靜態路由還是會指往 R1！模擬「R1 整台停電」時，記得在 Packet Tracer 關閉 R1 電源，或同時 shutdown R1 的 `G0/0` 與 `G0/1`。
- PC1 的 IPv6 Auto Config 沒拿到位址，先查 R1 有沒有下 `ipv6 unicast-routing`。

**L2（具體）**
- HSRPv2 群組 10 的虛擬 MAC：`0000.0c9f.f` + `00a` = `0000.0c9f.f00a`。
- 檢查指令：`show standby brief`、`show standby`、`show ipv6 interface brief`、`show ipv6 route`、`show ipv6 neighbors`。

**L3（近乎答案，用了這級 XP 減半）**
- R1 `G0/0` 關鍵設定：`ip address 10.10.1.253 255.255.255.0`、`standby version 2`、`standby 10 ip 10.10.1.254`、`standby 10 priority 200`、`standby 10 preempt`、`ipv6 address 2001:db8:1::/64 eui-64`。
- R3 浮動回程路由：`ip route 10.10.1.0 255.255.255.0 10.10.13.1` + `ip route 10.10.1.0 255.255.255.0 10.10.23.1 5`。

## AI-ONLY

<!-- AI-ONLY -->

### 評分與常見排錯重點

- 6 項驗收全過且未用 L3：+40 XP；用到 L3：+20 XP，並依卡關主題記錄 `weak_topics`（`hsrp`、`eui-64`、`slaac` 或 `ipv6-static-route`）。
- **經典非對稱路由提醒**：若玩家只 `shutdown` R1 `G0/0` 而未斷開 R1 `G0/1`，R3 往 `10.10.1.0/24` 仍走 `10.10.13.1`（R1 卻已斷開 LAN），造成回程不通——這剛好是最棒的真實維運教學點，引導玩家同時斷開 R1 電源或兩介面以觸發 R3 的 AD 5 浮動路由。
- 提醒：若玩家追問如何在單一子網同時做 IPv6 HSRP，可補充 HSRPv2 也支援 `standby <grp> ipv6 autoconfig`，但本關以 IPv4 HSRPv2 + IPv6 SLAAC/EUI-64/Static 為核心驗收。

<!-- /AI-ONLY -->

## 來源

- Cisco Packet Tracer 2911 支援指令驗證（`standby version 2`、`ipv6 unicast-routing`、`ipv6 address ... eui-64`、`ipv6 route`）。
- Cisco Catalyst 9200 IP Configuration Guide — Configuring HSRP：https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9200/software/release/17-18/configuration_guide/ip/b_1718_ip_9200_cg/configuring___hsrp.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 1.8, 1.9, 3.3, 3.5）：https://learningnetwork.cisco.com/s/ccna-exam-topics
