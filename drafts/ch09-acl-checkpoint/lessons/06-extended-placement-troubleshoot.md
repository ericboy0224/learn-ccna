---
id: ch09-l06
title: Extended ACL 實戰：放對位置、排錯、守住 VTY
days: [35]
videos: [dUttKY_CNXE, 1cuMzWBrEYs]
exam: [5.6]
xp: 10
---

## 故事鉤子

城裡第二批需求來了：`172.16.2.0/24` 不能碰 PC1、不能上 SRV2 的網頁；`172.16.1.0/24` 不能用 SRV1 的 DNS。Rooty 把圖攤開：「Standard ACL 站目的地。這次是 Extended，你覺得守衛該站哪？」Switchy 搶答：「叮！站在**壞人還沒出門**的地方，省得封包白跑一趟。」

## 比喻

叮！Extended ACL 像**在便利店門口就把不能帶的東西攔下來**，不用等貨物運到倉庫門口才退回。規則寫得越精確，越不怕誤傷無辜，所以敢站在最前線——**靠近來源**。

## 正式說明

**放置原則（和 Standard 相反）**

| | Standard ACL | Extended ACL |
|---|---|---|
| 比對欄位 | 只有來源 IP | 協定、來源/目的 IP 與 port… |
| 放哪 | **靠近目的地** | **靠近來源** |
| 原因 | 不精確，靠近來源會誤擋 | 夠精確，越早丟越省頻寬與 CPU |

```
PC1 172.16.1.1 ┐
PC2 172.16.1.2 ┴ g0/0 ┐
                        R1 g0/2 ══ 203.0.113.0/30 ══ R2 ─┬─ SRV1 192.168.1.100 (DNS)
PC3 172.16.2.1 ┬ g0/1 ──┘                                 └─ SRV2 192.168.2.100 (Web)
PC4 172.16.2.2 ┘
```

**排錯思路（ACL 沒按預期運作時）**

| 症狀 | 檢查 |
|---|---|
| 完全沒效果 | `show ip interface g0/1` 看 `Inbound/Outgoing access list`；是否忘了 `ip access-group`、名稱打錯（名稱區分大小寫；套用不存在的 ACL 等於**不過濾**） |
| 匹配次數一直是 0 | 方向（in/out）或介面套錯；封包根本沒經過 |
| 全部被擋 | 漏了結尾 `permit ip any any`（implicit deny） |
| 該擋的沒擋 | 上面有更早的 permit 命中；協定寫成 UDP 而非 TCP；來源/目的寫反 |
| 路由鄰居突然斷 | Inbound ACL 的 implicit deny 擋掉了 OSPF/EIGRP 封包 |

**進階關鍵字**

- `established`：只用在 TCP，匹配帶有 **ACK 或 RST** 旗標的封包（也就是「回程流量」）。常用於「內部可以連出去，外部只能回覆」。但它是**無狀態**的過濾，不等於真的防火牆。
- `log`：加在 ACE 結尾，命中時送出 syslog 訊息。
- **`access-class`**：把 ACL 套在 **VTY 線路**（遠端登入），控制「誰能 Telnet/SSH 進這台設備」。**不是** `ip access-group`。

## 指令與輸出

R1 上的 ACL（都在 **靠近來源** 的 inbound）：

```
R1(config)# ip access-list extended 100
R1(config-ext-nacl)# deny udp 172.16.1.0 0.0.0.255 host 192.168.1.100 eq 53
R1(config-ext-nacl)# deny tcp 172.16.1.0 0.0.0.255 host 192.168.1.100 eq 53
R1(config-ext-nacl)# permit ip any any
R1(config-ext-nacl)# exit
R1(config)# ip access-list extended 101
R1(config-ext-nacl)# deny ip 172.16.2.0 0.0.0.255 host 172.16.1.1
R1(config-ext-nacl)# deny tcp 172.16.2.0 0.0.0.255 host 192.168.2.100 eq www
R1(config-ext-nacl)# deny tcp 172.16.2.0 0.0.0.255 host 192.168.2.100 eq 443
R1(config-ext-nacl)# permit ip any any
R1(config-ext-nacl)# exit
R1(config)# interface g0/0
R1(config-if)# ip access-group 100 in
R1(config-if)# interface g0/1
R1(config-if)# ip access-group 101 in
R1(config-if)# end
R1# show ip interface g0/1 | include access list
  Outgoing access list is not set
  Inbound  access list is 101
R1# show access-lists 101
Extended IP access list 101
    10 deny ip 172.16.2.0 0.0.0.255 host 172.16.1.1 (4 matches)
    20 deny tcp 172.16.2.0 0.0.0.255 host 192.168.2.100 eq www (2 matches)
    30 deny tcp 172.16.2.0 0.0.0.255 host 192.168.2.100 eq 443
    40 permit ip any any (31 matches)
```

PC3 ping PC1 被擋、ping PC2 可通；PC1 ping PC3 的請求能出去，但 PC3 的回覆回到 g0/1 時命中第 10 條，所以雙向都不通。

**守住 VTY 與 log 例子**

```
R1(config)# ip access-list standard MGMT_ONLY
R1(config-std-nacl)# permit host 172.16.1.1
R1(config-std-nacl)# exit
R1(config)# line vty 0 4
R1(config-line)# access-class MGMT_ONLY in
R1(config-line)# transport input ssh

R1(config)# ip access-list extended 101
R1(config-ext-nacl)# deny tcp 172.16.2.0 0.0.0.255 host 192.168.2.100 eq www log
%SEC-6-IPACCESSLOGP: list 101 denied tcp 172.16.2.1(49152) -> 192.168.2.100(80), 1 packet
```
log 訊息的細節依 IOS 版本略有差異。

## 考試會怎麼考

- **陷阱 1**：Extended 靠近**來源**、Standard 靠近**目的地**（最愛考，也最愛搞混）。
- **陷阱 2**：`access-class` 管「進入路由器本身的遠端登入」；`access-group` 管「穿越路由器的流量」。
- **陷阱 3**：ACL 不過濾路由器自己發出的封包。
- **陷阱 4**：`established` 只比對 ACK/RST，並非真的追蹤連線狀態。
- **陷阱 5**：選兩個的題型：「ACL 沒生效，怎麼修」常見答案是套錯方向 + 協定寫錯（TCP/UDP）。
- **陷阱 6**：Inbound ACL 沒放行 OSPF（協定 89）會害鄰居斷線。

## 記憶口訣

**「Standard 站終點，Extended 站起點。」**
**「group 管過路，class 管登門。」**

## Check-in

**Q1.** 要擋 `172.16.2.0/24` 到 SRV2 的 HTTP，Extended ACL 最適合套在哪個介面和方向？

**Q2.** 寫出讓只有 `10.9.9.0/24` 能 SSH/Telnet 進路由器的設定。

**Q3.** ACL 101 套用後，`show access-lists` 顯示 `deny ... eq www` 一直是 0 matches，但使用者說網頁還是被擋。可能原因？

<!-- AI-ONLY -->
**Q1 答案：** R1 g0/1 inbound（靠近來源）。

**Q2 答案：**
```
ip access-list standard VTY_IN
 permit 10.9.9.0 0.0.0.255
line vty 0 4
 access-class VTY_IN in
```
（建議再加 `transport input ssh`）。

**Q3 答案：** 網頁是被別的規則擋的，例如更上面的 `deny ip ...` 先命中，或下面的 HTTPS（443）、或別的設備上的 ACL；deny www 這條根本沒被比對到。看其他 ACE 的 matches 即可確認。
<!-- /AI-ONLY -->
