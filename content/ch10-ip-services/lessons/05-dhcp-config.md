---
id: ch10-l05
title: 把路由器變成櫃台：DHCP server、relay 與 client 設定
days: [39]
videos: [hzkleGAC2_Y, cgMsoIQB9Wk]
exam: [4.3, 4.6]
xp: 10
---

# 把路由器變成櫃台：DHCP 設定

## 故事鉤子

叮！機房裡 R1 閒閒沒事，Rooty 點名：「你，R1，今天兼任櫃台。192.168.10.0/24 的新同事都歸你發位址。還有，**不准把閘道和印表機的位址發出去**，上次有人拿到 .1，整層樓斷網。」

## 比喻

叮！Cisco 路由器當 DHCP server，就像旅館經理拿到一份房間表：

- `ip dhcp excluded-address`：貼上「**保留房，不對外開放**」的紙條（給閘道、伺服器、印表機）。
- `ip dhcp pool`：一份**房型說明書**（網段、閘道、DNS、租期）。
- `ip helper-address`：分館櫃台的**對講機**，旅客喊話，它幫你打電話到總館。

比喻在此為止：`ip helper-address` 不是單純「傳話」，而是路由器把 client 的廣播改成**單播**、在 giaddr 欄位填入自己面向 client 的介面位址，再送往 server；而且 `excluded-address` 只是「不發放」，不保證那些位址真的有人在用，衝突時 IOS 會記在 `show ip dhcp conflict`。

## 正式說明

### 三種角色

| 角色 | 在哪設 | 重點指令 |
|---|---|---|
| **DHCP server** | global config + pool | `ip dhcp excluded-address`、`ip dhcp pool`、`network`、`default-router`、`dns-server`、`lease` |
| **DHCP relay agent** | **面向 client 的介面** | `ip helper-address <DHCP server IP>` |
| **DHCP client** | 要自動取得 IP 的介面 | `ip address dhcp` |

### Server 設定要點

1. `ip dhcp excluded-address 低位 [高位]`：**不要發出去**的位址範圍（可有多條）。這行不是必要，但**強烈建議**，否則可能把閘道、伺服器的位址發給別人。
2. `ip dhcp pool 名稱`：每個要服務的子網一個 pool。
3. `network 網段 遮罩/前綴`：pool 發放的範圍；兩種寫法都可：`255.255.255.0` 或 `/24`。
4. `default-router`（預設閘道）、`dns-server`（可寫多個）、`domain-name`、`lease 天 時 分`（例如 `lease 0 5 30` = 5 小時 30 分；`lease infinite` 永久，不建議）。
5. 預設租期是 **1 天**。
6. Cisco 路由器的 DHCP 服務預設就是開的（`service dhcp`）；如果有人下了 `no service dhcp`，路由器會直接忽略所有 DHCP 訊息，`show ip dhcp server statistics` 會看到完全沒有收發訊息。這是 DHCP 排錯的經典陷阱。

### 範例計算（已用 Python 驗算）

網段 `192.168.10.0/24`，排除 `.1`～`.10`：

- 可用主機位址 254 個（.1～.254），排除 10 個，**可發放 244 個**。
- **第一個被發出的位址是 `192.168.10.11`**。
- 若網段改成 `172.16.5.0/26`（遮罩 `255.255.255.192`）並排除 `.1`～`.5`：可用 62 個，排除 5 個，剩 57 個，第一個發出的是 `172.16.5.6`。

### Relay 要點

- `ip helper-address` 設在**面向 client 的那個介面**（不是面向 server 的）。
- 路由器必須**有路由**能到 DHCP server。
- 這個指令預設也會轉發其他幾種 UDP 廣播服務（Cisco 文件列出 Time 37、TACACS 49、DNS 53、BOOTP/DHCP 67/68、TFTP 69、NetBIOS name 137/datagram 138 等），不只 DHCP；CCNA 只需記得它是設 relay 的指令。
- 遠端子網也可以由路由器 R1 當 server 發放：R1 上建立與**遠端 relay 介面同網段**的 pool，R2 在該介面設 `ip helper-address` 指向 R1 即可。

- 在 Packet Tracer 練習時，ARP 較慢，PC 的 `ipconfig /renew` 可能要多下幾次才拿得到位址；Pool 沒有 `dns-server`/`default-router` 時 client 只拿到 IP 與遮罩（lab 中連接 R1 與 R2 的 /30 pool 就只有 `network`）。

### Client 設定

在介面下 `ip address dhcp`，路由器就會送 Discover 去要位址。罕見，常用在連 ISP 的介面。

## 指令與輸出

**R1 當 DHCP server（LAN：192.168.10.0/24）**

```
R1(config)#ip dhcp excluded-address 192.168.10.1 192.168.10.10
R1(config)#ip dhcp pool LAN10
R1(dhcp-config)#network 192.168.10.0 255.255.255.0
R1(dhcp-config)#default-router 192.168.10.1
R1(dhcp-config)#dns-server 198.51.100.53
R1(dhcp-config)#domain-name lab.example
R1(dhcp-config)#lease 0 5 30
R1(dhcp-config)#exit
```

PC1 取得位址後，在 R1 上驗證：

```
R1#show ip dhcp binding
Bindings from all pools not associated with VRF:
IP address      Client-ID/              Lease expiration        Type
                Hardware address/
                User name
192.168.10.11   0100.5056.8100.01       Dec 27 2020 08:25 PM    Automatic
```

其他有用的檢查指令：`show run | section dhcp`（快速看所有 pool 設定）、`show ip dhcp pool`（Total/Leased addresses）、`show ip dhcp conflict`（位址衝突記錄）、`show ip dhcp server statistics`。

**R2 當 DHCP relay（client 在 R2 的 g0/1，DHCP server 是 192.168.20.10）**

```
R2(config)#interface gigabitEthernet0/1
R2(config-if)#ip address 192.168.30.1 255.255.255.0
R2(config-if)#ip helper-address 192.168.20.10
R2(config-if)#no shutdown
```

```
R2#show ip interface gigabitEthernet0/1
GigabitEthernet0/1 is up, line protocol is up
  Internet address is 192.168.30.1/24
  Broadcast address is 255.255.255.255
  Address determined by setup command
  Helper address is 192.168.20.10
  ...
```

**R3 當 DHCP client**

```
R3(config)#interface gigabitEthernet0/0
R3(config-if)#ip address dhcp
R3(config-if)#no shutdown
```

```
R3#show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     192.168.30.55   YES DHCP   up                    up
```

`Method` 欄位顯示 `DHCP`，代表這個位址是動態取得的（手動設定的會顯示 `manual`）。

## 考試會怎麼考

1. **`ip helper-address` 設在哪、填誰？** 設在**面向 DHCP client** 的介面；填 **DHCP server** 的 IP。陷阱：設在面向 server 的介面，或填成 client 的位址。
2. **client 指令是 `ip address dhcp`**，不是 `ip dhcp client`。
3. **`ip dhcp excluded-address` 指的是不發放的位址**，不是「只發放」。要記得把閘道排除。
4. **`network` 指令**用「網段位址 + 遮罩」，不是範圍；不寫 `network` 的 pool 發不出位址。
5. **驗證**：server 端看 `show ip dhcp binding`；client 端 Windows 用 `ipconfig /all`，路由器 client 用 `show ip interface brief`（Method = DHCP）。
6. 租期預設 1 天；`lease 0 5 30` 是**天 時 分**，不是時分秒。

## Exam Keywords

| English term | 中文 | 一句英文定義（考試措辭）|
|---|---|---|
| `ip dhcp excluded-address` | 排除位址 | Reserves addresses (entered in global configuration mode) that the DHCP server must not assign to clients. |
| `ip dhcp pool` | DHCP 位址池 | Creates a pool and enters DHCP configuration mode; one pool per subnet served. |
| `network` | 發放網段 | Defines the subnet (address and mask or prefix length) from which addresses are leased. |
| `default-router` | 預設閘道選項 | Specifies the default gateway that DHCP clients receive. |
| `lease` | 租約時間 | Sets the lease duration in days, hours, and minutes; `lease infinite` never expires. |
| `ip helper-address` | 中繼位址 | Configured on the client-facing interface to forward DHCP broadcasts to the DHCP server's unicast address. |
| `ip address dhcp` | 介面當 DHCP client | Makes a router interface obtain its IP address from a DHCP server. |
| `show ip dhcp binding` | 查看租約綁定 | Displays the IP-to-MAC bindings of clients currently leased by the DHCP server. |
| `service dhcp` / `no service dhcp` | DHCP 服務開關 | Enabled by default; when disabled, the router ignores all DHCP messages. |

## 記憶口訣

- Server 三板斧：**排除 -> 建 pool -> 寫 network**。
- Relay 一行搞定：「**哪邊有人要，哪邊放對講機**」（面向 client 的介面）。
- `lease 天 時 分`：**「天時（天時地利）分」**，三個數字由大到小。

## Check-in

**Q1.** Host PC1 is connected to Router R1's `G0/1` interface, and the remote DHCP server is at `192.168.20.10`. Where must `ip helper-address 192.168.20.10` be configured?
- A. In R1 global configuration mode
- B. On R1's `G0/1` interface (facing PC1)
- C. On R1's WAN interface facing the DHCP server
- D. On PC1's network adapter settings

**Q2.** A Cisco router DHCP pool is configured with `network 10.10.30.0 255.255.255.0` and `ip dhcp excluded-address 10.10.30.1 10.10.30.9`. Assuming no conflicts, what is the first IPv4 address the router will lease to a client?
- A. `10.10.30.1`
- B. `10.10.30.9`
- C. `10.10.30.10`
- D. `10.10.30.11`

**Q3.** Which interface configuration command enables a Cisco router interface to obtain its IPv4 address dynamically from an upstream DHCP server?
- A. `ip dhcp client`
- B. `ip helper-address dhcp`
- C. `ip address dhcp`
- D. `service dhcp client`

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：PC1 接在 R1 的 `G0/1`，遠端 DHCP server 在 `192.168.20.10`，`ip helper-address 192.168.20.10` 要設在哪裡？
`ip helper-address` 必須設在**面向 DHCP client 的介面（`G0/1`）**，才能攔截 PC1 發出的廣播並轉成單播送到 server。

**Q2 答案：C。**
中文大意：DHCP pool 設 `network 10.10.30.0 255.255.255.0`，並排除 `.1` 到 `.9`，第一個發出的位址是多少？
可用主機從 `.1` 開始，`.1`～`.9` 被排除（可用 254 − 排除 9 = 剩 245 個），所以第一個發給 client 的是 `10.10.30.10`。

**Q3 答案：C。**
中文大意：哪個介面模式指令能讓路由器介面透過 DHCP 動態取得 IPv4 位址？
介面下 `ip address dhcp`（之後用 `show ip interface brief` 會看到 Method 欄為 `DHCP`）。其他三個指令皆不存在。

**答錯引導：** Q1 若選 C，問玩家「PC1 的 Discover 廣播是在哪個介面進到 R1 的？」
<!-- /AI-ONLY -->

## 來源

- Cisco IOS IP Addressing Services Configuration Guide — Configuring the Cisco IOS DHCP Server（預設租期 1 天、`lease` 語法、`service dhcp`）：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/ipaddr_dhcp/configuration/15-s/dhcp-15-s-book/config-dhcp-server.html
- Cisco IOS IP Application Services Configuration Guide — Configuring the Cisco IOS DHCP Relay Agent（`ip helper-address` 預設轉發的 UDP ports）：https://www.cisco.com/c/en/US/docs/ios-xml/ios/ipapp/configuration/15-1sy/iap-bph.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 4.3, 4.6）：https://learningnetwork.cisco.com/s/ccna-exam-topics
