---
id: ch10-c01
type: cli-sim
xp: 30
topics: [dhcp-server, dhcp-relay, ntp, dns, ip-helper-address]
---

# 挑戰：IP 服務中心開幕

## 任務

**English task:** Configure R1 as a DHCP server (for LAN10 and LAN20 with `.1`–`.10` excluded), an authoritative NTP master (stratum 5 with MD5 authentication), and a DNS server; configure R2 as a DHCP relay (`ip helper-address`), authenticated NTP client, and DNS client.

**Rooty 出題。**

「實習生，服務中心今天開幕。兩層樓：一樓（LAN10）和二樓（LAN20）都有新同事要上線，但**我不准任何人手動打 IP**。還有，一樓的伺服器 SRV1 的名字要查得到，兩台路由器的時間要對齊，**而且對時要有密碼**。IP 位址我都先設好了，剩下的服務你自己搞定。路徑，永遠要先問下一跳在哪。」

要完成的四件事：

1. **R1 當 DHCP server**，同時服務一樓與二樓（二樓要透過 relay 才送得到 R1）。
2. **R2 當 DHCP relay**，替二樓轉發請求。
3. **NTP**：R1 自己當時間來源（stratum 5），R2 向 R1 對時，**要有認證**，兩台時區都設成 UTC+8。
4. **DNS**：R1 當 DNS server，替 SRV1 建立名稱記錄；R2 向 R1 查名字。

## 拓樸

```
 SRV1 (192.168.10.5, 手動設定)
   |
 [PC1]--[SW1]--g0/1                                  g0/1--[SW2]--[PC2]
              [ R1 ] g0/0 ========= 10.0.12.0/30 ========= g0/0 [ R2 ]
         192.168.10.1/24    .1                       .2    192.168.20.1/24

   LAN10 = 192.168.10.0/24             LAN20 = 192.168.20.0/24
```

初始設定（已完成，玩家不需要改）：

| 設備 | 介面 | IP |
|---|---|---|
| R1 | g0/1 | 192.168.10.1/24 |
| R1 | g0/0 | 10.0.12.1/30 |
| R2 | g0/0 | 10.0.12.2/30 |
| R2 | g0/1 | 192.168.20.1/24 |

- 路由：R1 有 `ip route 192.168.20.0 255.255.255.0 10.0.12.2`；R2 有 `ip route 0.0.0.0 0.0.0.0 10.0.12.1`。
- PC1、PC2 都設為 DHCP（`ipconfig /renew` 觸發）；SRV1 是固定 IP，不用 DHCP。

規格表：

| 項目 | LAN10 | LAN20 |
|---|---|---|
| pool 名稱 | `LAN10` | `LAN20` |
| 網段 | 192.168.10.0/24 | 192.168.20.0/24 |
| 保留不發放 | .1 到 .10（閘道、伺服器用） | .1 到 .10 |
| 預設閘道 | 192.168.10.1 | 192.168.20.1 |
| DNS server | 192.168.10.1 | 192.168.10.1 |
| 網域名稱 | lab.example | lab.example |
| 租期 | 8 小時 | 8 小時 |

NTP 規格：stratum 5；key 編號 1；密碼自訂（要用 md5）；時區名稱 `TPE`，UTC+8。
DNS 規格：`SRV1` = 192.168.10.5、`R2` = 10.0.12.2。

## 驗收條件

**English check:** Verify with `ipconfig /renew`, `ipconfig /all`, `show ip dhcp binding`, `show ntp status`, `show ntp associations`, and `ping SRV1` from R2.

玩家要用以下指令自行驗證，並向 Rooty 報告結果（Rooty 只會確認，不給答案）：

1. PC1 執行 `ipconfig /renew`，取得 **192.168.10.11**；PC2 取得 **192.168.20.11**。`ipconfig /all` 要顯示正確的閘道、DNS server、網域。
2. R1 `show ip dhcp binding` 要同時看到兩筆租約（LAN10、LAN20 各一）。
3. R2 `show ntp status` 顯示 `Clock is synchronized, stratum 6, reference is 10.0.12.1`；`show ntp associations` 要看到 `*` 標記。
4. R2 執行 `ping SRV1`（用名字），要先出現 `Translating "SRV1"...domain server (10.0.12.1)`，然後 ping 成功。
5. R1 `show running-config | section dhcp` 看得到兩個網段的 .1 到 .10 都被排除（SRV1 = .5 在保留範圍內，所以絕對不會被發給 PC）。

通關條件：5 項都達成。

## 提示

**L1（方向）**

- DHCP：想想看，二樓的 Discover 是廣播，它到得了 R1 嗎？誰要幫它「轉述」？轉述的人要放在哪個介面上？
- NTP：認證要幾個指令？server 和 client 是不是都要？
- DNS：R1 要「回答」別人的問題，跟「去問別人」是同一個指令嗎？

**L2（具體）**

- 看 `ip dhcp excluded-address`、`ip dhcp pool`、`ip helper-address`。
- NTP 的指令：`ntp master`、`ntp server`、`ntp authenticate`、`ntp authentication-key`、`ntp trusted-key`，以及時區 `clock timezone`。
- DNS 的指令：`ip dns server`、`ip host`、`ip name-server`。
- 驗證：`show ip dhcp binding`、`show ntp status`、`show ntp associations`、`show hosts`。

**L3（近乎答案，用了這級 XP 減半）**

- R1：先在 global config 排除兩個網段的 .1 到 .10，再建兩個 pool；每個 pool 都需要 `network`、`default-router`、`dns-server`、`domain-name`、`lease`。
- R2：只要在 g0/1 下一行 `ip helper-address <R1 面向 R2 的位址>`。
- NTP 認證四步驟別漏掉哪一步？（提示：第三步容易忘）
- 最後一步留給你：R2 的 DNS 要指向誰？

## AI-ONLY

<!-- AI-ONLY -->

### 標準答案（完整參考設定）

**R1**

```
ip dhcp excluded-address 192.168.10.1 192.168.10.10
ip dhcp excluded-address 192.168.20.1 192.168.20.10
!
ip dhcp pool LAN10
 network 192.168.10.0 255.255.255.0
 default-router 192.168.10.1
 dns-server 192.168.10.1
 domain-name lab.example
 lease 0 8 0
!
ip dhcp pool LAN20
 network 192.168.20.0 255.255.255.0
 default-router 192.168.20.1
 dns-server 192.168.10.1
 domain-name lab.example
 lease 0 8 0
!
clock timezone TPE 8
ntp authenticate
ntp authentication-key 1 md5 Kitten123
ntp trusted-key 1
ntp master 5
!
ip dns server
ip host SRV1 192.168.10.5
ip host R2 10.0.12.2
```

**R2**

```
interface GigabitEthernet0/1
 ip helper-address 10.0.12.1
!
clock timezone TPE 8
ntp authenticate
ntp authentication-key 1 md5 Kitten123
ntp trusted-key 1
ntp server 10.0.12.1 key 1
!
ip name-server 10.0.12.1
```

（`ip domain lookup` 預設已啟用，不需要輸入。）

### 驗算（已用 python3 -I 驗算）

- 兩個網段各 254 個主機位址，排除 10 個，可發 244 個，第一個發出的位址是 .11。
- SRV1 = 192.168.10.5 位於 LAN10 的排除範圍內，不會被發給 client。
- 10.0.12.1 與 10.0.12.2 同在 10.0.12.0/30 內，R2 的 helper-address 指向 R1 的 g0/0（10.0.12.1），路由可達。

### 預期輸出

PC1（模擬 Windows）：

```
C:\> ipconfig /renew

Ethernet adapter Ethernet0:

   Connection-specific DNS Suffix  . : lab.example
   IPv4 Address. . . . . . . . . . . : 192.168.10.11
   Subnet Mask . . . . . . . . . . . : 255.255.255.0
   Default Gateway . . . . . . . . . : 192.168.10.1

C:\> ipconfig /all
   DHCP Enabled. . . . . . . . . . . : Yes
   DHCP Server . . . . . . . . . . . : 192.168.10.1
   DNS Servers . . . . . . . . . . . : 192.168.10.1
   Lease Obtained. . . . . . . . . . : Friday, November 27, 2026 9:00:00 AM
   Lease Expires . . . . . . . . . . : Friday, November 27, 2026 5:00:00 PM
```

PC2 同樣格式：IP 192.168.20.11、Gateway 192.168.20.1、DNS Servers 192.168.10.1、租期 8 小時。「DHCP Server」欄請顯示 10.0.12.1（R1 面向 R2 的位址；這欄在模擬裡不是驗收重點，不確定時可含糊帶過）。

R1：

```
R1#show ip dhcp binding
Bindings from all pools not associated with VRF:
IP address      Client-ID/              Lease expiration        Type
                Hardware address/
                User name
192.168.10.11   0100.5079.6668.01       Nov 27 2026 05:00 PM    Automatic
192.168.20.11   0100.5079.6668.02       Nov 27 2026 05:00 PM    Automatic
```

R2：

```
R2#show ntp status
Clock is synchronized, stratum 6, reference is 10.0.12.1

R2#show ntp associations

  address         ref clock       st   when   poll reach  delay  offset    disp
*~10.0.12.1      127.127.1.1      5     12     64     7  1.000   0.250   5.000
 * sys.peer, # selected, + candidate, - outlyer, x falseticker, ~ configured

R2#show clock detail
...
Time source is NTP

R2#ping SRV1
Translating "SRV1"...domain server (10.0.12.1) [OK]

Type escape sequence to abort.
Sending 5, 100-byte ICMP Echos to 192.168.10.5, timeout is 2 seconds:
!!!!!
Success rate is 100 percent (5/5), round-trip min/avg/max = 1/2/4 ms
```

（NTP 首次同步在真機上需要數分鐘；在模擬中可以回覆 `show ntp associations` 一開始沒有 `*`，過幾分鐘（玩家再問一次）才出現，提示玩家「NTP 很慢，耐心等」。）

### 故障注入清單（進階/重玩模式可選）

| # | 注入 | 症狀 | 修正 |
|---|---|---|---|
| 1 | R1 `no service dhcp` | PC1、PC2 都拿到 169.254.x.x；`show ip dhcp server statistics` 完全沒有訊息；`show ip dhcp binding` 空白 | `service dhcp` |
| 2 | R2 的 helper-address 設在 g0/0（面向 R1）而不是 g0/1 | PC1 正常，PC2 拿 169.254.x.x；R1 binding 只有一筆 | 移到 g0/1 |
| 3 | helper-address 打錯位址（例如填成 R2 自己的 10.0.12.2，或 10.0.12.3） | PC2 拿 169.254.x.x；`show ip interface g0/1` 的 `Helper address is` 不對 | 改成 10.0.12.1（填 192.168.10.1 也能通，因為 R2 有路由到 LAN10，可視為正確） |
| 4 | R1 少了 `ip route 192.168.20.0 255.255.255.0 10.0.12.2` | PC2 拿不到位址（R1 收到 Discover，但 Offer 回不去）；R1 `show ip route` 沒有 192.168.20.0 | 補靜態路由 |
| 5 | 漏了排除範圍（例如 LAN10 沒排除） | 第一台 PC 可能拿到 192.168.10.1 等已用位址，與閘道衝突；`show ip dhcp conflict` 可能有紀錄 | 補 `ip dhcp excluded-address 192.168.10.1 192.168.10.10` |
| 6 | R2 少 `ntp trusted-key 1` | `show ntp status`：`Clock is unsynchronized, stratum 16, no reference clock`；associations 沒有 `*` | 補 trusted-key |
| 7 | R2 密碼和 R1 不同 | 同上，未同步 | 兩邊 key 改一致 |
| 8 | R2 少 `key 1` 在 `ntp server` | R2 已 `ntp authenticate`，只接受帶認證的時間來源；R1 的回應不帶認證所以不被採用，未同步（輸出同故障 6） | `ntp server 10.0.12.1 key 1` |
| 9 | R1 沒有 `ip dns server` | R2 `ping SRV1` 卡住後顯示 `% Unrecognized host or address or protocol not running.` | 補 `ip dns server` |
| 10 | R2 沒設 `ip name-server` | `Translating "SRV1"...domain server (255.255.255.255)` 然後 `% Unrecognized host or address or protocol not running.` | 補 `ip name-server 10.0.12.1` |

### 常見錯誤與對應回覆

- 玩家把 `ip helper-address` 放在 R1：R1 本身就是 server，不需要；二樓問題依然在。回覆：PC2 仍拿不到位址（不要直接講原因，只給 L1 提示）。
- 玩家在 DHCP pool 子模式內直接下 `ip dhcp excluded-address`：真實 IOS 會把它當成全域指令執行（自動回到 global config 模式），照常接受；若玩家以為「在 pool 裡面」，可順勢提醒這是全域指令。
- 玩家把 `lease 0 8 0` 打成 `lease 8`：IOS 接受（8 = 8 天）。驗收時 `ipconfig /all` 顯示租期 8 天，而不是 8 小時；請玩家自行比對規格。
- 玩家在 R2 輸入 `ntp client`：回覆 `% Invalid input detected at '^' marker.`
- 玩家 `ntp server` 未指定 key 但有啟用認證：同故障 8。
- R2 `show ntp status` 剛設定完是未同步（unsynchronized）：屬正常，提示耐心等待幾分鐘再檢查，不要立刻當成失敗。

### 評分

- 一次通關且未使用提示：+30 XP。
- 用到 L1/L2：依 rules.md 遞減；用到 L3：XP 減半，並把 `dhcp-relay` 或 `ntp-authentication`（依卡住的主題）加入 `weak_topics`。

<!-- /AI-ONLY -->
