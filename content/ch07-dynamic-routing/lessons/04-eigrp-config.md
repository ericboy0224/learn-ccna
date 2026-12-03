---
id: ch07-l04
title: EIGRP 概念、wildcard mask 與基本設定
days: [25]
videos: [N8PiZDld6Zc, ffnJ5oBIObY]
exam: [3.1, 3.2]
xp: 10
---

# EIGRP 概念、wildcard mask 與基本設定

## 故事鉤子

RIP 那條老公路旁邊，Rooty 指著一條更快的新車道：「EIGRP，Cisco 家的高級貨。收斂快、沒有 15 hop 限制，還能走多條不等速的路。」他補一句：「但設定它之前，你得先學會看懂 wildcard mask，不然 `network` 指令會讓你吃鱉。」

## 比喻

叮！Switchy 說，EIGRP 是「有進階導航的 RIP」：一樣只跟隔壁鄰居講話（所以還是 distance vector，有人叫它 advanced / hybrid DV），但它會先「打招呼確認身分」才交換路況，而且算路時同時看「最窄的路段」和「全程總延遲」，不像 RIP 只數路口數。

Wildcard mask 呢？它就像「**填寫哪幾格可以隨便填**」的表格：`0` 代表「必須一樣」，`1` 代表「隨便」。

> **比喻在此為止：** 表格的「格」是比喻，實際上 wildcard mask 是逐 **bit** 比對（32 個 bit，不是 4 格十進位數字）；EIGRP 也不是靠「打招呼」才算鄰居，而是要 AS 號碼、K 值等條件都符合。

## 正式說明

**EIGRP（Enhanced Interior Gateway Routing Protocol）** 重點：

- **Distance Vector**（進階版）IGP，由 Cisco 開發，後來公開部分規格，**實務上仍視為 Cisco 專用**。
- 用 **multicast `224.0.0.10`** 溝通（RIPv2 是 `224.0.0.9`）。
- AD：**內部 90**、**外部（external）170**。路由表代碼是 **`D`**（不是 E）。
- 沒有 15 hop 限制，反應速度比 RIP 快很多。
- **考綱提醒**：CCNA 200-301 v1.1 的 3.x 條目沒有要求設定 EIGRP（只在 3.1 路由表代碼、3.2 選路時會看到 `D` 與 AD 90），EIGRP 設定屬「相關主題也可能出現」的補充知識；OSPF 才是必須會設定的協定。
- 預設 ECMP 最多 4 條；**唯一能做 unequal-cost load balancing（不等成本負載平衡）的 IGP**。
- 要成為鄰居，**AS 號碼必須相同**（`router eigrp 100` 的 100）。

### Wildcard mask 速算

Wildcard = 把子網路遮罩 0/1 反轉。簡單算法：**每個八位元用 255 去減**。

| 前綴 | 遮罩 | Wildcard |
|---|---|---|
| /8 | 255.0.0.0 | 0.255.255.255 |
| /14 | 255.252.0.0 | 0.3.255.255 |
| /19 | 255.255.224.0 | 0.0.31.255 |
| /21 | 255.255.248.0 | 0.0.7.255 |
| /24 | 255.255.255.0 | 0.0.0.255 |
| /25 | 255.255.255.128 | 0.0.0.127 |
| /28 | 255.255.255.240 | 0.0.0.15 |
| /30 | 255.255.255.252 | 0.0.0.3 |
| /32 | 255.255.255.255 | 0.0.0.0 |

規則：`0` = 這個 bit 必須與 network 指令相符，`1` = 不管。

例：介面 IP `172.16.1.14`：

- `network 172.16.1.0 0.0.0.15` → 前 28 bit 要一樣 → **符合**。
- `network 172.16.1.0 0.0.0.7` → 前 29 bit 要一樣（.14 屬 .8–.15，不是 .0–.7）→ **不符合**。
- `network 172.16.1.8 0.0.0.7` → **符合**。
- `network 0.0.0.0 255.255.255.255` → 全部符合（實驗室偷懶用，現實不建議）。

### `network` 指令（跟 RIP 的差別）

EIGRP 的 `network` 可以帶 wildcard mask。**不帶**就當成 classful。一樣只是「選介面」，介面會宣告它自己的前綴。

### Router ID

EIGRP 與 OSPF 都有 **router ID（RID）**，一個 32-bit 數字（長得像 IP，但不一定是真實 IP）。選法順序：

1. **手動設定**（`eigrp router-id 1.1.1.1`）
2. 沒設就選**最大的 loopback 介面 IP**
3. 沒有 loopback 就選**最大的實體介面 IP**

**Loopback 介面**是路由器內部的虛擬介面，只要沒被 `shutdown` 就永遠 up/up，常用 `/32` 位址。實驗用它模擬遠端網路，之後也用來當穩定的 RID。

## 指令與輸出

R1 的設定（AS 100）：

```
R1(config)# interface loopback 0
R1(config-if)# ip address 1.1.1.1 255.255.255.255
R1(config-if)# router eigrp 100
R1(config-router)# network 10.0.12.0 0.0.0.3
R1(config-router)# network 10.0.13.0 0.0.0.3
R1(config-router)# network 1.1.1.1 0.0.0.0
R1(config-router)# no auto-summary
R1(config-router)# passive-interface loopback 0
```

`passive-interface` 對 loopback 也要下，不然路由器會白白往這個虛擬介面送 EIGRP 封包。

驗證指令：

```
R1# show ip eigrp neighbors
EIGRP-IPv4 Neighbors for AS(100)
H   Address         Interface              Hold Uptime   SRTT   RTO  Q  Seq
                                           (sec)         (ms)       Cnt Num
1   10.0.13.2       Gi0/1                    13 00:05:41    8   100  0  7
0   10.0.12.2       Gi0/0                    12 00:05:43   10   100  0  9

R1# show ip route eigrp
      2.0.0.0/32 is subnetted, 1 subnets
D        2.2.2.2 [90/130816] via 10.0.12.2, 00:05:30, GigabitEthernet0/0
D     192.168.4.0/24 [90/28672] via 10.0.12.2, 00:04:50, GigabitEthernet0/0
```

```
R1# show ip protocols
Routing Protocol is "eigrp 100"
  ...
  Automatic Summarization: disabled
  Maximum path: 4
  Routing for Networks:
    1.1.1.1/32
    10.0.12.0/30
    10.0.13.0/30
  Passive Interface(s):
    Loopback0
  Routing Information Sources:
    Gateway         Distance      Last Update
    10.0.12.2             90      00:05:30
  Distance: internal 90 external 170
```

`show ip protocols` 同時顯示：AS 號、K 值（K1=K3=1）、router ID、auto-summary 狀態、`network`、passive 介面、鄰居與 AD。這個指令對 RIP / EIGRP / OSPF 都能用，**是排錯的第一把鑰匙**。

> 輸出中的 metric 數字（如 130816）依介面頻寬與延遲而定；實際環境可能略有不同。

## 考試會怎麼考

1. **EIGRP 多播位址 224.0.0.10；AD 90 / 170；字母 D**。
2. **EIGRP 鄰居條件之一：AS 號相同**。AS 不同，永遠看不到鄰居。
3. **wildcard mask 轉換與比對**：給你介面 IP 與 `network` 指令，問會不會啟用 EIGRP。
4. **Router ID 選擇順序**：手動 > 最高 loopback > 最高實體介面（順序不能顛倒）。
5. **`network` 指令不是宣告網段**，而是選擇要啟用的介面。
6. **EIGRP 是唯一支援 unequal-cost load balancing 的 IGP**。

## Exam Keywords

| English term | 中文 | One-line definition (exam wording) |
|---|---|---|
| EIGRP | 增強型內部閘道路由協定 | Enhanced Interior Gateway Routing Protocol, an advanced distance vector IGP using multicast 224.0.0.10. |
| AS number | 自治系統號碼 | The EIGRP process number that must match for routers to become neighbors. |
| wildcard mask | 萬用遮罩 | An inverted subnet mask where 0 bits must match and 1 bits are ignored. |
| router ID | 路由器識別碼 | A 32-bit value that identifies a router: manual setting, then highest loopback IP, then highest physical IP. |
| loopback interface | 迴路介面 | A virtual interface that is always up/up unless it is shut down. |
| AD 90 / 170 | 內部／外部 AD | EIGRP internal routes use AD 90; EIGRP external routes use AD 170. |

## 記憶口訣

- **「手、環、實」**：RID 選法順序：**手**動、loopback（**環**）、**實**體介面。
- Wildcard：**0 = 要對，1 = 隨便**。
- EIGRP 兩個 AD：**9-0 內，17-0 外**（90 / 170）。

## Check-in

**Q1.** A router interface is configured with IP address `10.1.1.77/26`. Does the EIGRP command `network 10.1.1.64 0.0.0.63` activate EIGRP on this interface?
- A. Yes, because `10.1.1.77` falls inside `10.1.1.64`–`10.1.1.127`
- B. No, because `0.0.0.63` only matches `/25`
- C. No, because EIGRP requires subnet mask `255.255.255.192` instead of a wildcard
- D. Yes, only if the AS number is 64

**Q2.** What is the wildcard mask equivalent to a `/22` prefix length (`255.255.252.0`)?
- A. `0.0.2.255`
- B. `0.0.3.255`
- C. `0.0.4.255`
- D. `0.3.255.255`

**Q3.** A router has `Loopback0` = `3.3.3.3/32`, `Gi0/0` = `10.0.0.9/30`, and `Gi0/1` = `192.168.1.1/24` (all up/up), with no manually configured Router ID. Which value does EIGRP select as its Router ID?
- A. `192.168.1.1`
- B. `10.0.0.9`
- C. `3.3.3.3`
- D. `0.0.0.0`

<!-- AI-ONLY -->
**Q1 答案：A。**
中文大意：介面 IP 為 `10.1.1.77/26`，下 `network 10.1.1.64 0.0.0.63` 會在此介面啟用 EIGRP 嗎？
解析：會！wildcard `0.0.0.63` 對應 `/26`（區塊大小 64），涵蓋 `10.1.1.64`–`10.1.1.127`，`77` 落在範圍內。

**Q2 答案：B。**
中文大意：`/22`（`255.255.252.0`）對應的 wildcard mask 為何？
解析：`255.255.255.255 − 255.255.252.0 = 0.0.3.255`。

**Q3 答案：C。**
中文大意：路由器無手動 RID，有 `Lo0 = 3.3.3.3`、`Gi0/0 = 10.0.0.9`、`Gi0/1 = 192.168.1.1`，EIGRP 會選哪個當 Router ID？
解析：`3.3.3.3`！RID 優先順序為「手動 > 最高 Loopback IP > 最高實體介面 IP」，只要有 up 的 Loopback 就會優先選 Loopback，即使實體介面 IP 較大。

**答錯引導：** Q3 若選 A，複習口訣「手、環、實」——Loopback（環）永遠贏過實體介面！
<!-- /AI-ONLY -->

## 來源

- RFC 7868 — Cisco's Enhanced Interior Gateway Routing Protocol (EIGRP)（multicast `224.0.0.10`、AS 匹配、AD 90/170）：https://datatracker.ietf.org/doc/html/rfc7868
- Cisco IOS IP Routing: EIGRP Configuration Guide（`router eigrp`、`network` wildcard、`eigrp router-id`、`passive-interface`）：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/iproute_eigrp/configuration/15-mt/ire-15-mt-book/ire-wid-met.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 3.1, 3.2；EIGRP 設定不在 v1.1 條目內）：https://learningnetwork.cisco.com/s/ccna-exam-topics
