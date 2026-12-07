---
id: ch02-l05
title: 算網路範圍，再替路由器介面設 IP
days: [8]
videos: [FiAatRd84XI, e1jbvyMeS5I]
exam: [1.6, 1.7, 1.10]
xp: 10
---

## 故事鉤子

乙太街盡頭有一座路由器 R1，三個介面像三扇大門通往三條街：一條 Class A、一條 Class B、一條 Class C。但門牌都還空著，三扇門都貼著「封閉中」。Rooty：「先算清楚每條街的第一戶和最後一戶，再去貼門牌。」

## 比喻

叮！一個網路就像**一整排編號的信箱**：

- 第一個信箱（主機位元全 0）是「這排信箱的名字」，不能住人 → Network address。
- 最後一個信箱（主機位元全 1）是「公布欄」，貼在上面大家都看得到 → Broadcast address。
- 中間才是住戶。第一戶 = 網路位址 + 1，最後一戶 = 廣播位址 − 1。

## 正式說明

**可用主機數 = 2^N − 2**（N 是主機位元數）。

| Class | 網路例子 | N | 位址總數 | 可用主機 | 第一個可用 | 最後可用 | 廣播 |
|---|---|---|---|---|---|---|---|
| A /8 | `10.0.0.0` | 24 | 16,777,216 | 16,777,214 | 10.0.0.1 | 10.255.255.254 | 10.255.255.255 |
| B /16 | `172.16.0.0` | 16 | 65,536 | 65,534 | 172.16.0.1 | 172.16.255.254 | 172.16.255.255 |
| C /24 | `192.168.1.0` | 8 | 256 | 254 | 192.168.1.1 | 192.168.1.254 | 192.168.1.255 |

**用 classful 規則算一個位址所在網路**：例 `129.221.23.13`（Class B，/16）→ 保留前兩個 octet、後兩個歸零 → 網路 `129.221.0.0`；廣播 `129.221.255.255`；第一個 `129.221.0.1`；最後 `129.221.255.254`；可用 65,534。

**補充（考綱 1.7，逐字稿較後面才深入）：Private IPv4 與 APIPA**

| 類型 | 範圍 | 說明 |
|---|---|---|
| Private（RFC 1918） | `10.0.0.0/8`（10.0.0.0–10.255.255.255）、`172.16.0.0/12`（172.16.0.0–**172.31**.255.255）、`192.168.0.0/16`（192.168.0.0–192.168.255.255） | 私有位址，不能直接在 Internet 路由，需 NAT 才能上網 |
| APIPA（Automatic Private IP Addressing） | `169.254.0.0/16` | 電腦向 DHCP 要不到位址時，自己幫自己指派的位址；看到 169.254.x.x 通常代表「DHCP 失敗」 |
| Loopback | `127.0.0.0/8` | 本機自測 |

注意：`172.16.0.0/12` 的 **12** 讓範圍只到 172.31，所以 `172.32.0.0` 與 `172.15.255.255` 都**不是**私有位址。

**Cisco 路由器介面狀態（`show ip interface brief`）**：

- **Status 欄**＝ Layer 1：`up` 表示介面啟用、有線、對端也正常；`administratively down` 表示被 `shutdown` 關掉。
- **Protocol 欄**＝ Layer 2：Ethernet 是否正常運作。
- **Method**：`manual` 表示手動設定，`unset` 表示沒設。**OK?** 欄本章先不用管，常見輸出都是 YES。
- **路由器介面預設是 `shutdown`**，要手動 `no shutdown`；（交換器介面預設不是 shutdown，下一個 lesson 會看到）。
- 不會出現「Status down 但 Protocol up」；反過來（status up、protocol down）可能發生，例如 Layer 2 設定不一致。

## 指令與輸出

`do` 可在設定模式下執行 privileged EXEC 的 show 指令。

```
Router>enable
Router#configure terminal
Enter configuration commands, one per line.  End with CNTL/Z.
Router(config)#hostname R1
R1(config)#interface gigabitethernet 0/0
R1(config-if)#ip address 15.255.255.254 255.0.0.0
R1(config-if)#description ## to SW1 ##
R1(config-if)#no shutdown
R1(config-if)#
*Mar  1 00:05:12.123: %LINK-3-UPDOWN: Interface GigabitEthernet0/0, changed state to up
*Mar  1 00:05:13.123: %LINEPROTO-5-UPDOWN: Line protocol on Interface GigabitEthernet0/0, changed state to up
R1(config-if)#interface g0/1
R1(config-if)#ip address 182.98.255.254 255.255.0.0
R1(config-if)#description ## to SW2 ##
R1(config-if)#no shutdown
R1(config-if)#interface g0/2
R1(config-if)#ip address 201.191.20.254 255.255.255.0
R1(config-if)#description ## to SW3 ##
R1(config-if)#no shutdown
R1(config-if)#end
R1#show ip interface brief
Interface                  IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0         15.255.255.254  YES manual up                    up
GigabitEthernet0/1         182.98.255.254  YES manual up                    up
GigabitEthernet0/2         201.191.20.254  YES manual up                    up
GigabitEthernet0/3         unassigned      YES unset  administratively down down
R1#show interfaces description
Interface                      Status         Protocol Description
Gi0/0                          up             up       ## to SW1 ##
Gi0/1                          up             up       ## to SW2 ##
Gi0/2                          up             up       ## to SW3 ##
Gi0/3                          admin down     down
R1#write
Building configuration...
[OK]
```

`show interfaces g0/0` 的前幾行（重點是第一行的 up/up、BIA 與 Internet address）：

```
R1#show interfaces g0/0
GigabitEthernet0/0 is up, line protocol is up
  Hardware is CN Gigabit Ethernet, address is 0c1b.8444.f000 (bia 0c1b.8444.f000)
  Description: ## to SW1 ##
  Internet address is 15.255.255.254/8
  MTU 1500 bytes, BW 1000000 Kbit/sec, DLY 10 usec,
     reliability 255/255, txload 1/255, rxload 1/255
  ...
```

BIA（Burned-In Address）是燒錄的 MAC，可以用指令改掉另一個 address，所以 `address is` 與 `(bia ...)` 可能不同。

## 考試會怎麼考

1. **給一個 IP，求網路位址／廣播／第一個與最後一個可用位址／最大主機數**：先判斷 Class，再套前綴。
2. **介面狀態判讀**：`administratively down / down` → 忘了 `no shutdown`；`up / down` → Layer 2 有問題；`down / down` → 沒接線或對端關閉。
3. **`show ip interface brief` 的 Status 是 Layer 1、Protocol 是 Layer 2**，這是常見選擇題。
4. **ip address 要寫遮罩（255.255.0.0）而不是 /16**。
5. 陷阱：172.16.0.0–172.31.255.255 才是私有；APIPA 是 169.254.0.0/16，不是 192.168.x.x。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| Usable hosts | 可用主機數 | 2^N - 2, where N is the number of host bits. |
| Private IPv4 address | 私有 IPv4 位址 | RFC 1918 ranges 10.0.0.0/8, 172.16.0.0/12 and 192.168.0.0/16, not routable on the Internet. |
| APIPA | 自動私有 IP 定址 | 169.254.0.0/16 addresses a host assigns itself when it cannot obtain one from DHCP. |
| show ip interface brief | 簡要介面狀態 | Shows each interface's IP address, Layer 1 status and Layer 2 protocol state. |
| administratively down | 管理性關閉 | The interface was disabled with the shutdown command. |
| no shutdown | 啟用介面 | The interface command that enables an interface. |
| description | 介面描述 | An optional text label configured on an interface. |
| copy running-config startup-config | 儲存設定 | Saves the running configuration to NVRAM (also write or write memory). |

## 記憶口訣

「**頭加一、尾減一**」：第一戶 = 網路位址 + 1，最後一戶 = 廣播 − 1。
私有三兄弟：**10、172.16–31、192.168**。看到 **169.254** 就想「DHCP 掛了」。

## Check-in

**Q1.** A host has the address `155.200.201.141` on a classful network. What are the network address, broadcast address, and number of usable hosts?

**Q2.** `show ip interface brief` shows a router interface as `administratively down / down`. Which command fixes it, and in which mode?
A. `no shutdown` in global configuration mode
B. `no shutdown` in interface configuration mode
C. `enable` in user EXEC mode
D. `ip address` in privileged EXEC mode

**Q3.** Which address is a private IPv4 address?
A. 172.32.1.1　B. 172.20.1.1　C. 169.254.3.3　D. 11.0.0.1

<!-- AI-ONLY -->
**Q1** 答案：Class B → 網路 155.200.0.0；廣播 155.200.255.255；可用 65,534。
中文大意：155.200.201.141 所在 classful 網路的網路位址、廣播位址與可用主機數？
**Q2** 答案：B。進入 `interface g0/0` 後輸入 `no shutdown`。
中文大意：介面顯示 administratively down/down，用什麼指令、在哪個模式修？
**Q3** 答案：B。私有範圍 172.16.0.0–172.31.255.255（RFC 1918）；A 超出；C 是 APIPA（169.254.0.0/16，link-local，不是 RFC 1918）；D 是公網位址。
中文大意：哪個是 private IPv4？
<!-- /AI-ONLY -->

## 來源

- Private IPv4 範圍（逐字稿沒有，外部補充）：RFC 1918 — https://www.rfc-editor.org/rfc/rfc1918
- APIPA／IPv4 link-local 169.254.0.0/16：RFC 3927 — https://www.rfc-editor.org/rfc/rfc3927
- 考綱條目 1.6、1.7、1.10：Cisco CCNA 200-301 Exam Topics — https://learningnetwork.cisco.com/s/ccna-exam-topics
