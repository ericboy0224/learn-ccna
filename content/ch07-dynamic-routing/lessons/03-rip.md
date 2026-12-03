---
id: ch07-l03
title: RIP：最古早的路由協定
days: [25]
videos: [N8PiZDld6Zc]
exam: [3.1]
xp: 10
---

# RIP：最古早的路由協定

## 故事鉤子

城裡最老的那條高速公路上，還有一台老路由器在用 RIP。Rooty 嘆氣：「它很簡單，簡單到有點蠢。但你要先看懂它，因為它的 `network`、`passive-interface`、`default-information originate`，OSPF 和 EIGRP 全都沿用。」RIP 不在考綱條目裡，但官方說明寫了「相關主題也可能出現」，所以考前要會比較。

## 比喻

叮！Switchy 說，RIP 就像「每 30 秒就把全部通訊錄抄一份給鄰居」的鄰長。他看路只數「要過幾個路口」（hop count），不管是 10Mbps 的小巷還是 10Gbps 的快速道路，一個路口就是一分。最多走 15 個路口，第 16 個路口就是「到不了」。

> **比喻在此為止：** 鄰長是人，RIP 路由器沒有「記得誰說過什麼」的智慧；RIP 的 hop 是「經過幾台路由器」，數字 15 是協定規定的上限，不是路口數量的自然限制。

## 正式說明

**RIP（Routing Information Protocol）** 重點：

- 業界標準（非 Cisco 專屬）、**distance vector** 的 IGP。
- metric = **hop count**，與頻寬無關。**最大 15 hop**，16 = 不可達（不會放進路由表）。所以不適合大型網路。
- AD = **120**。
- 兩種訊息：**Request**（跟鄰居要路由表）、**Response**（送出自己的路由表），透過 **UDP port 520** 傳輸。
- 預設四大計時器：**Update = 30 秒**（定期送出路由表）、**Invalid = 180 秒**（逾時未更新標為不可達 metric 16）、**Holddown = 180 秒**（抑止不穩定路由震盪）、**Flush = 240 秒**（從路由表徹底清除）。
- 三個版本：**RIPv1**、**RIPv2**（IPv4）、**RIPng**（IPv6，本課程不討論）。

| | RIPv1 | RIPv2 |
|---|---|---|
| 位址型態 | classful（不帶遮罩） | classless（帶遮罩，支援 VLSM/CIDR） |
| 傳送方式 | broadcast `255.255.255.255` | multicast `224.0.0.9` |
| 現況 | 不要用 | 要用 RIP 就用它 |

RIPv1 因為不帶遮罩，把 `10.1.1.0/24` 當 class A 變成 `10.0.0.0`、`172.16.192.0/18` 變成 `172.16.0.0`、`192.168.1.4/30` 變成 `192.168.1.0`。現代網路用 CIDR / VLSM，這樣完全不行。

> Broadcast 是「本地網段所有設備都收」；multicast 是「只有加入該群組的設備才收」。CCNA 只要分得出差別就好。

### `network` 指令的真面目

這是 RIP / EIGRP / OSPF 共通的重點：

1. `network` 指令的意思是「**哪些介面要啟用此協定**」，不是「我要宣告哪個網段」。
2. RIP 的 `network` 是 classful 的：輸入 `network 10.0.12.0` 會被轉成 `10.0.0.0`（class A /8），只要介面 IP 的第一個八位元是 10 就會被啟用。
3. 被啟用的介面會：找鄰居、收發路由、並且**宣告該介面實際所屬的網段**（例如 `10.0.12.0/30`，而不是 `10.0.0.0/8`）。

### 必背的 RIP 設定四件套

```
router rip
 version 2
 no auto-summary
 network <classful 網路>
```

`no auto-summary`：關掉「自動歸納成 classful 網路」，否則 172.16.1.0/28 會被當成 172.16.0.0/16 宣告出去。

### passive-interface 與預設路由

- `passive-interface <介面>`（在 router mode 內下）：不再往該介面送 RIP 更新，但仍宣告該介面的網段。給「後面沒有路由器鄰居」的介面（例如接 LAN 的口）。
- `default-information originate`：在 RIP 中產生一條預設路由 `0.0.0.0/0` 通告給 RIP 鄰居。多數 Cisco IOS 版本下，RIP 的這個指令**不要求**本機路由表先有預設路由（這點與 OSPF 不同，OSPF 要有預設路由才通告，除非加 `always`）；實際行為依 IOS 版本而異，以官方文件為準。
- `maximum-paths <1-32>`：ECMP 最大條數；RIP 預設 **4**。
- `distance <1-255>`：改該協定的 AD。

## 指令與輸出

```
R1(config)# router rip
R1(config-router)# version 2
R1(config-router)# no auto-summary
R1(config-router)# network 10.0.0.0
R1(config-router)# network 172.16.0.0
R1(config-router)# passive-interface GigabitEthernet2/0
R1(config-router)# default-information originate
```

```
R1# show ip protocols
Routing Protocol is "rip"
  Sending updates every 30 seconds, next due in 12 seconds
  Default version control: send version 2, receive version 2
    Interface             Send  Recv  Triggered RIP  Key-chain
    GigabitEthernet0/0    2     2
    GigabitEthernet1/0    2     2
  Automatic network summarization is not in effect
  Maximum path: 4
  Routing for Networks:
    10.0.0.0
    172.16.0.0
  Passive Interface(s):
    GigabitEthernet2/0
  Routing Information Sources:
    Gateway         Distance      Last Update
    10.0.12.2            120      00:00:08
    10.0.13.2            120      00:00:12
  Distance: (default is 120)
```

R4 的路由表中 RIP 路由與預設路由：

```
Gateway of last resort is 10.0.34.1 to network 0.0.0.0

R*   0.0.0.0/0 [120/2] via 10.0.34.1, 00:00:07, FastEthernet2/0
                [120/2] via 10.0.24.1, 00:00:07, GigabitEthernet0/0
R    172.16.1.0/28 [120/2] via 10.0.34.1, 00:00:07, FastEthernet2/0
                   [120/2] via 10.0.24.1, 00:00:07, GigabitEthernet0/0
```

兩條 metric 同為 2，所以 ECMP，**即使其中一條是 FastEthernet 比較慢**，RIP 也不在乎。（具體 IP、介面僅為示意，欄位格式為真實 IOS 格式。）

## 考試會怎麼考

1. **RIPv1 vs v2**：broadcast vs multicast `224.0.0.9`；classful vs classless。
2. **hop count 上限 15**；metric 16 = 不可達。
3. **`network` 不是宣告網段**，而是選介面。`network 10.0.0.0` 會把所有 10.x.x.x 的介面都開起來。
4. **default-information originate** 要在 router config mode 內，下在連往外部（ISP）的邊界路由器上，其他 RIP 路由器才會學到預設路由。不要和 OSPF 的前提搞混（OSPF 需要本機已有預設路由，除非加 `always`）。
5. **RIP 不看頻寬**：給你兩條不同速度、同 hop 的路，RIP 會 ECMP。

## Exam Keywords

| English term | 中文 | One-line definition (exam wording) |
|---|---|---|
| RIP | 路由資訊協定 | Routing Information Protocol, a distance vector IGP that uses hop count as its metric. |
| hop count | 躍點數 | RIP metric: the number of routers to the destination; 16 means unreachable. |
| RIPv2 | RIP 第 2 版 | Classless version of RIP that includes subnet masks and multicasts updates to 224.0.0.9. |
| passive-interface | 被動介面 | Stops sending routing protocol messages out an interface while still advertising its network. |
| default-information originate | 通告預設路由 | Advertises the router's default route to its routing protocol neighbors. |
| auto-summary | 自動歸納 | Summarizes advertised networks to classful boundaries; should be disabled with no auto-summary. |

## 記憶口訣

- RIP：**1-5-30-120**。最大 hop **15**、更新 **30** 秒、AD **120**。
- 多播位址：RIPv2 是 **9**（224.0.0.**9**），EIGRP 是 **10**（224.0.0.**10**）。

## Check-in

**Q1.** Router R1's `GigabitEthernet2/0` connects to an end-user LAN with no other routers. How do you stop R1 from sending RIP updates out `G2/0` while still advertising the LAN subnet to RIP neighbors?
- A. Remove the LAN from the `network` command
- B. Configure `passive-interface GigabitEthernet2/0` under `router rip`
- C. Configure `shutdown` on `GigabitEthernet2/0`
- D. Configure `no auto-summary` under `router rip`

**Q2.** Why should `no auto-summary` be configured when running RIPv2 in a modern VLSM network?
- A. To enable multicast address `224.0.0.9`
- B. To prevent RIPv2 from automatically summarizing subnets to classful network boundaries across major network borders
- C. To increase the maximum hop count beyond 15
- D. To reduce RIP's Administrative Distance from 120 to 110

**Q3.** RIP learns two paths to `10.9.0.0/16`: Path A crosses 3 hops over 10 Gbps links, and Path B crosses 3 hops over 10 Mbps links. How does RIP install these routes?
- A. Only Path A is installed because 10 Gbps has higher bandwidth
- B. Both paths are installed for ECMP because RIP uses hop count only and both have a metric of 3
- C. Only Path B is installed
- D. Both paths are marked unreachable

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：R1 的 `G2/0` 接終端 LAN（沒有其他路由器），如何停止從 `G2/0` 送出 RIP 更新卻仍宣告該 LAN 網段？
解析：在 `router rip` 下設定 **`passive-interface GigabitEthernet2/0`**；若直接移除 `network` 該網段就不會被宣告了。

**Q2 答案：B。**
中文大意：在現代 VLSM 網路跑 RIPv2 為何應設定 `no auto-summary`？
解析：關閉自動歸納至 classful 邊界，確保 RIPv2 宣告真實的子網路與遮罩（支援 VLSM/CIDR）。

**Q3 答案：B。**
中文大意：RIP 學到兩條都是 3 hop 的路徑（一條 10 Gbps、一條 10 Mbps），路由器會怎麼處理？
解析：RIP 只看 **hop count**、完全不管頻寬；兩條 metric 都是 3，因此雙雙裝進路由表執行 **ECMP**！

**答錯引導：** Q3 若選 A，提醒「RIP 是只數路口數、不管車道寬窄的老協定！」
<!-- /AI-ONLY -->

## 來源

- RFC 2453 — RIP Version 2（UDP 520、multicast `224.0.0.9`、hop count 上限 15 / 16 不可達、Update 30s / Invalid 180s / Flush 240s）：https://datatracker.ietf.org/doc/html/rfc2453
- Cisco IOS IP Routing: RIP Configuration Guide（`version 2`、`no auto-summary`、`passive-interface`、`default-information originate`）：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/iproute_rip/configuration/15-mt/irr-15-mt-book/irr-cfg-info-prot.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 3.1）：https://learningnetwork.cisco.com/s/ccna-exam-topics
- Cisco IOS `timers basic` 指令參考（update 30 / invalid 180 / holddown 180 / flush 240 預設值）：https://cisco.com/E-Learning/bulk/public/tac/cim/cib/using_cisco_ios_software/cmdrefs/timers_basic.htm
