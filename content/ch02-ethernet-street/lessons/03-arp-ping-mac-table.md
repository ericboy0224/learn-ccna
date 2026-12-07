---
id: ch02-l03
title: ARP、ping 與 MAC address table 指令
days: [6]
videos: [5q1pqdmdPjo, Ig0dSaOQDI8]
exam: [1.13, 1.10]
xp: 10
---

## 故事鉤子

PC1 想寄信給 PC3，但使用者只輸入了 IP「192.168.1.3」，信封上的 MAC 位址欄卻是空的。交換器是 Layer 2 設備，只認 MAC，不認 IP。誰能幫 PC1 查到 PC3 的 MAC？Switchy 敲敲桌子：「叮！該請 ARP 出場了。」

## 比喻

叮！ARP 就像在**大辦公室拿起擴音器喊**：「請問 192.168.1.3 是誰？請回報你的座位（MAC）！」所有人都聽到（Broadcast），只有真正的 192.168.1.3 站起來，**直接走到你桌邊小聲回答**（Unicast）。問完你把答案寫在便利貼上（ARP table），下次就不用再喊了。

## 正式說明

**ARP（Address Resolution Protocol，位址解析協定）**：已知 Layer 3 位址（IP），想知道 Layer 2 位址（MAC）。兩個訊息：

| 訊息 | 傳送方式 | 目的 MAC |
|---|---|---|
| ARP Request | **Broadcast** | `FFFF.FFFF.FFFF`（Ethernet Type `0x0806`） |
| ARP Reply | **Unicast** | 發出 request 的那台 PC |

流程（PC1 → PC3，PC1 的 IP 192.168.1.1、PC3 的 IP 192.168.1.3）：

1. PC1 發 ARP Request（Who has 192.168.1.3? Tell 192.168.1.1），目的 MAC 是全 F。
2. 交換器照 broadcast 規則 flood；同時學到 PC1 的來源 MAC。
3. PC2、PC4 發現 IP 不是自己 → 忽略。PC3 發現是自己 → 回 ARP Reply（192.168.1.3 is at 0c2f.b06a.3900）。
4. Reply 是 unicast，交換器查表直送 PC1；PC1 把 IP↔MAC 存進 **ARP table**，再送原本的 frame。

**ping**：用 ICMP（Internet Control Message Protocol）測試「通不通」並量 round-trip time，用兩個訊息：**ICMP Echo Request**（unicast）與 **ICMP Echo Reply**（unicast）。因為 Echo Request 是 unicast，**必須先有目的 MAC**，所以 ping 之前先 ARP。這也是為什麼 Cisco 設備第一次 ping 常常「第一個封包掉了」。

- Cisco IOS 預設送 **5 個** 100-byte ICMP Echo；Windows 預設 4 個。
- `.` = 失敗（逾時）；`!` = 成功。

**Frame 最小長度**：Ethernet frame 最小 **64 bytes**（不含 Preamble/SFD）。Header + trailer 是 18 bytes，所以 payload 最少 **46 bytes**，不足就補 0（padding）。例：34-byte 的 packet 補 12 bytes；36-byte 補 10 bytes（Wireshark 會看到 20 個十六進位 `0`，每 2 個 = 1 byte）。

**MAC table 指令**（Privileged EXEC）：

| 指令 | 作用 |
|---|---|
| `show mac address-table` | 看全部（舊版 IOS 是 `show mac-address-table`） |
| `clear mac address-table dynamic` | 清掉所有 dynamic 項目 |
| `clear mac address-table dynamic address <MAC>` | 只清某個 MAC |
| `clear mac address-table dynamic interface <介面>` | 清某個介面學到的全部 |

表格四欄：**VLAN、Mac Address、Type、Ports**（VLAN 之後章節才學，預設是 1）。

## 指令與輸出

PC 的 `arp -a`（Windows／macOS／Linux 都能用）與 Cisco 的 `show arp` 是同類東西。這裡用路由器 R1 當「PC1」：

```
R1#ping 192.168.1.3
Type escape sequence to abort.
Sending 5, 100-byte ICMP Echos to 192.168.1.3, timeout is 2 seconds:
.!!!!
Success rate is 80 percent (4/5), round-trip min/avg/max = 1/2/4 ms

R1#show arp
Protocol  Address          Age (min)  Hardware Addr   Type   Interface
Internet  192.168.1.1             -   0c2f.b011.9d00  ARPA   GigabitEthernet0/0
Internet  192.168.1.3             0   0c2f.b06a.3900  ARPA   GigabitEthernet0/0
```

第一個 `.` 就是 ARP 花時間的結果。再看交換器 SW1：

```
SW1#show mac address-table
          Mac Address Table
-------------------------------------------

Vlan    Mac Address       Type        Ports
----    -----------       --------    -----
   1    0c2f.b011.9d00    DYNAMIC     Gi0/0
   1    0c2f.b06a.3900    DYNAMIC     Gi0/2
Total Mac Addresses for this criterion: 2

SW1#clear mac address-table dynamic interface GigabitEthernet0/0
SW1#show mac address-table
          Mac Address Table
-------------------------------------------

Vlan    Mac Address       Type        Ports
----    -----------       --------    -----
   1    0c2f.b06a.3900    DYNAMIC     Gi0/2
Total Mac Addresses for this criterion: 1
```

> 注意：部分平台（例如 Packet Tracer）的 `clear mac address-table dynamic` 不一定支援 `address`／`interface` 選項，以實際設備為準。

## 考試會怎麼考

1. **ARP Request 是 broadcast、ARP Reply 是 unicast。** 「哪個訊息會送給區網所有主機？」答 ARP Request。
2. **ping 用的兩個訊息是 ICMP Echo Request / Reply**，都是 unicast。
3. **ARP 查的是「已知 IP → 未知 MAC」**，反向不是 ARP 的工作。
4. **看輸出分辨表**：欄位是 Internet Address / Physical Address / Type → 電腦的 ARP table（`arp -a`）；VLAN / Mac Address / Type / Ports → 交換器 MAC table。
5. 陷阱：`.` 是失敗、`!` 是成功；`show mac address-table` 要在 **privileged EXEC**（`#`）才能打。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| ARP | 位址解析協定 | A protocol that discovers the MAC address that belongs to a known IP address. |
| ARP request / reply | ARP 請求／回應 | The request is a broadcast; the reply is a unicast back to the requester. |
| ARP table | ARP 表 | A host or router table that stores IP-to-MAC mappings (arp -a, show arp). |
| ICMP echo request / reply | ICMP 回聲請求／回應 | The two unicast messages used by ping to test reachability. |
| Padding | 填充 | Zero bytes added so that the Ethernet payload reaches the 46-byte minimum. |
| clear mac address-table dynamic | 清除動態 MAC | The command that removes dynamically learned entries from the MAC address table. |

## 記憶口訣

**「ARP 喊話（廣播），回話低聲（單播）」**；**「ping 兩段：Echo 去、Echo 回」**；`.` = 掉了、`!` = 到了（驚嘆號＝好消息）。

## Check-in

**Q1.** PC1 pings PC3 in the same subnet, but PC1 has no ARP entry for PC3. What is the first message PC1 sends, and what is its destination MAC address?
A. ICMP Echo Request to 0000.0000.0000
B. ARP Request to FFFF.FFFF.FFFF
C. ARP Request to PC3's MAC address
D. ICMP Echo Request to FFFF.FFFF.FFFF

**Q2.** Place these messages in the order in which they occur: ICMP Echo Reply, ARP Request, ICMP Echo Request, ARP Reply.

**Q3.** Which command clears only the dynamic MAC addresses learned on interface GigabitEthernet0/1?

<!-- AI-ONLY -->
**Q1** 答案：B。PC1 不知道 PC3 的 MAC，所以先送 ARP Request，目的 MAC 是 broadcast `FFFF.FFFF.FFFF`。
中文大意：PC1 要 ping 同網段的 PC3 但沒有 ARP 項目，第一個訊息是什麼、目的 MAC 是多少？
**Q2** 答案：ARP Request → ARP Reply → ICMP Echo Request → ICMP Echo Reply。
中文大意：把四個訊息依發生順序排列。
**Q3** 答案：`clear mac address-table dynamic interface GigabitEthernet0/1`（可寫 `gi0/1`）。常見錯：少了 `dynamic`，或介面名稱寫錯。
中文大意：只清除 Gi0/1 上學到的 dynamic MAC，用哪個指令？
<!-- /AI-ONLY -->

## 來源

- ARP：RFC 826 — https://www.rfc-editor.org/rfc/rfc826
- ICMP Echo：RFC 792 — https://www.rfc-editor.org/rfc/rfc792
- 最小 frame 64 B／payload 46 B：IEEE 802.3
