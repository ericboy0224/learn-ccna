---
id: ch03-l04
title: 封包的一生：每一跳 L2 換新衣，L3 不變
days: [12]
videos: [4YrYV2io3as, bfsEqDeHbpI]
exam: [3.2, 3.2.a, 3.3]
xp: 10
---

## 故事鉤子

PC1 要寄一封信給遠方的 PC4。信封上寫著「192.168.4.10」，可是 PC1 連隔壁的 R1 長什麼樣子（MAC address）都還不知道。Rooty：「把整趟旅程跟我說一遍，每一跳、每個位址。說錯一個，封包就迷路。」Switchy：「叮！跟著我走，這趟是『接力賽』。」

## 比喻

叮！想像國際快遞：包裹上貼著**收件人的最終地址**（L3 IP，全程不變），但每一站運送都會換一張**這一段的貨運單**（L2 frame header：這一棒由誰交給誰）。快遞員（router）到站後把舊貨運單撕掉（de-encapsulate），看包裹上的最終地址，查路線指南（routing table），再貼上新的貨運單（re-encapsulate）交給下一棒。中間的「分貨平台」（switch）只負責遞送，不會換單。

> 比喻在此為止：真實的 router 不是把「舊單子」整張換掉而已，還會把 IP header 的 TTL 減 1（並重算 checksum），這點快遞比喻看不出來；另外，下一棒是誰是靠 ARP 問出來的，不是貨運公司事先排好。

## 正式說明

### 拓樸與 MAC（用縮寫標籤示意，真實 MAC 有 12 個十六進位字元）

```
                      192.168.12.0/24             192.168.24.0/24
                   BBBB(.1)      CCCC(.2)     DDDD(.2)      EEEE(.4)
PC1 ─ SW1 ─ AAAA R1 ──g0/1──────g0/0── R2 ──g0/1────────g0/0── R4 FFFE ─ SW4 ─ PC4
192.168.1.10   g0/2(.1)                                      g0/2(.4)  192.168.4.10
 MAC 1111      192.168.1.0/24                                 192.168.4.0/24   MAC 4444
```

路由（先預設好）：R1：`192.168.4.0/24` via 192.168.12.2；R2：`192.168.4.0/24` via 192.168.24.4；R4：C 路由直連 192.168.4.0/24。（回程另有對應的 static。）

### 判斷規則：這個目的地是「同網段」還是「遠端」？

PC1 看 `192.168.4.10` 不在自己的 `192.168.1.0/24` → **遠端**，所以把封包交給 **default gateway**（R1 的 192.168.1.1）。**L3 目的仍是 PC4，但 L2 目的 MAC 是 R1 g0/2 的 MAC。**

### ARP 在路由中的角色

要建 frame，必須知道「下一個 IP」的 MAC。ARP（Address Resolution Protocol，位址解析協定）負責「IP → MAC」：

- **ARP request**：目的 MAC 是 `FFFF.FFFF.FFFF`（broadcast），問「誰是 192.168.1.1？請告訴我你的 MAC」。
- **ARP reply**：由持有該 IP 的設備 **unicast** 回覆「我是，MAC 是 AAAA」。
- 查到後存在 **ARP table / cache**，下次不用再問。
- **ARP 查的是「下一跳」的 MAC，而不是最終目的地的 MAC。** 只有最後一跳（R4 → PC4）下一跳才剛好就是目的地本人。

### 逐跳解析（第一個封包，ARP table 都是空的）

每一跳之前，發送者要先用 ARP 問下一跳的 MAC，所以第一個封包全程共會有 4 組 ARP 交換。

| 跳 | 誰送給誰 | L2 src MAC | L2 dst MAC | L3 src IP | L3 dst IP |
|---|---|---|---|---|---|
| ① | PC1 → R1（經 SW1） | 1111 | AAAA | 192.168.1.10 | 192.168.4.10 |
| ② | R1 → R2 | BBBB | CCCC | 192.168.1.10 | 192.168.4.10 |
| ③ | R2 → R4 | DDDD | EEEE | 192.168.1.10 | 192.168.4.10 |
| ④ | R4 → PC4（經 SW4） | FFFE | 4444 | 192.168.1.10 | 192.168.4.10 |

**注意看欄位：L3 兩欄從頭到尾一樣，L2 兩欄每一跳都變。** 只有第 ④ 跳，L3 目的與 L2 目的才屬於同一台設備 PC4。

每台 router 收到 frame 後的動作：

1. 檢查 frame 的目的 MAC 是自己 → 收下。
2. **de-encapsulate**：拆掉 L2 header/trailer，露出 IP packet。
3. 用**目的 IP 查 routing table**（最長前綴比對）→ 找到 next hop 與 exit interface。
4. 把 **TTL 減 1**（Time To Live，存活次數，防止封包永遠繞圈）。
5. 用 ARP table 找 next hop 的 MAC（沒有就先 ARP）。
6. **re-encapsulate**：貼上新 L2 header（src = 自己出口介面的 MAC，dst = next hop 的 MAC），送出。

### Switch 在其中做什麼？

SW1、SW4 **不會**拆封包、不會改 MAC。它們只做 Day 5-6 學過的事：學 source MAC、依 destination MAC 轉送（未知就 flood）。ARP request 因為是 broadcast，會被 flood 出去；ARP reply 是 unicast，直接送回。

### 同網段 vs 遠端：目的 MAC 差在哪？（Day 12 Lab 重點）

| 情境 | L3 目的 IP | L2 目的 MAC |
|---|---|---|
| PC1 → PC3（同一個 192.168.1.0/24） | PC3 | **PC3 本人**（不經 gateway，ARP 直接問 PC3） |
| PC1 → PC4（遠端網段） | PC4 | **default gateway（R1）**（ARP 問的是 gateway） |

兩種情況下 SW1 都只是學 source MAC、依 destination MAC 轉送，不改 frame 內容。

### 回程封包

PC4 → PC1 如果走同一條路（回程 static 已設好），因為各設備的 ARP table 已經在去程建好，**不會再出現 ARP**，直接逐跳轉送即可。（ARP 項目有逾時時間，過期才需要重問；Cisco IOS 路由器的預設 ARP timeout 是 4 小時。）

### 小總結：L2 vs L3

| | L2 (Ethernet) | L3 (IP) |
|---|---|---|
| 位址 | MAC | IP |
| 範圍 | 每一跳（同一網段內） | 端到端 |
| 路徑中是否改變 | **每一跳都重新封裝** | **不變**（TTL 會減 1；若有 NAT 另當別論，之後學） |
| 誰決定下一步 | switch 看 MAC table | router 看 routing table |

## 指令與輸出

```
R1# show ip arp
Protocol  Address          Age (min)  Hardware Addr   Type   Interface
Internet  192.168.1.1             -   0000.0000.aaaa  ARPA   GigabitEthernet0/2
Internet  192.168.1.10            1   0000.0000.1111  ARPA   GigabitEthernet0/2
Internet  192.168.12.1            -   0000.0000.bbbb  ARPA   GigabitEthernet0/1
Internet  192.168.12.2            1   0000.0000.cccc  ARPA   GigabitEthernet0/1
```

- `Age` 為 `-` 的項目是 R1 **自己**的介面（不會過期）。
- 看到下一跳 192.168.12.2 的 MAC 在表中，代表 R1 已經 ARP 過 R2。

```
SW1# show mac address-table
          Mac Address Table
-------------------------------------------

Vlan    Mac Address       Type        Ports
----    -----------       --------    -----
   1    0000.0000.1111    DYNAMIC     Gi0/1
   1    0000.0000.aaaa    DYNAMIC     Gi0/0
Total Mac Addresses for this criterion: 2
```

SW1 只學到 PC1 與 R1 g0/2 的 MAC。**它絕不會學到 PC4 的 MAC**，因為 PC4 的 frame 從頭到尾沒有出現在這個網段。

### 怎麼查「某個介面的 MAC」？（做 Lab 驗證答案用）

```
R1# show interfaces g0/2
GigabitEthernet0/2 is up, line protocol is up
  Hardware is CN Gigabit Ethernet, address is 0000.0000.aaaa (bia 00d0.ba12.3401)
...
```

- `address is` 後面是**目前使用**的 MAC；`bia`（burned-in address，出廠燒錄位址）是製造商原本燒在硬體上的 MAC。兩者通常相同，但可以在介面下用 `mac-address <MAC>` 改掉目前使用的那個（Lab 為了好記，把 MAC 改成 aaaa、bbbb 這種樣子）。`Hardware is` 那段文字會因硬體型號而異。
- Windows PC 用 `ipconfig /all`，找 Physical Address 就是 MAC。
- 模擬器（例如 Packet Tracer 的 Simulation mode）可逐步檢視每一跳的 L2／L3 欄位。

```
PC1$ ping -c 4 192.168.4.10
PING 192.168.4.10 (192.168.4.10) 56(84) bytes of data.
64 bytes from 192.168.4.10: icmp_seq=1 ttl=61 time=2.31 ms
...
```

TTL 61：Linux 預設 64，經過 R1、R2、R4 三台 router 各減 1，64 - 3 = 61。

## 考試會怎麼考

1. **經典 5 題型**：給定拓樸 + 各介面 MAC，問「封包在某條連線上時的 src/dst MAC 或 src/dst IP」。口訣：**IP 全程不變，MAC 逐跳換成「這一段的雙方」。**
2. **陷阱**：問「switch 轉送時，source MAC 是什麼？」答案仍是**原本發送端**（例如 router 出口介面 MAC），switch 不會換成自己的 MAC。
3. **PC 要去遠端網段時，ARP 查的是 default gateway 的 MAC，不是遠端目的主機。**
4. **ARP request 是 broadcast（dst `FFFF.FFFF.FFFF`），reply 是 unicast。**
5. 第一個封包通常比後續慢或第一個 ping 掉包，因為要先 ARP（Packet Tracer 實驗常見）。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| encapsulation | 封裝 | Adding headers (and trailers) around data as it moves down the layers. |
| de-encapsulation | 解封裝 | Removing the Layer 2 header and trailer to expose the packet inside. |
| ARP (Address Resolution Protocol) | 位址解析協定 | A protocol that resolves a known IP address to a MAC address on the local network. |
| ARP request / reply | ARP 請求／回應 | The request is broadcast (FFFF.FFFF.FFFF); the reply is unicast. |
| default gateway | 預設閘道 | The router a host sends traffic to when the destination is in a remote network. |
| next hop | 下一跳 | The next device to which the packet is forwarded; its MAC is used as the frame's destination. |
| broadcast MAC address | 廣播 MAC 位址 | FFFF.FFFF.FFFF, the address that all hosts on the LAN receive. |
| burned-in address (BIA) | 出廠位址 | The MAC address assigned to the interface by the manufacturer. |
| TTL (Time To Live) | 存活時間 | An IP header field decremented by 1 at each router hop. |

## 記憶口訣

**「IP 管終點，MAC 管下一步」**——IP 是寫在包裹上的地址，MAC 是這一棒的貨運單。
Router 五步：**拆、查、減、問、換**（拆 L2、查 route、減 TTL、問 ARP、換新 L2）。

## Check-in

Use the topology labels from this lesson (PC1 192.168.1.10 ... R2 g0/1 DDDD → R4 g0/0 EEEE ... PC4 192.168.4.10).

**Q1.** PC1 sends a packet to PC4. The packet travels on the link from R2 g0/1 to R4 g0/0. What are the Layer 2 destination MAC address and the Layer 3 destination IP address in this frame?

A. L2: EEEE (R4 g0/0), L3: 192.168.4.10 (PC4)　B. L2: EEEE (R4 g0/0), L3: 192.168.24.4 (R4 g0/0)　C. L2: 4444 (PC4), L3: 192.168.4.10 (PC4)　D. L2: FFFF.FFFF.FFFF, L3: 192.168.4.10 (PC4)

**Q2.** After a packet passes through R1, which statement about its source IP address is true?

A. It is changed to the IP address of the R1 egress interface　B. It remains 192.168.1.10; only the Layer 2 header is rewritten and the TTL is decremented　C. It is changed to the IP address of the next hop　D. It is removed and replaced by the destination IP address

**Q3.** PC4 must send an echo reply to PC1 for the first time. Does PC4 need to ARP before sending it?

A. Yes; PC4 broadcasts an ARP request for PC1's IP address　B. Normally no; PC4 already learned its default gateway's MAC address from R4's earlier ARP request (unless the entry has aged out)　C. No; the switch SW4 resolves the MAC address on behalf of PC4　D. Yes; PC4 must ARP for 192.168.12.1

<!-- AI-ONLY -->
**Q1** 答案：A。中文大意：封包在 R2 g0/1 到 R4 g0/0 這一段，L2 目的 MAC 與 L3 目的 IP 各是什麼？L2 目的是這一跳的下一跳 R4 g0/0（EEEE），L3 目的全程不變，仍是 PC4（192.168.4.10）。B 把 L3 與 L2 混了；C 是只有最後一跳才成立；D 是 broadcast，只用於 ARP request。

**Q2** 答案：B。中文大意：封包經過 R1 後，source IP 變了嗎？沒有，仍是 192.168.1.10。Router 只重寫 L2 header 並把 TTL 減 1。（NAT 才會改 IP，後續章節才學。）

**Q3** 答案：B。中文大意：PC4 第一次要回覆 PC1，需要先 ARP 嗎？通常不需要：PC4 收到 R4 的 ARP request 時，已學到 R4 g0/2 的 MAC（FFFE），回覆要送給 default gateway，其 MAC 已在 ARP table；若項目過期（IOS 預設 ARP timeout 14400 秒，主機依作業系統而異）才需重問 192.168.4.4。A 錯在 PC1 在遠端網段，PC 不會 ARP 遠端 IP，ARP 問的是下一跳（gateway）。
<!-- /AI-ONLY -->

## 來源

- ARP：RFC 826 — https://www.rfc-editor.org/rfc/rfc826
- IOS 預設 ARP timeout 14400 秒（4 小時）：Cisco, IP Addressing: ARP Configuration Guide — https://www.cisco.com/c/en/us/td/docs/routers/ios/config/17-x/ip-addressing/b-ip-addressing/m_arp-config-arp-0.html
- IPv4 TTL 與路由器轉送：RFC 791／RFC 1812 — https://www.rfc-editor.org/rfc/rfc1812
- TTL 範例（Linux 64、Windows 128、Cisco 255）以 `python3 -I` 驗算相減；初始 TTL 值屬作業系統預設，實務可能不同。
