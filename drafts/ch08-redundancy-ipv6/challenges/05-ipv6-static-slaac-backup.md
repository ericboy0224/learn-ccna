---
id: ch08-c05
type: cli-sim
xp: 30
topics: [ipv6-static-route, floating-static, slaac, link-local-next-hop, ipv6-unicast-routing]
---

# 挑戰 5：IPv6 新城的雙線備援（靜態路由 + SLAAC）

## 任務

**English task:** Enable `ipv6 unicast-routing` across R1, R2, and R3 so PC1 and PC2 autoconfigure via SLAAC, configure primary fully specified IPv6 static routes over the direct R1–R3 link, and configure floating static backup routes via R2 using link-local next hops and a higher Administrative Distance.

Rooty 把新城的地圖攤開：「R1 的總部 LAN 和 R3 的分部 LAN 之間，主線是 R1 與 R3 直連的乙太網路。副線繞 R2，用兩條序列線，但那兩條線我們偷懶，只開了 IPv6、沒給全球位址。PC 不准手動設位址，全部走 SLAAC。主線斷了，PC1 與 PC2 還是要能互 ping。」

## 拓樸

```
 PC1 ─ SW ─ R1 g0/1 (2001:db8:0:1::1/64)
              │ g0/0 (2001:db8:0:13::1/64) ─────── g0/0 (2001:db8:0:13::2/64) R3 g0/1 (2001:db8:0:3::1/64) ─ SW ─ PC2
              │ s0/0/0                                                  s0/0/1
              └──────── s0/0/0  R2  s0/0/1 ─────────────────────────────┘
```

- R1 與 R3 的 g0/0、g0/1 已設好全球位址並 `no shutdown`。
- 在 Packet Tracer 中 2911 預設沒有序列埠，需加裝 HWIC-2T 模組並設 `clock rate`；僅用 cli-sim 時可忽略。
- R1 s0/0/0、R2 s0/0/0、R2 s0/0/1、R3 s0/0/1 只下 `ipv6 enable`（只有 link-local）。
- 所有路由器尚未開 `ipv6 unicast-routing`，也沒有任何 IPv6 靜態路由。

## 驗收條件

**English check:** Verify SLAAC addresses and gateways on PC1/PC2, verify primary vs. floating static routes (`show ipv6 route static`, `show running-config | include ipv6 route`), confirm end-to-end `ping` survives R1 `g0/0` shutdown, and explain why link-local next hops require an exit interface.

1. 三台路由器都能轉送 IPv6，且 PC1、PC2 能用 SLAAC 自動取得全球位址與 default gateway（不手設 IPv6）。
2. R1 到 `2001:db8:0:3::/64` 的主路由走 g0/0（next hop `2001:db8:0:13::2`）。
3. R1 另有一條備援路由經 R2（序列線 s0/0/0，next hop 為 R2 的 link-local 位址），**平常不得出現在 `show ipv6 route`**。
4. R2 有到 R1 LAN 與 R3 LAN 的路由；R3 有回程路由（主線與經 R2 的備援都要有）。
5. `ping` PC1 → PC2 成功。
6. 把 R1 的 g0/0 `shutdown` 後，R1 的路由表出現備援路由，ping 依然成功。
7. 說明為什麼備援路由一定要同時寫出介面與 link-local next hop。

## 提示

**L1：** SLAAC 靠 RA；誰負責送 RA？如果 PC 學不到位址，先想路由器少做了哪件全域設定。
**L2：** 備援靠 AD：靜態路由預設 AD 是多少？備援要比它大。link-local next hop 需要什麼額外資訊？
**L3：** 主線：`ipv6 route <R3 LAN> g0/0 <R3 的 g0/0 位址>`。備援：同樣目的地，換成序列介面、R2 的 link-local，最後加一個大於 1 的 AD。R2、R3 也別忘了回程。

## AI-ONLY

<!-- AI-ONLY -->
**參考設定**

R1：
```
ipv6 unicast-routing
interface s0/0/0
 ipv6 address fe80::1 link-local
ipv6 route 2001:db8:0:3::/64 g0/0 2001:db8:0:13::2
ipv6 route 2001:db8:0:3::/64 s0/0/0 fe80::2 5
```
R2：
```
ipv6 unicast-routing
interface s0/0/0
 ipv6 address fe80::2 link-local
interface s0/0/1
 ipv6 address fe80::22 link-local
ipv6 route 2001:db8:0:1::/64 s0/0/0 fe80::1
ipv6 route 2001:db8:0:3::/64 s0/0/1 fe80::3
```
R3：
```
ipv6 unicast-routing
interface s0/0/1
 ipv6 address fe80::3 link-local
ipv6 route 2001:db8:0:1::/64 g0/0 2001:db8:0:13::1
ipv6 route 2001:db8:0:1::/64 s0/0/1 fe80::22 5
```
（`ipv6 address fe80::x link-local` 只是為了讓 next hop 好記；也可以直接用自動產生的 EUI-64 link-local，從 `show ipv6 interface brief` 複製。）

**預期驗證輸出**

R1（平常）：
```
R1# show ipv6 route static
S   2001:DB8:0:3::/64 [1/0]
     via 2001:DB8:0:13::2, GigabitEthernet0/0
R1# show running-config | include ipv6 route
ipv6 route 2001:DB8:0:3::/64 GigabitEthernet0/0 2001:DB8:0:13::2
ipv6 route 2001:DB8:0:3::/64 Serial0/0/0 FE80::2 5
```
R1 的 g0/0 shutdown 後：
```
R1# show ipv6 route static
S   2001:DB8:0:3::/64 [5/0]
     via FE80::2, Serial0/0/0
```
PC：`ipconfig` 顯示 SLAAC 產生的全球位址（EUI-64）與以路由器 link-local 為來源的 default gateway；traceroute 經 R2 那一跳可能逾時或顯示 link-local 位址（R2 只有 link-local），但 ping 成功。

**故障注入清單（玩家做錯時模擬的現象）**

| 注入的錯誤 | 症狀 |
|---|---|
| 沒開 `ipv6 unicast-routing`（R1 或 R3） | PC 的 `ipconfig` 沒有全球位址與 gateway（沒有 RA）；PC 之間 ping 不通 |
| 備援路由只寫 next hop `fe80::2`、沒寫介面 | `%Interface has to be specified for a link-local nexthop`，指令不會進設定 |
| 主線用 `ipv6 route 2001:db8:0:3::/64 g0/0`（Ethernet directly attached） | 指令能輸入、會出現在路由表，但封包送不出去（NDP 對該目的位址解析不了），ping 失敗 |
| 備援 AD 沒給（預設 1） | 兩條 AD 相同，同時出現在路由表，變成 ECMP 而不是備援 |
| R3 沒有回程路由 | PC1 → PC2 的封包過得去，但回不來，ping timeout |
| 主線 shutdown 後備援路由出現了但 ping 仍失敗 | 檢查 R2 是否有兩個方向的路由（R1 LAN 與 R3 LAN），以及 R3 的回程備援 |

**常見錯誤**

- 以為 floating static 要在主路由消失前就出現在 `show ipv6 route`（不會，只會出現在 running-config）。
- 忘記 R2 也要 `ipv6 unicast-routing`，否則 R2 不轉送。
- 以為 IPv6 只要設 R1 就好，沒設 R3 的回程。
- 忘記 IPv6 路由表與 IPv4 分開，用 `show ip route` 查不到。
- 驗收時別接受「懂了」：請玩家說出為什麼 link-local next hop 必須指定介面（link-local 只在單一 link 有意義，路由器無法自行判斷在哪個介面）。

**給玩家的提示限制：** 依 L1/L2/L3 逐級給，不貼參考設定。
<!-- /AI-ONLY -->

## 來源

- Cisco IOS IPv6 Configuration Guide — Implementing Static Routes for IPv6（SLAAC、floating static AD、link-local next hop 必須指定出口介面）：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/ipv6/configuration/15-2mt/ip6-15-2mt-book/ip6-stat-routes.html
- Cisco Support — IPv6 Link-Local Addresses：https://www.cisco.com/c/en/us/support/docs/ip/ip-version-6-ipv6/113328-ipv6-lla.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 1.8, 1.9, 3.3）：https://learningnetwork.cisco.com/s/ccna-exam-topics
