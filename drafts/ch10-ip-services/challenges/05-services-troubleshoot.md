---
id: ch10-c05
type: troubleshoot
xp: 30
topics: [dhcp-relay, dhcp-pool, dns, ntp-auth, nat-direction, troubleshooting]
---

# 挑戰 05：服務中心的五件怪事

╔═ 第 10 章 · IP 服務中心 ═╗

## 任務

**English task:** Diagnose and remediate five layered IP services faults across R1 and R2 involving DHCP relay (`ip helper-address`), DHCP pool subnet mismatch, DNS `ip name-server`, NTP authentication (`ntp trusted-key`), and reversed `ip nat inside`/`outside` interface assignments without altering working configurations.

週一早上，Rooty 把一份值班交接單丟到你桌上：

> 「週末前任值班員改了一堆東西就請假了。現在一共有五個客訴：
> 1. 二樓的 PC-B 拿到 `169.254.x.x`，沒有網路。
> 2. R2 上 `ping SRV1`（用名字）失敗，用 IP 卻通。
> 3. R2 的時鐘沒有跟 R1 對時，Log 時間對不起來。
> 4. 一樓的 PC-A 連 Internet 的伺服器 `198.51.100.80` 不通，但內部都正常。
> 5. 我懷疑還有人在二樓的 DHCP 上動過手腳。
>
> 你只能用 `show` 指令與 `ping` 查，**找到問題再改**。每修好一個，我要你證明給我看。」

你扮演 R1 與 R2 的 console，AI 當 Rooty 與所有 PC、ISP。**AI 一開始不透露有幾個故障。**（注意：客訴 2、3、4 各是一個獨立故障，客訴 1 與 5 其實是兩個疊在一起的 DHCP 故障。）

## 拓樸

```
                                                        ┌─ SRV1 192.168.10.5 (固定 IP)
                                                        │
 [PC-B]──[SW2]── g0/1 [ R2 ] g0/0 ═══ 10.0.12.0/30 ═══ g0/0 [ R1 ] g0/1 ──[SW1]──┴─ [PC-A]
              192.168.20.1/24   .2                  .1     192.168.10.1/24
                                                           g0/2  203.0.113.2/30
                                                             │
                                                           [ ISP ] 203.0.113.1 ── INET-SRV 198.51.100.80
```

| 設備 | 介面 | IP |
|---|---|---|
| R1 | g0/0 | 10.0.12.1/30 |
| R1 | g0/1 | 192.168.10.1/24 |
| R1 | g0/2 | 203.0.113.2/30 |
| R2 | g0/0 | 10.0.12.2/30 |
| R2 | g0/1 | 192.168.20.1/24 |

設計目標（「本來應該長這樣」）：

- R1 是 **DHCP server**（兩個 pool：LAN10、LAN20，各排除 .1 到 .10），R2 是 **DHCP relay**。
- R1 是 **NTP master（stratum 5）**，R2 用認證向 R1 對時（key 1）。
- R1 是 **DNS server**（`ip host SRV1 192.168.10.5`），R2 向 R1 查名字。
- R1 對外做 **PAT**：`ip nat inside source list 1 interface GigabitEthernet0/2 overload`，ACL 1 允許兩個 LAN。
- 路由：R1 有 `ip route 192.168.20.0 255.255.255.0 10.0.12.2` 與 `ip route 0.0.0.0 0.0.0.0 203.0.113.1`；R2 有 `ip route 0.0.0.0 0.0.0.0 10.0.12.1`。**路由本身沒有問題。**

## 驗收條件

**English check:** Confirm all five fixes using `ipconfig /renew`, `show ip dhcp binding`, `show hosts`, `ping SRV1`, `show ntp status`, `show ip nat statistics`, and `show ip nat translations`, and state the root cause of each fault.

全部用指令證明：

1. PC-B 執行 `ipconfig /renew` 取得 **192.168.20.11**，且 `ipconfig /all` 顯示 gateway 192.168.20.1、DNS 192.168.10.1（或 10.0.12.1，見 AI-ONLY）。
2. R1 `show ip dhcp binding` 同時有 PC-A（192.168.10.11）與 PC-B（192.168.20.11）。
3. R2 `ping SRV1` 先顯示 `Translating "SRV1"...domain server (10.0.12.1) [OK]` 再成功。
4. R2 `show ntp status` 為 `Clock is synchronized, stratum 6, reference is 10.0.12.1`。
5. PC-A 與 PC-B 都能 ping `198.51.100.80`；R1 `show ip nat translations` 看到兩個來源的 PAT 條目，inside global 都是 `203.0.113.2`。
6. 玩家要用一句話說明**每個故障的根因**，並指出是在哪台設備、哪個指令。

通關條件：6 項達成；而且**沒有改動沒壞的東西**（亂改路由、亂動 pool 範圍會被 Rooty 退回）。

## 提示

**L1（方向）**

- 客訴 1／5：PC-B 的 Discover 是廣播。R1 收得到嗎？誰要幫忙轉？轉進來後，R1 手上有沒有「對應那個網段」的 pool？
- 客訴 2：`ping` 時出現 `domain server (x.x.x.x)`，這個位址是誰？它真的在回答 DNS 嗎？
- 客訴 3：`show ntp associations` 的 `st` 與 `reach` 欄位在告訴你什麼？認證的四件套少了誰？
- 客訴 4：NAT 路由器怎麼知道哪邊是裡面？用 `show ip nat statistics` 看它的認知與你的認知一樣嗎？

**L2（具體）**

- DHCP：`show ip interface g0/1`（看 Helper address）、`show running-config | section dhcp`、`show ip dhcp pool`。
- DNS：`show hosts`（看 Name servers）、`show running-config | include name-server|ip dns`。
- NTP：`show ntp status`、`show ntp associations`、`show running-config | include ntp`；比較 R1 與 R2 兩邊的 key 編號。
- NAT：`show ip nat statistics`、`show running-config interface g0/x`、`show access-lists`。

**L3（近乎答案，用了這級 XP 減半）**

- DHCP 疊兩層：先看 R2 的 g0/1 有沒有 `ip helper-address`；修好後 PC-B 還是拿不到，就去看 R1 的 LAN20 pool 的 `network`，與 R2 g0/1 的網段一樣嗎？
- DNS：R2 的 `ip name-server` 填的位址是 R1 嗎？
- NTP：R2 少了認證四件套的哪一個？（「開、造、信、用」）
- NAT：g0/2 是連 ISP 的，它該是 inside 還是 outside？

## AI-ONLY

<!-- AI-ONLY -->

### 故障注入清單（開局時 R1、R2 的真實狀態）

| # | 設備 | 錯誤設定 | 正確設定 | 症狀 |
|---|---|---|---|---|
| F1 | R2 g0/1 | 沒有 `ip helper-address` | `ip helper-address 10.0.12.1` | PC-B 拿到 169.254.x.x |
| F2 | R1 pool LAN20 | `network 192.168.2.0 255.255.255.0`（少一個 0） | `network 192.168.20.0 255.255.255.0` | 修好 F1 後 PC-B 仍拿不到位址（R1 沒有對應 giaddr 192.168.20.1 的 pool） |
| F3 | R2 全域 | `ip name-server 10.0.12.2`（打成自己） | `ip name-server 10.0.12.1` | `ping SRV1` 失敗 |
| F4 | R2 全域 | 缺 `ntp trusted-key 1`（其餘三件都有） | 補上 | R2 時鐘不同步 |
| F5 | R1 介面 | g0/2 設 `ip nat inside`，g0/0、g0/1 設 `ip nat outside` | g0/2 `outside`，g0/0、g0/1 `inside` | PC-A、PC-B 都出不去，translations 空白 |

其他（沒壞的、不要被帶偏）：`service dhcp` 預設開著；兩個 LAN 都有 `ip dhcp excluded-address ... .1 .10`；路由正確；ACL 1 為 `access-list 1 permit 192.168.10.0 0.0.0.255` 與 `access-list 1 permit 192.168.20.0 0.0.0.255`；R1 `ip dns server` 與 `ip host SRV1 192.168.10.5` 已存在；PC-A 能正常拿到 192.168.10.11（LAN10 pool 正確）。

### 各階段錯誤輸出（AI 照此呈現）

**客訴 1：PC-B（Windows）**

```
C:\> ipconfig /renew

Windows IP Configuration

An error occurred while renewing interface Ethernet0 : unable to contact your DHCP server. Request has timed out.

C:\> ipconfig

Ethernet adapter Ethernet0:

   Connection-specific DNS Suffix  . :
   Autoconfiguration IPv4 Address. . : 169.254.37.8
   Subnet Mask . . . . . . . . . . . : 255.255.0.0
   Default Gateway . . . . . . . . . :
```

**R1 看 DHCP binding（只有 PC-A）：**

```
R1# show ip dhcp binding
Bindings from all pools not associated with VRF:
IP address      Client-ID/              Lease expiration        Type
                Hardware address/
                User name
192.168.10.11   0100.5079.6668.01       Nov 28 2026 05:00 PM    Automatic
```

**R2 看 helper（F1）：**

```
R2# show ip interface g0/1 | include Helper
  Helper address is not set
```

**修好 F1 之後、F2 還在：** PC-B 仍是 169.254.x.x。R1 看 pool：

```
R1# show running-config | section ip dhcp pool
ip dhcp pool LAN10
 network 192.168.10.0 255.255.255.0
 default-router 192.168.10.1
 dns-server 192.168.10.1
 domain-name lab.example
 lease 0 8 0
ip dhcp pool LAN20
 network 192.168.2.0 255.255.255.0
 default-router 192.168.20.1
 dns-server 192.168.10.1
 domain-name lab.example
 lease 0 8 0
```

說明：R2 轉發時把 giaddr 設成 g0/1 的 192.168.20.1，R1 用這個位址找符合的 pool；`192.168.2.0/24` 不包含它，所以沒有 Offer。這就是「relay 設了還是沒用」的第二層。

**修好 F1、F2 後：** PC-B 取得 192.168.20.11；R1 binding 多一筆：

```
192.168.20.11   0100.5079.6668.02       Nov 28 2026 05:00 PM    Automatic
```

**客訴 2：R2 DNS（F3）**

```
R2# ping SRV1
Translating "SRV1"...domain server (10.0.12.2)

% Unrecognized host or address or protocol not running.

R2# show hosts
Default domain is lab.example
Name/address lookup uses domain service
Name servers are 10.0.12.2

Codes: UN - unknown, EX - expired, OK - OK, ?? - revalidate
       temp - temporary, perm - permanent
       NA - Not Applicable None - Not defined

Host                      Port  Flags      Age Type   Address(es)
```

R2 在問自己，而 R2 沒有跑 `ip dns server`，所以不會回答。修正 `ip name-server 10.0.12.1` 後：

```
R2# ping SRV1
Translating "SRV1"...domain server (10.0.12.1) [OK]

Type escape sequence to abort.
Sending 5, 100-byte ICMP Echos to 192.168.10.5, timeout is 2 seconds:
!!!!!
Success rate is 100 percent (5/5), round-trip min/avg/max = 1/2/4 ms
```

（模擬時注意：`ping 192.168.10.5` 用 IP 本來就通，這是客訴 2 的提示。）

**客訴 3：R2 NTP（F4）**

```
R2# show ntp status
Clock is unsynchronized, stratum 16, no reference clock
nominal freq is 250.0000 Hz, actual freq is 250.0000 Hz, precision is 2**10
ntp uptime is 4128900 (1/100 of seconds), resolution is 4000
reference time is 00000000.00000000 (00:00:00.000 UTC Mon Jan 1 1900)
...

R2# show ntp associations

  address         ref clock       st   when   poll reach  delay  offset    disp
 ~10.0.12.1      .INIT.          16      -     64     0  0.000   0.000 15937.
 * sys.peer, # selected, + candidate, - outlyer, x falseticker, ~ configured

R2# show running-config | include ntp
ntp authentication-key 1 md5 Kitten123
ntp authenticate
ntp server 10.0.12.1 key 1
```

關鍵觀察：`ntp authenticate` 開了、server 也指定 key 1，但**沒有 `ntp trusted-key 1`**，所以 R2 不信任任何時間來源。（輸出中的 uptime 與 reference time 欄位僅示意。）

修好後（`ntp trusted-key 1`），等待一段時間（模擬器可直接當作立即同步）：

```
R2# show ntp status
Clock is synchronized, stratum 6, reference is 10.0.12.1
...

R2# show ntp associations

  address         ref clock       st   when   poll reach  delay  offset    disp
*~10.0.12.1      127.127.1.1      5     14     64     1  1.000   0.250   1.900
 * sys.peer, # selected, + candidate, - outlyer, x falseticker, ~ configured
```

stratum 驗算：R1 `ntp master 5`，R2 = 5 + 1 = 6（association 的 `st` 欄是 server 的 stratum = 5）。

**客訴 4：NAT 方向（F5）**

```
PC-A> ping 198.51.100.80
Request timed out.
Request timed out.
Request timed out.

R1# show ip nat translations
R1#

R1# show ip nat statistics
Total active translations: 0 (0 static, 0 dynamic; 0 extended)
Peak translations: 0
Outside interfaces:
  GigabitEthernet0/0, GigabitEthernet0/1
Inside interfaces:
  GigabitEthernet0/2
Hits: 0  Misses: 0
CEF Translated packets: 0, CEF Punted packets: 0
Expired translations: 0
Dynamic mappings:
-- Inside Source
[Id: 1] access-list 1 interface GigabitEthernet0/2 refcount 0
```

提示玩家看 `Outside interfaces` 與 `Inside interfaces`：剛好顛倒。修正後：

```
R1(config)# interface g0/2
R1(config-if)# ip nat outside
R1(config-if)# interface g0/0
R1(config-if)# ip nat inside
R1(config-if)# interface g0/1
R1(config-if)# ip nat inside
R1(config-if)# end

R1# show ip nat translations
Pro Inside global      Inside local       Outside local      Outside global
icmp 203.0.113.2:1     192.168.10.11:1    198.51.100.80:1    198.51.100.80:1
icmp 203.0.113.2:2     192.168.20.11:2    198.51.100.80:2    198.51.100.80:2
```

兩筆 inside global 同為 `203.0.113.2`（port 不同），是 PAT 的特徵。（ICMP 的「port」其實是 identifier，數字僅示意。）

### 標準修復指令

```
! F1
R2(config)# interface g0/1
R2(config-if)# ip helper-address 10.0.12.1
! F2
R1(config)# ip dhcp pool LAN20
R1(dhcp-config)# network 192.168.20.0 255.255.255.0
! F3
R2(config)# no ip name-server 10.0.12.2
R2(config)# ip name-server 10.0.12.1
! F4
R2(config)# ntp trusted-key 1
! F5
R1(config)# interface g0/2
R1(config-if)# ip nat outside
R1(config-if)# interface range g0/0 - 1
R1(config-if-range)# ip nat inside
```

註：改 pool 的 `network` 時，若該 pool 已有租約，IOS 可能會提示；本題 LAN20 沒有舊租約，直接改即可。（細節以官方文件為準，模擬時直接接受。）

### 驗算（已用 python3 -I）

- PC-B 的第一個可發放位址：192.168.20.0/24 排除 .1 到 .10，第一個是 192.168.20.11（可發 244 個）。
- `192.168.2.0/24` 不包含 giaddr 192.168.20.1，因此沒有符合的 pool。
- 10.0.12.0/30 的主機位址只有 .1 與 .2；R2 若把 `ip name-server` 設成 10.0.12.2，就是指向自己。

### 判定規則與對話

- 玩家說得出 5 個根因並修好（`show` 指令證明）：通過。
- 若玩家用 `ip helper-address` 設在 R2 的 g0/0（面向 R1）：Rooty：「廣播是在哪個介面收到的？」並模擬 PC-B 仍拿不到位址。
- 若玩家想用 `no ntp authenticate` 繞過：不算錯，NTP 可同步，但驗收條件 6 的「根因」不符合設計目標；Rooty：「認證是設計目標，你把門鎖拆了。」不給全分，XP 減半。
- 若玩家把 R2 `ip name-server` 填成 192.168.10.5（SRV1）：R2 查不到（SRV1 不是 DNS server），輸出同 F3；Rooty：「誰在回答電話簿？」
- 一次通過：Rooty 點頭：「還行。」並具體稱讚玩家從 `Outside interfaces` 與 `Inside interfaces` 清單看出方向顛倒，以及發現 DHCP 有兩層故障。
- 用 L3 才過：XP 減半，把 `dhcp-relay`、`ntp-auth` 或 `nat-direction`（依卡關處）加入 `weak_topics`。

### 彩蛋（Hex）

通關後 R1 `show logging` 多出一行不屬於任何人設定的訊息（伏筆）：

```
*Nov 28 02:13:07.402: %SYS-5-CONFIG_I: Configured from vty0 by unknown on vty0 (203.0.113.77)
```

Rooty 盯著那個來源位址：「……我們沒有 203.0.113.77。先別動，晚點處理。」（第 11 章 Hex 的伏筆；玩家追問時只回答：「還不是時候。」）

<!-- /AI-ONLY -->

## 來源

- Cisco IOS NAT 官方文件（`show ip nat statistics` 欄位範例）：<https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/ipaddr_nat/configuration/12-4t/nat-12-4t-book/iadnat-monmain.html>
- Cisco 官方技術文件（開啟 `ntp authenticate` 後須搭配 `ntp trusted-key`；未同步時 `show ntp status` 顯示 stratum 16）：<https://www.cisco.com/c/en/us/support/docs/ip/syslog/222538-loss-of-network-time-impacts-pki.html>
- RFC 3927（Windows 找不到 DHCP server 時使用的 169.254.0.0/16 link-local 位址）：<https://datatracker.ietf.org/doc/html/rfc3927>
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 4.1, 4.2, 4.3, 4.6）：<https://learningnetwork.cisco.com/s/ccna-exam-topics>
