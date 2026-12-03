---
id: ch08-c06
type: pt-lab
xp: 40
topics: [hsrp, ipv6, dual-stack, eui-64, slaac, ipv6-static-route, floating-static, packet-tracer]
---

# 挑戰 06：Packet Tracer 實機演練 — HSRP 備援與 IPv6 Dual-Stack 新城

```
╔═ 第 8 章 · 備援與 IPv6 新城 ═╗
```

**English task:** Build a dual-stack topology in Cisco Packet Tracer (three 2911 routers, one 2960 switch, one PC, one Server-PT). Configure HSRPv2 for the IPv4 default gateway, IPv6 EUI-64 and SLAAC, and primary/floating static routes for both IPv4 and IPv6, then prove that traffic survives the failure of R1.

## 目標

Rooty 打開 Packet Tracer 遞給你一張雙協定施工圖：「新城不能只會紙上談兵。拉出三台 Cisco 2911，把 **IPv4 HSRPv2 主備切換** 與 **IPv6 Dual-Stack（EUI-64 + SLAAC + 靜態／浮動備援路由）** 一次做出來，並親眼驗證 R1 掛掉網路還活著！」

## 拓樸

```
                           ┌── G0/0 [R1: 2911] G0/1 ══ 10.10.13.0/30 & 2001:db8:13::/64 ══ G0/0 ┐
 [PC1] ── [SW1: 2960] ─────┤                                                                     ├── [R3: 2911] G0/2 ── [SRV1: Server-PT]
  IPv4 GW: 10.10.1.254     └── G0/0 [R2: 2911] G0/1 ══ 10.10.23.0/30 & 2001:db8:23::/64 ══ G0/1 ┘
  IPv6: Auto Config (SLAAC)
```

- 設備：3 × 2911 Router、1 × 2960 Switch、1 × PC-PT、1 × Server-PT。
- 線材：PC1、R1 G0/0、R2 G0/0 接 SW1 用 **Copper Straight-Through（直通線）**；路由器對路由器（R1–R3、R2–R3）與 R3 G0/2 對 SRV1 用 **Copper Cross-Over（交叉線）**。PC1 與 SRV1 接 `Fa0`。
- SW1 不需設定，保持預設即可。

| 設備 | 介面 | IPv4 位址 | IPv6 位址 | 備註 |
|---|---|---|---|---|
| R1 | G0/0 | `10.10.1.253/24` | `2001:db8:1::/64` 用 EUI-64 | HSRPv2 group 10、VIP `10.10.1.254`、priority 200、preempt |
| R1 | G0/1 | `10.10.13.1/30` | `2001:db8:13::1/64` | 連 R3 主線 |
| R2 | G0/0 | `10.10.1.252/24` | `2001:db8:1::2/64` | HSRPv2 group 10、VIP `10.10.1.254`、priority 預設 100 |
| R2 | G0/1 | `10.10.23.1/30` | `2001:db8:23::1/64` | 連 R3 備線 |
| R3 | G0/0 | `10.10.13.2/30` | `2001:db8:13::2/64` | 連 R1 |
| R3 | G0/1 | `10.10.23.2/30` | `2001:db8:23::2/64` | 連 R2 |
| R3 | G0/2 | `198.51.100.1/24` | `2001:db8:99::1/64` | 伺服器區閘道 |
| PC1 | Fa0 | `10.10.1.10/24`，GW `10.10.1.254` | **Auto Config（SLAAC）** | IPv6 前綴由 RA 取得 |
| SRV1 | Fa0 | `198.51.100.10/24`，GW `198.51.100.1` | `2001:db8:99::10/64`，GW `2001:db8:99::1` | 目標伺服器 |

> 注意：Packet Tracer 需要 7.2.1 以上版本才支援 `standby version 2`。若你的版本沒有這個指令，改用預設的 HSRP version 1，驗收時虛擬 MAC 改為 `0000.0c07.ac0a`（見 AI-ONLY）。

## 步驟

只給目標，指令請自己想；每一步做完用括號中的指令驗證。

1. **Dual-stack 基礎：** 依表格設定三台路由器的所有 IPv4／IPv6 位址、開啟介面，並讓三台路由器都能轉送 IPv6；R1 的 G0/0 必須用 EUI-64 產生 IPv6 位址。（驗證：`show ip interface brief`、`show ipv6 interface brief`，每個介面 `up/up`）
2. **IPv4 路由：** 讓 PC1 能 ping 到 SRV1，並且 R3 回程到 `10.10.1.0/24` 平常走 R1、R1 故障時改走 R2（浮動靜態路由，AD 要比主路由大）。（驗證：`show ip route`、`ping 198.51.100.10`）
3. **HSRPv2：** 在 R1／R2 的 LAN 介面做出 group 10，VIP `10.10.1.254`；R1 平常當 Active 且能在恢復後搶回。（驗證：`show standby brief`、`show standby`）
4. **IPv6 路由：** 讓 R1、R2 都能到 `2001:db8:99::/64`，R3 回程到 `2001:db8:1::/64` 平常走 R1、備援走 R2。（驗證：`show ipv6 route`、`show running-config | include ipv6 route`）
5. **SLAAC：** 讓 PC1 的 IPv6 取得 Auto Config 位址。（驗證：PC1 Desktop > IP Configuration，確認取得 `2001:db8:1:` 開頭位址與 `FE80::` 閘道）
6. **端到端：** PC1 `ping 198.51.100.10`、`ping 2001:db8:99::10`，並用 `tracert 198.51.100.10` 記錄第一跳。
7. **故障測試：** 模擬「R1 整台停電」（關閉 R1 電源，或同時 shutdown R1 的 G0/0 與 G0/1），觀察 R2 的 `show standby brief` 與 PC1 的 `tracert`；再恢復 R1，確認 R1 搶回 Active。

## 驗收條件

請在 Packet Tracer 完成後，把以下輸出貼回對話：

1. R1 `show standby brief`：`Grp 10`、`Pri 200`、`P`、`State Active`、`Standby 10.10.1.252`、`Virtual IP 10.10.1.254`；R2 `show standby brief`：`Pri 100`、`State Standby`、`Active 10.10.1.253`。
2. R1 `show standby`：`(version 2)` 與虛擬 MAC `0000.0c9f.f00a`（group 10 = `0x00a`）。
3. PC1 `arp -a`：`10.10.1.254` 對應 `0000.0c9f.f00a`；`tracert 198.51.100.10` 第一跳為 `10.10.1.253`。
4. R1 故障後：R2 `show standby brief` 顯示 `Active`，PC1 `tracert 198.51.100.10` 第一跳變 `10.10.1.252`，`ping 198.51.100.10` 仍成功。
5. R1 恢復後：R1 的 `show standby brief` 回到 `Active`（`preempt` 生效）。
6. R1 `show ipv6 interface brief`：G0/0 的全球位址以 `2001:DB8:1:0:` 開頭、含 `FF:FE`，且後 64 bit 與同介面 `FE80::` 位址相同；PC1 取得 `2001:db8:1:` 開頭位址；`ping 2001:db8:99::10` 成功。

**English check:** Verify HSRPv2 Active/Standby with `show standby brief`, virtual MAC `0000.0c9f.f00a` in PC1's ARP table, failover and preemption with `tracert 198.51.100.10`, the EUI-64 address on R1 G0/0, the SLAAC address on PC1, and end-to-end `ping 2001:db8:99::10`.

## 提示

**L1（方向）**
- 兩台路由器的 HSRP：哪些參數必須一致？哪一台需要 `preempt`？
- 模擬 R1 停電時，只關 G0/0 不夠：R3 的主靜態路由仍指向 R1，回程會被黑洞。想想要怎麼讓 R3 的主路由消失。
- PC1 沒拿到 IPv6 位址，先查路由器少了哪個全域指令。

**L2（具體）**
- group 10 的 HSRPv2 虛擬 MAC：`0000.0c9f.f` + `00a`。
- 浮動靜態路由是在指令最後多加一個 AD 數字（預設靜態 AD 為 1）。
- 檢查指令：`show standby brief`、`show standby`、`show ipv6 interface brief`、`show ipv6 route`、`show ipv6 neighbors`。

**L3（近乎答案，用了這級 XP 減半）**
- R1 G0/0 要有：`standby version 2`、`standby 10 ip 10.10.1.254`、`standby 10 priority 200`、`standby 10 preempt`、`ipv6 address 2001:db8:1::/64 eui-64`。
- R3 回程：`ip route 10.10.1.0 255.255.255.0 10.10.13.1` 加上同目的地經 `10.10.23.1`、AD `5` 的路由；IPv6 同理。

## AI-ONLY

<!-- AI-ONLY -->

**評分：** 6 項驗收全過且未用 L3 → +40 XP；用到 L3 → +20 XP，並依卡關主題記錄 `weak_topics`（`hsrp`、`eui-64`、`slaac`、`ipv6-static-route`）。玩家不能口頭宣稱完成，必須貼輸出。

**完整參考設定**

R1：
```
ipv6 unicast-routing
interface g0/0
 ip address 10.10.1.253 255.255.255.0
 ipv6 address 2001:db8:1::/64 eui-64
 standby version 2
 standby 10 ip 10.10.1.254
 standby 10 priority 200
 standby 10 preempt
 no shutdown
interface g0/1
 ip address 10.10.13.1 255.255.255.252
 ipv6 address 2001:db8:13::1/64
 no shutdown
ip route 198.51.100.0 255.255.255.0 10.10.13.2
ipv6 route 2001:db8:99::/64 2001:db8:13::2
```
R2：
```
ipv6 unicast-routing
interface g0/0
 ip address 10.10.1.252 255.255.255.0
 ipv6 address 2001:db8:1::2/64
 standby version 2
 standby 10 ip 10.10.1.254
 no shutdown
interface g0/1
 ip address 10.10.23.1 255.255.255.252
 ipv6 address 2001:db8:23::1/64
 no shutdown
ip route 198.51.100.0 255.255.255.0 10.10.23.2
ipv6 route 2001:db8:99::/64 2001:db8:23::2
```
R3：
```
ipv6 unicast-routing
interface g0/0
 ip address 10.10.13.2 255.255.255.252
 ipv6 address 2001:db8:13::2/64
 no shutdown
interface g0/1
 ip address 10.10.23.2 255.255.255.252
 ipv6 address 2001:db8:23::2/64
 no shutdown
interface g0/2
 ip address 198.51.100.1 255.255.255.0
 ipv6 address 2001:db8:99::1/64
 no shutdown
ip route 10.10.1.0 255.255.255.0 10.10.13.1
ip route 10.10.1.0 255.255.255.0 10.10.23.1 5
ipv6 route 2001:db8:1::/64 2001:db8:13::1
ipv6 route 2001:db8:1::/64 2001:db8:23::1 5
```
（R2 的 G0/0 手動設 `2001:db8:1::2/64`，是為了讓 R3 的 IPv6 浮動備援能真正送達 LAN；R1、R2 都會對該 LAN 發 RA，PC1 可能學到兩個 IPv6 預設閘道，這是預期現象，本關不驗收 IPv6 閘道切換。）

**預期輸出（Packet Tracer 介面名稱可能顯示為 Gig0/0）**

```
R1# show standby brief
Interface   Grp  Pri P State   Active          Standby         Virtual IP
Gi0/0       10   200 P Active  local           10.10.1.252     10.10.1.254

R2# show standby brief
Interface   Grp  Pri P State   Active          Standby         Virtual IP
Gi0/0       10   100   Standby 10.10.1.253     local           10.10.1.254
```
`show standby` 應含 `Active virtual MAC address is 0000.0c9f.f00a`。PC1 `tracert 198.51.100.10`：第 1 跳 `10.10.1.253`、第 2 跳 `10.10.13.2`、第 3 跳 `198.51.100.10`。R1 停電後：第 1 跳 `10.10.1.252`、第 2 跳 `10.10.23.2`。

```
R1# show ipv6 interface brief
GigabitEthernet0/0     [up/up]
    FE80::<EUI-64>
    2001:DB8:1:0:<同一個 EUI-64 interface ID>
```
（`<EUI-64>` 取決於 PT 分配的 MAC，驗收看「含 FF:FE 且與 FE80 後 64 bit 相同」。）

R1 停電後 R3：
```
R3# show ip route static
S    10.10.1.0/24 [5/0] via 10.10.23.1
```

**若 PT 版本不支援 `standby version 2`：** 兩台都拿掉該行，使用 HSRP v1，group 10 虛擬 MAC 為 `0000.0c07.ac0a`；其餘驗收不變。

**常見錯誤與診斷**

| 症狀 | 可能原因／診斷方向 |
|---|---|
| 兩台 `show standby brief` 都顯示 Active | 版本不一致（只有一台下 `standby version 2`）、group 號碼或 VIP 不同 |
| R1 恢復後沒搶回 Active | R1 漏了 `standby 10 preempt` |
| 只 shutdown R1 G0/0，PC1 仍 ping 不到 SRV1 | R3 的主路由仍指向 R1（R1 的 G0/1 還活著），形成回程黑洞；需關 R1 電源或同時 shutdown G0/1 |
| PC1 沒有 IPv6 位址 | R1 沒開 `ipv6 unicast-routing`、R1 G0/0 沒有 IPv6 位址或介面未 `no shutdown` |
| `ping 2001:db8:99::10` 不通 | R3 缺回程 `ipv6 route 2001:db8:1::/64 ...`，或 SRV1 的 IPv6 位址／閘道填錯 |
| 介面 `up/down` | 線材接錯埠或兩端未 `no shutdown` |

**IPv6 HSRP 補充：** HSRPv2 也支援 IPv6（`standby <grp> ipv6 autoconfig`），但 Packet Tracer 對 IPv6 HSRP 的支援未驗證，本關不使用。

<!-- /AI-ONLY -->

## 來源

- Packet Tracer HSRP 指令（含 `standby version <1-2>`、`preempt`，需 PT 7.2.1 以上）：https://packettracernetwork.com/tutorials/hsrp-configuration-new.html
- Cisco IOS XE FHRP Configuration Guide — HSRP version 2（group 範圍與虛擬 MAC）：https://www.cisco.com/en/US/docs/ios-xml/ios/ipapp_fhrp/configuration/15-0s/fhp-hsrp.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 1.8, 1.9, 3.3, 3.5）：https://learningnetwork.cisco.com/s/ccna-exam-topics
