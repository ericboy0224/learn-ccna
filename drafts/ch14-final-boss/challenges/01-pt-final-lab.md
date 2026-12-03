---
id: ch14-c01
title: 在 Packet Tracer 整合總演練：VLAN、OSPF、DHCP、ACL、PAT 一次上線
type: pt-lab
xp: 40
topics: [vlan, router-on-a-stick, ospf, dhcp, extended-acl, pat, packet-tracer]
---

# 挑戰 01：Packet Tracer 整合總演練

╔═ 第 14 章 · 最終 Boss 與模擬考 ═╗

## 目標

Rooty 在機房白板上畫了一張新分公司的草圖：「總部有兩個部門，分部有資料中心，還要上外網。**十三章學的東西，今天一張圖全用上。**」你要在 Cisco Packet Tracer 把 VLAN、Router-on-a-Stick、OSPF、DHCP、ACL 與 PAT 全部整合起來：Sales（VLAN 10）能存取資料中心，Eng（VLAN 20）不能存取資料中心，兩個部門都能上外網。

**English task:** Build a campus-to-datacenter network in Cisco Packet Tracer: configure VLANs 10, 20 and 99 on a 2960 switch with an 802.1Q trunk (native VLAN 99) to R1; router-on-a-stick on R1; DHCP pools on R1 for VLAN 10 and VLAN 20; OSPF area 0 between R1 and R2 with R1 originating a default route; an extended ACL that blocks VLAN 20 from the data center subnet; and interface-based PAT on R1 toward the ISP.

## 拓樸

設備（Packet Tracer 內建）：3 台 **2911** Router（`R1`、`R2`、`ISP`）、1 台 **2960-24TT** Switch（`SW1`）、2 台 **PC-PT**（`PC1`、`PC2`）、2 台 **Server-PT**（`DC-SRV`、`EXT-WEB`）。

```
 [PC1 DHCP]─Fa0/1┐                                         R1 G0/2                    ISP G0/1
 (VLAN 10)       │                                    ┌── 203.0.113.0/30 ──[ISP 2911]──── [EXT-WEB]
                 ├─[SW1 2960]─Gi0/1──G0/0─[R1 2911]──┤                                 198.51.100.100/24
 [PC2 DHCP]─Fa0/2┘  Vlan99 .194         (trunk, subifs)│ G0/1 .1
 (VLAN 20)                                              └── 10.0.12.0/30 ──G0/0 .2─[R2 2911]─G0/1─[DC-SRV]
                                                                                     10.20.0.1       10.20.0.10/24
```

### IP 規劃表（已以 `python3 -I`（`ipaddress`）驗算：無重疊、位址皆落在可用範圍）

| 設備 | PT 型號 | 介面 | IP / mask | 備註 |
|---|---|---|---|---|
| **R1** | 2911 | `G0/0` | 無 IP | 連 SW1 trunk；子介面如下 |
| R1 | 2911 | `G0/0.10` | `10.10.0.1 /25`（`255.255.255.128`） | VLAN 10 Sales gateway |
| R1 | 2911 | `G0/0.20` | `10.10.0.129 /26`（`255.255.255.192`） | VLAN 20 Eng gateway |
| R1 | 2911 | `G0/0.99` | `10.10.0.193 /28`（`255.255.255.240`） | VLAN 99 mgmt gateway，native VLAN |
| R1 | 2911 | `G0/1` | `10.0.12.1 /30` | 往 R2 |
| R1 | 2911 | `G0/2` | `203.0.113.1 /30` | 往 ISP，PAT outside |
| **R2** | 2911 | `G0/0` | `10.0.12.2 /30` | 往 R1 |
| R2 | 2911 | `G0/1` | `10.20.0.1 /24` | 資料中心 gateway |
| **ISP** | 2911 | `G0/0` | `203.0.113.2 /30` | 往 R1 |
| ISP | 2911 | `G0/1` | `198.51.100.1 /24` | 外網伺服器 gateway |
| **SW1** | 2960-24TT | `Vlan99` | `10.10.0.194 /28` | 管理 SVI；`ip default-gateway 10.10.0.193` |
| **PC1** | PC-PT | `FastEthernet0` | DHCP（預期 `10.10.0.11`） | 接 `Fa0/1`，VLAN 10 |
| **PC2** | PC-PT | `FastEthernet0` | DHCP（預期 `10.10.0.139`） | 接 `Fa0/2`，VLAN 20 |
| **DC-SRV** | Server-PT | `FastEthernet0` | `10.20.0.10 /24`，GW `10.20.0.1` | 開啟 HTTP |
| **EXT-WEB** | Server-PT | `FastEthernet0` | `198.51.100.100 /24`，GW `198.51.100.1` | 開啟 HTTP |

DHCP 保留：VLAN 10 排除 `10.10.0.1`–`10.10.0.10`（可發 116 個）；VLAN 20 排除 `10.10.0.129`–`10.10.0.138`（可發 52 個）。

### 線材

| 連線 | 線材（Packet Tracer Connections） |
|---|---|
| PC1 Fa0 ─ SW1 Fa0/1 | Copper Straight-Through（直通） |
| PC2 Fa0 ─ SW1 Fa0/2 | Copper Straight-Through（直通） |
| SW1 Gi0/1 ─ R1 G0/0 | Copper Straight-Through（直通；交換器對路由器） |
| R1 G0/1 ─ R2 G0/0 | Copper Cross-Over（交叉；路由器對路由器） |
| R1 G0/2 ─ ISP G0/0 | Copper Cross-Over（交叉） |
| R2 G0/1 ─ DC-SRV Fa0 | Copper Cross-Over（交叉；路由器對伺服器） |
| ISP G0/1 ─ EXT-WEB Fa0 | Copper Cross-Over（交叉） |

> 用 PT 的 Desktop → Terminal 管理設備，不需要拉 Console 線。**ISP 刻意不設通往私有網段的路由**（Internet 不會有私有位址的路由），所以只有 PAT 成功，外網才通。

## 步驟

只給目標，指令自己想（卡住再用提示）。每步完成後立刻用括號內指令驗證。

1. **Layer 1 與介面**：依表拉線，設好所有介面 IP 與 `no shutdown`（`G0/0` 本身不設 IP）。（驗證：每台 `show ip interface brief`；R1 `ping 10.0.12.2`、`ping 203.0.113.2`）
2. **VLAN 與 trunk**：SW1 建立 VLAN 10、20、99（名稱自訂），兩台 PC 的 port 放進對應 VLAN；SW1 往 R1 的 port 設成 trunk，native VLAN 為 99，只允許 VLAN 10、20、99。SW1 設管理 SVI 與預設閘道。（驗證：SW1 `show vlan brief`、`show interfaces trunk`）
3. **Router-on-a-Stick**：R1 以三個子介面作為三個 VLAN 的 gateway，VLAN 99 的子介面必須是 native。（驗證：R1 `show ip interface brief`；SW1 `ping 10.10.0.193`）
4. **OSPF**：R1、R2 都在 area 0，router-id 自訂（`1.1.1.1`／`2.2.2.2`）；對使用者 LAN 與資料中心 LAN 不送 hello（passive）；R1 對 R2 通告預設路由，R1 本身有往 ISP 的預設路由。（驗證：`show ip ospf neighbor`；R2 `show ip route ospf`）
5. **DHCP**：R1 為 VLAN 10 與 VLAN 20 各建一個 pool，並排除前述保留位址；兩台 PC 切到 DHCP。（驗證：PC `ipconfig /all`；R1 `show ip dhcp binding`）
6. **PAT**：標好 inside／outside，翻譯 `10.10.0.0/24` 與 `10.20.0.0/24` 的來源，借用 R1 `G0/2` 的位址。（驗證：PC1 `ping 198.51.100.100`；R1 `show ip nat translations`）
7. **ACL**：政策是 VLAN 20 的主機不能存取 `10.20.0.0/24`，其他流量一律放行（包含 VLAN 20 要拿 DHCP 與上外網）。選擇放置的介面與方向，要符合 extended ACL 的最佳實務。（驗證：PC1 `ping 10.20.0.10` 成功；PC2 `ping 10.20.0.10` 失敗；PC2 `ping 198.51.100.100` 成功；R1 `show access-lists`）

## 驗收條件

**English check:** Paste the outputs listed below. Each output must contain the key lines described.

請貼回以下 8 項輸出：

1. **R1 `show ip interface brief`**：`GigabitEthernet0/0.10  10.10.0.1`、`GigabitEthernet0/0.20  10.10.0.129`、`GigabitEthernet0/0.99  10.10.0.193`、`GigabitEthernet0/1  10.0.12.1`、`GigabitEthernet0/2  203.0.113.1` 全部 `up up`。
2. **SW1 `show interfaces trunk`**：`Gi0/1` 為 `trunking`、`Native vlan` 為 `99`，allowed 清單為 `10,20,99`。
3. **SW1 `show vlan brief`**：VLAN 10 含 `Fa0/1`、VLAN 20 含 `Fa0/2`、VLAN 99 存在；SW1 `ping 10.20.0.10` 成功（驗證管理 SVI 與全網路由）。
4. **R1 `show ip ospf neighbor`**：出現 neighbor ID `2.2.2.2`、狀態 `FULL/DR`（Ethernet 預設為 broadcast network，R2 的 router-id 較大而當選 DR；若有手動設 point-to-point 才會顯示 `FULL/-`；重點是 `FULL`）。
5. **R2 `show ip route ospf`**：有 `O 10.10.0.0/25 [110/2] via 10.0.12.1`、`O 10.10.0.128/26 [110/2] via 10.0.12.1`、`O 10.10.0.192/28 [110/2] via 10.0.12.1`，以及 `O*E2 0.0.0.0/0 [110/1] via 10.0.12.1`。
6. **R1 `show ip dhcp binding`**：PC1 取得 `10.10.0.11`、PC2 取得 `10.10.0.139`；PC `ipconfig /all` 顯示對應 gateway。
7. **PAT**：PC1 `ping 198.51.100.100` 成功；R1 `show ip nat translations` 的 Inside global 為 `203.0.113.1:<id>`、Inside local 為 `10.10.0.11:<id>`。
8. **ACL**：PC1 `ping 10.20.0.10` 成功；PC2 `ping 10.20.0.10` 失敗；PC2 `ping 198.51.100.100` 成功；R1 `show access-lists` 顯示 `deny ip 10.10.0.128 0.0.0.63 10.20.0.0 0.0.0.255` 且有 `(N match(es))`。

## 提示

**L1（方向）**
- 先分層查：線與 `up up`（L1）→ VLAN 與 trunk（L2）→ IP、gateway、路由（L3）→ NAT、ACL。
- PC 拿不到 IP：先看 PC 的 port 是否在對的 VLAN、trunk 是否有放行該 VLAN、R1 子介面的 `encapsulation` 與 VLAN 數字是否一致。
- ping 外網失敗但內網成功：看 NAT inside／outside 有沒有標對、NAT 的 ACL 有沒有包含該來源網段。

**L2（具體）**
- Router-on-a-Stick：`interface g0/0.10` → `encapsulation dot1Q 10` → `ip address ...`；native VLAN 的子介面要寫 `encapsulation dot1Q 99 native`。
- OSPF：`router ospf 1`、`network <網段> <wildcard> area 0`、`passive-interface <介面>`、`default-information originate`。wildcard 要由 mask 反轉算出（/30 → `0.0.0.3`）。
- ACL：extended ACL 放靠近來源的介面 inbound；VLAN 20 的來源網段 `10.10.0.128/26` 的 wildcard 是 `0.0.0.63`；最後一定要有 `permit ip any any`。

**L3（近乎答案，用了這級 XP 減半）**
- SW1：`vlan 10/20/99`；`Fa0/1`、`Fa0/2` access；`Gi0/1` trunk、`switchport trunk native vlan 99`、`switchport trunk allowed vlan 10,20,99`。
- R1：三個子介面 + `ip dhcp excluded-address` ×2 + 兩個 pool + `access-list 1`（兩行 permit）+ `ip nat inside source list 1 interface g0/2 overload` + ACL `ENG-IN` 套在 `g0/0.20 in`。
- R2：`router ospf 1`、兩個 network、`passive-interface g0/1`。

## AI-ONLY

<!-- AI-ONLY -->

### 完整參考設定（Packet Tracer 2911 / 2960 相容）

**R1 (2911)**
```
hostname R1
!
ip dhcp excluded-address 10.10.0.1 10.10.0.10
ip dhcp excluded-address 10.10.0.129 10.10.0.138
ip dhcp pool SALES
 network 10.10.0.0 255.255.255.128
 default-router 10.10.0.1
ip dhcp pool ENG
 network 10.10.0.128 255.255.255.192
 default-router 10.10.0.129
!
interface GigabitEthernet0/0
 no ip address
 no shutdown
interface GigabitEthernet0/0.10
 encapsulation dot1Q 10
 ip address 10.10.0.1 255.255.255.128
 ip nat inside
interface GigabitEthernet0/0.20
 encapsulation dot1Q 20
 ip address 10.10.0.129 255.255.255.192
 ip nat inside
 ip access-group ENG-IN in
interface GigabitEthernet0/0.99
 encapsulation dot1Q 99 native
 ip address 10.10.0.193 255.255.255.240
 ip nat inside
interface GigabitEthernet0/1
 ip address 10.0.12.1 255.255.255.252
 ip nat inside
 no shutdown
interface GigabitEthernet0/2
 ip address 203.0.113.1 255.255.255.252
 ip nat outside
 no shutdown
!
router ospf 1
 router-id 1.1.1.1
 passive-interface GigabitEthernet0/0.10
 passive-interface GigabitEthernet0/0.20
 passive-interface GigabitEthernet0/0.99
 network 10.10.0.0 0.0.0.255 area 0
 network 10.0.12.0 0.0.0.3 area 0
 default-information originate
!
ip route 0.0.0.0 0.0.0.0 203.0.113.2
access-list 1 permit 10.10.0.0 0.0.0.255
access-list 1 permit 10.20.0.0 0.0.0.255
ip nat inside source list 1 interface GigabitEthernet0/2 overload
!
ip access-list extended ENG-IN
 deny ip 10.10.0.128 0.0.0.63 10.20.0.0 0.0.0.255
 permit ip any any
```

**R2 (2911)**
```
hostname R2
interface GigabitEthernet0/0
 ip address 10.0.12.2 255.255.255.252
 no shutdown
interface GigabitEthernet0/1
 ip address 10.20.0.1 255.255.255.0
 no shutdown
router ospf 1
 router-id 2.2.2.2
 passive-interface GigabitEthernet0/1
 network 10.0.12.0 0.0.0.3 area 0
 network 10.20.0.0 0.0.0.255 area 0
```

**ISP (2911)**
```
hostname ISP
interface GigabitEthernet0/0
 ip address 203.0.113.2 255.255.255.252
 no shutdown
interface GigabitEthernet0/1
 ip address 198.51.100.1 255.255.255.0
 no shutdown
```

**SW1 (2960)**
```
hostname SW1
vlan 10
 name SALES
vlan 20
 name ENG
vlan 99
 name MGMT
interface FastEthernet0/1
 switchport mode access
 switchport access vlan 10
interface FastEthernet0/2
 switchport mode access
 switchport access vlan 20
interface GigabitEthernet0/1
 switchport mode trunk
 switchport trunk native vlan 99
 switchport trunk allowed vlan 10,20,99
interface Vlan99
 ip address 10.10.0.194 255.255.255.240
 no shutdown
ip default-gateway 10.10.0.193
```

### 預期輸出（關鍵行）

```
R1# show ip interface brief
GigabitEthernet0/0         unassigned      YES unset  up                    up
GigabitEthernet0/0.10      10.10.0.1       YES manual up                    up
GigabitEthernet0/0.20      10.10.0.129     YES manual up                    up
GigabitEthernet0/0.99      10.10.0.193     YES manual up                    up
GigabitEthernet0/1         10.0.12.1       YES manual up                    up
GigabitEthernet0/2         203.0.113.1     YES manual up                    up

R2# show ip route ospf
O    10.10.0.0/25 [110/2] via 10.0.12.1, 00:03:10, GigabitEthernet0/0
O    10.10.0.128/26 [110/2] via 10.0.12.1, 00:03:10, GigabitEthernet0/0
O    10.10.0.192/28 [110/2] via 10.0.12.1, 00:03:10, GigabitEthernet0/0
O*E2 0.0.0.0/0 [110/1] via 10.0.12.1, 00:03:10, GigabitEthernet0/0

R1# show ip nat translations
Pro  Inside global         Inside local       Outside local      Outside global
icmp 203.0.113.1:1         10.10.0.11:1       198.51.100.100:1   198.51.100.100:1

R1# show access-lists
Extended IP access list ENG-IN
    10 deny ip 10.10.0.128 0.0.0.63 10.20.0.0 0.0.0.255 (4 match(es))
    20 permit ip any any (12 match(es))
```

（match 計數、時間與 ICMP identifier 依實際操作而異；每次 ping 的第一個封包常因 ARP 而逾時（`.!!!!`），屬正常；PT 版本輸出格式可能略有不同。PC2 對 `10.20.0.10` 的 ping 在 PT 常顯示 `Destination host unreachable`，也可能顯示逾時，兩者都代表被 ACL 擋下。）

### 常見錯誤輸出與診斷方向

| 現象 | 可能原因與診斷 |
|---|---|
| PC 拿到 `169.254.x.x` 或 `0.0.0.0` | 該 PC port 不在對的 VLAN；trunk 沒放行該 VLAN；R1 子介面 `encapsulation` 的 VLAN 數字打錯；pool 的 `network` 或 mask 打錯；`G0/0` 沒 `no shutdown` |
| PC 拿到 `10.10.0.1`～`.10` 的位址 | 漏了 `ip dhcp excluded-address` |
| SW1 `show interfaces trunk` 的 Native vlan 為 `1` 或 R1 有 `%CDP-4-NATIVE_VLAN_MISMATCH` | SW1 沒設 `native vlan 99`，或 R1 `.99` 沒寫 `native` |
| `show ip ospf neighbor` 空白 | 介面沒 `no shutdown`；兩端 network statement 沒涵蓋該介面；mask 不一致；area 不同 |
| R2 沒有 `O*E2 0.0.0.0/0` | R1 少 `default-information originate`，或 R1 本身沒有預設路由 `ip route 0.0.0.0 0.0.0.0 203.0.113.2` |
| R2 沒有 VLAN 的 `O` 路由 | R1 沒有 `network 10.10.0.0 0.0.0.255 area 0`，或 wildcard 寫成 `255.255.255.0` |
| PC1 能 ping DC-SRV，但 DC-SRV 的 ping 逾時 | DC-SRV 沒設 gateway；R2 沒學到 VLAN 路由 |
| PC ping `198.51.100.100` 逾時，`show ip nat translations` 空白 | inside／outside 標反或漏標；ACL 1 沒包含來源網段；NAT 語句漏 `overload` 或介面寫錯 |
| translations 有條目但仍不通 | EXT-WEB gateway 沒設；ISP `G0/1` 沒 `no shutdown` |
| PC1 也被擋，無法 ping DC-SRV | ACL 套錯介面（例如套在 `g0/0.10` 或 `g0/1`）或來源／目的寫反 |
| PC2 無法上外網或拿不到 DHCP | ACL 缺 `permit ip any any`（隱含 `deny any`）；ACL 套成 `out`，方向與預期不同 |
| `show access-lists` 沒有任何 match | 套用方向錯誤（`in`／`out`）、套在錯誤的子介面，或根本沒有 `ip access-group` |

### 驗收與評分標準

- 8 項輸出全部符合關鍵行，且未用 L3：+40 XP；用到 L3：+20 XP，並依卡關區段記錄 `weak_topics`（L2 → ch05／ch06、路由 → ch03／ch07、DHCP／NAT → ch10、ACL → ch09）。
- 玩家只說「做好了」不算數，必須貼輸出；輸出不符時只指出哪個輸出的哪一行不對，再依 L1/L2/L3 引導。
- 沒有 Packet Tracer 時，改用 `cli-sim`（XP 減半），由 AI 扮演設備回應 show／ping。

<!-- /AI-ONLY -->

## 來源

- 搜尋確認：Packet Tracer 的 OSPF `default-information originate` 可用，但不支援 `always` 關鍵字，本關刻意不用 `always`，改用靜態預設路由。
- Packet Tracer 的指令支援範圍無官方完整清單；本關使用的指令（`encapsulation dot1Q N native`、`ip dhcp pool`、`router ospf`、`default-information originate`、`ip access-list extended`、`ip nat inside source list ... overload`）為 PT 教學實驗常見指令，與前面章節 PT Lab 的做法一致，但**未在 Packet Tracer 實測**。玩家若遇到不支援的指令請回報。
- Cisco IOS Software Configuration Guides（Inter-VLAN routing、OSPF、DHCP、NAT、Access Lists）：https://www.cisco.com/c/en/us/support/index.html （未能開啟，依既有知識）
- Cisco CCNA 200-301 v1.1 Exam Topics（2.1、2.2、3.1、3.4、4.1、4.3、5.6）：https://learningnetwork.cisco.com/s/ccna-exam-topics
