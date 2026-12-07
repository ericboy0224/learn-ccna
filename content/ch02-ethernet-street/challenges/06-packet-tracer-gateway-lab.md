---
id: ch02-c06
type: pt-lab
xp: 40
topics: [mac-address-table, arp, speed, duplex, router-interface-ip, no-shutdown, show-ip-interface-brief, default-gateway]
---

## 目標

Rooty：「兩條街、一座路口（R1）、兩座郵局（SW1、SW2）。你把它們接起來、給路口的兩扇門配上門牌（IP）、把主線鎖成固定速度，然後用 ping 逼出 ARP 與小抄（MAC address table），把證據貼給我。」

English task: *Build two LANs connected by a router in Packet Tracer. Configure IP addresses on the router interfaces, hard-code speed and duplex on the router–switch link, ping across the router, and use show commands to prove what the switch (MAC address table) and the ARP caches learned.*

## 拓樸

```
 [PC1]──Fa0──────Fa0/1──┐
                        ├─[SW1]──Gi0/1════Gi0/0──[R1]──Gi0/1────Gi0/1──[SW2]──Fa0/1──Fa0──[PC3]
 [PC2]──Fa0──────Fa0/2──┘
        LAN A 192.168.10.0/24                           LAN B 192.168.20.0/24
```

| 設備 | Packet Tracer 型號 | 連到 | 線材 |
|---|---|---|---|
| PC1 | PC | SW1 `FastEthernet0/1`（PC1 的 `FastEthernet0`） | Copper Straight-Through |
| PC2 | PC | SW1 `FastEthernet0/2`（PC2 的 `FastEthernet0`） | Copper Straight-Through |
| SW1 | 2960 Switch | R1 `GigabitEthernet0/0`（SW1 側用 `GigabitEthernet0/1`） | Copper Straight-Through |
| R1 | 2911 Router | SW2 `GigabitEthernet0/1`（SW2 側用 `GigabitEthernet0/1`） | Copper Straight-Through |
| PC3 | PC | SW2 `FastEthernet0/1`（PC3 的 `FastEthernet0`） | Copper Straight-Through |

IP 規劃表（R1 用「最後一個可用位址」，PC 從「第一個可用位址」依序往上）：

| 設備 | 介面 | IP address | Subnet mask | Default gateway |
|---|---|---|---|---|
| R1 | Gi0/0 | 192.168.10.254 | 255.255.255.0 | － |
| R1 | Gi0/1 | 192.168.20.254 | 255.255.255.0 | － |
| PC1 | Fa0 | 192.168.10.1 | 255.255.255.0 | 192.168.10.254 |
| PC2 | Fa0 | 192.168.10.2 | 255.255.255.0 | 192.168.10.254 |
| PC3 | Fa0 | 192.168.20.1 | 255.255.255.0 | 192.168.20.254 |

交換器 SW1、SW2 不需要 IP address（本章只當 Layer 2 設備用）。

## 步驟

1. **擺設備與接線**：照上表放 5 台設備並接線，等約 30 秒。
   驗證：PC 到交換器的線兩端為綠色；R1 端的線仍是紅色（Router 介面預設 shutdown，這是預期的）。
2. **設定 PC**：照 IP 規劃表在每台 PC 的 Desktop → IP Configuration 填入 IP、mask、gateway。
   驗證：在 PC Command Prompt 執行 `ipconfig`，確認三項都正確。
3. **替 R1 的兩個介面設定 IP address 並開啟介面**（目標：兩個介面都 `up/up`）。
   驗證：`show ip interface brief`。
4. **鎖住 R1—SW1 這條線**：兩端都手動設成 100 Mbps、full duplex（SW2 那條保持 auto）。想一想：為什麼兩端要一起設？
   驗證：SW1 `show interfaces status`；R1 `show interfaces gigabitEthernet 0/0`。
5. **測試連通性**：PC1 ping PC2（同 LAN），再 ping PC3（跨 router）。第一個封包若 timeout，想想原因，再重 ping 一次。
   驗證：PC 的 `ping` 輸出。
6. **找出證據**：
   - SW1 的 MAC address table 學到了哪些設備？PC3 的 MAC 在不在？為什麼？
   - PC1 的 ARP cache 裡有 PC3 的 IP 嗎？有哪個 IP？
   - R1 的 ARP table 有哪些項目？
   驗證：SW1 `show mac address-table`；PC1 `arp -a`；R1 `show arp`。
7. **存檔**：把 R1 設定存到 startup-config。
   驗證：`show startup-config`。

## 驗收條件

把下列輸出（文字貼上）貼回對話：

1. `R1# show ip interface brief`：`GigabitEthernet0/0  192.168.10.254 … up up`、`GigabitEthernet0/1  192.168.20.254 … up up`（Method 為 `manual`）。
2. `SW1# show interfaces status`：`Gi0/1` 的 Duplex 為 `full`、Speed 為 `100`；`R1# show interfaces gigabitEthernet 0/0` 含 `Full-duplex, 100Mb/s`。
3. PC1 `ping 192.168.20.1`：最後出現 `Reply from 192.168.20.1`（至少兩個 Reply）。
4. `SW1# show mac address-table`：有 3 筆 DYNAMIC：PC1（`Fa0/1`）、PC2（`Fa0/2`）、R1 Gi0/0 的 MAC（`Gi0/1`）；**沒有** PC3 的 MAC。
5. PC1 `arp -a`：有 `192.168.10.254`（以及 ping 過的 `192.168.10.2`）；**沒有** `192.168.20.1`。
6. `R1# show arp`：有 `192.168.10.254` 與 `192.168.20.254`（Age 為 `-`，代表是 R1 自己的介面），以及 R1 學到的 PC1、PC3（`192.168.10.1`、`192.168.20.1`）。
7. `R1# show startup-config`：含兩個介面的 `ip address` 設定。
8. 用英文一句話回答：*Why does PC1's ARP cache contain the router's MAC address and not PC3's?*

English check: *The MAC address table of SW1 must show the router's Gi0/0 MAC on Gi0/1, and PC1's ARP cache must map 192.168.10.254, not 192.168.20.1.*

## 提示

**L1（方向）：** PC3 在不同的網段。PC1 要先把封包交給誰？ARP 只在同一個 broadcast domain 內有效。Router 介面預設是關的。
**L2（具體）：** 在 R1 進入介面設定模式設 `ip address` 並 `no shutdown`；speed 與 duplex 也是介面模式下的指令，兩端都要設。查 MAC table 用 `show mac address-table`，查 ARP 路由器用 `show arp`、PC 用 `arp -a`。
**L3（近乎答案）：** 介面模式的順序是 `ip address <IP> <mask>` → `no shutdown`；固定速度雙工用 `speed 100` 與 `duplex full`，要在 R1 Gi0/0 與 SW1 Gi0/1 都設。如果 PC1 ping PC3 不通，先檢查 PC1 的 default gateway 與 R1 Gi0/1 的狀態。

## AI-ONLY

**參考設定**

```
! R1
Router>enable
Router#configure terminal
Router(config)#hostname R1
R1(config)#interface gigabitEthernet 0/0
R1(config-if)#ip address 192.168.10.254 255.255.255.0
R1(config-if)#speed 100
R1(config-if)#duplex full
R1(config-if)#no shutdown
R1(config-if)#interface gigabitEthernet 0/1
R1(config-if)#ip address 192.168.20.254 255.255.255.0
R1(config-if)#no shutdown
R1(config-if)#end
R1#write

! SW1
Switch>enable
Switch#configure terminal
Switch(config)#hostname SW1
SW1(config)#interface gigabitEthernet 0/1
SW1(config-if)#speed 100
SW1(config-if)#duplex full
SW1(config-if)#end
```

SW2 不需設定即可運作（Layer 2 預設）。

**預期輸出重點**（MAC 與 Age 每次不同；以下以 `<…>` 代表；不要求逐字相同，只比對關鍵行）

```
R1#show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     192.168.10.254  YES manual up                    up
GigabitEthernet0/1     192.168.20.254  YES manual up                    up
GigabitEthernet0/2     unassigned      YES unset  administratively down down
```

```
SW1#show mac address-table
          Mac Address Table
-------------------------------------------

Vlan    Mac Address       Type        Ports
----    -----------       --------    -----

   1    <PC1 MAC>         DYNAMIC     Fa0/1
   1    <PC2 MAC>         DYNAMIC     Fa0/2
   1    <R1 Gi0/0 MAC>    DYNAMIC     Gi0/1
```

（PC2 需要送過 frame 才會被學到：步驟 5 的 PC1 ping PC2 會讓 PC2 回 ICMP Echo Reply。PC3 的 frame 從未進到 SW1，因為 R1 會把 frame 重新封裝，來源 MAC 變成 R1 Gi0/1 的 MAC 並送進 LAN B。）

```
R1#show arp
Protocol  Address          Age (min)  Hardware Addr   Type   Interface
Internet  192.168.10.1           <n>  <PC1 MAC>       ARPA   GigabitEthernet0/0
Internet  192.168.10.254          -   <R1 Gi0/0 MAC>  ARPA   GigabitEthernet0/0
Internet  192.168.20.1           <n>  <PC3 MAC>       ARPA   GigabitEthernet0/1
Internet  192.168.20.254          -   <R1 Gi0/1 MAC>  ARPA   GigabitEthernet0/1
```

PC1 `arp -a`：`192.168.10.254` 對應 R1 Gi0/0 的 MAC（PC1 ping 過 PC2 也會有 `192.168.10.2`）。欄位格式以 Packet Tracer 實際顯示為準（PT 的 PC 版 `arp -a` 與 Windows 類似，標題為 Internet Address／Physical Address／Type）。

`ping 192.168.20.1` 預期：第一個封包常因為 ARP 尚未完成而 `Request timed out.`，之後 `Reply from 192.168.20.1: bytes=32 time<1ms TTL=127`；TTL 127 表示經過一個 router。Packet Tracer PC 預設送 4 個。

`R1# show interfaces gigabitEthernet 0/0` 含 `Full-duplex, 100Mb/s`（後面的 media type 字串依 PT 版本而異，不驗收）。

IP 規劃已用 `python3 -I`（`ipaddress`）驗算：兩個網段 192.168.10.0/24 與 192.168.20.0/24 不重疊；.254 為各自網段最後一個可用位址；PC1、PC2 在 LAN A，PC3 在 LAN B。

**預期線材**：全部為 Copper Straight-Through（PC↔Switch、Switch↔Router 皆是不同類設備）。

**常見錯誤與診斷方向**

| 現象 | 原因／反應 |
|---|---|
| `show ip interface brief` 顯示 `administratively down / down` | 漏了 `no shutdown`；問玩家 Status 欄代表哪一層 |
| R1 Gi0/1 `down/down` 但有 `no shutdown` | 線沒接到 SW2、接錯介面或線材種類錯；請玩家檢查線兩端的燈與介面名稱 |
| PC1 ping PC2 通但 ping PC3 `Request timed out`（全部） | PC1 沒填 default gateway 或填錯；或 R1 Gi0/1 沒開；叫玩家貼 `ipconfig` 與 `show ip interface brief` |
| `Destination host unreachable` 來自 192.168.10.254 | R1 沒有通往目的網段的路由（例如 Gi0/1 沒 IP）；檢查 Gi0/1 |
| Gi0/1 的 Duplex 顯示 `a-full` 或 Speed `a-100` | 這端沒有手動設定；`a-` 代表自動協商結果 |
| 只在一端設 speed／duplex | 另一端 auto 會偵測到 100 Mbps 但 duplex 偵測不到而變 half → duplex mismatch（PT 模擬器中不一定顯示 collisions，以實機為準）；提醒兩端要一致 |
| MAC table 出現 PC3 的 MAC | 玩家把 PC3 接到 SW1，或 IP 規劃寫成同一網段；檢查拓樸 |
| 玩家在 `R1(config)#` 輸入 `show ip interface brief` 得到 `% Invalid input detected at '^' marker.` | 要 `end` 或用 `do show ip interface brief` |

**評分**：八項驗收全過給 40 XP；缺 1 項扣 5 XP 並指出缺哪個輸出（第 8 項英文回答可用簡單句，重點是「PC3 在不同網段，所以 PC1 只 ARP 它的 default gateway」）；沒有 Packet Tracer 時改用 cli-sim，XP 減半。

## 來源

- IOS `show arp`／`show ip arp` 輸出欄位（Protocol、Address、Age (min)、Hardware Addr、Type、Interface；Age `-` 為本機位址；Type `ARPA`＝Ethernet）：https://www.cisco.com/E-Learning/bulk/public/tac/cim/cib/using_cisco_ios_software/cmdrefs/show_ip_arp.htm
- 2960 預設 speed／duplex 為 auto，可手動設定；兩端不一致會出問題：Pearson CCNA study guide（輔助）https://ptgmedia.pearsoncmg.com/imprint_downloads/cisco/digitalstudyguide/9780134466194/ch29.html；官方說明見 ch02 lesson 06 的來源（Cisco 10561-3）。
- Packet Tracer 為模擬器，部分指令與輸出與實機不同（Cisco Community 說明）：https://community.cisco.com/t5/switching/show-mac-address-table-dynamic-with-the-interface-keyword/m-p/4938688 ；本檔的 PC 版 `arp -a` 格式與 PT 內 duplex 行為以實際 Packet Tracer 顯示為準。
