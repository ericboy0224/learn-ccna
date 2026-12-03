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

> 比喻在此為止：「靠近來源」是最佳實務而非硬性語法限制——有時候受限於管理權限（例如你管不到來源端的路由器）或多個來源介面要保護單一伺服器，工程師仍可能把 Extended ACL 套在靠近目的地的介面。但 CCNA 考試問「最佳放置位置」時，永遠選**最靠近來源**的介面。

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
- **`access-class`**：把 ACL 套在 **VTY 線路**（遠端登入，例如 `line vty 0 4` 或 `0 15`，視設備支援的 VTY 數量而定），控制「誰能 Telnet/SSH 進這台設備」。**不是** `ip access-group`。CCNA 慣用 Standard ACL 搭配 `access-class ... in`（較新的 IOS 也支援 Extended ACL，但目的位址的比對行為依版本而異，以官方文件為準；CCNA 只需記得 Standard 用法）。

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
R1(config-line)# exit

R1(config)# ip access-list extended LOG_DEMO
R1(config-ext-nacl)# deny tcp 172.16.2.0 0.0.0.255 host 192.168.2.100 eq www log
%SEC-6-IPACCESSLOGP: list LOG_DEMO denied tcp 172.16.2.1(49152) -> 192.168.2.100(80), 1 packet
```
log 訊息的細節依 IOS 版本略有差異。

## 考試會怎麼考

- **陷阱 1**：Extended 靠近**來源**、Standard 靠近**目的地**（最愛考，也最愛搞混）。
- **陷阱 2**：`access-class` 管「進入路由器本身的遠端登入」；`access-group` 管「穿越路由器的流量」。
- **陷阱 3**：介面 **outbound** ACL 不過濾路由器本機自己發出的封包（但 **inbound** ACL 會過濾送往路由器本身的流量，例如回程封包或 OSPF Hello）。
- **陷阱 4**：`established` 只比對 ACK/RST，並非真的追蹤連線狀態。
- **陷阱 5**：選兩個的題型：「ACL 沒生效，怎麼修」常見答案是套錯方向 + 協定寫錯（TCP/UDP）。
- **陷阱 6**：Inbound ACL 沒放行 OSPF（協定 89）會害鄰居斷線。

## Exam Keywords

| English term | 中文 | 一句英文定義（考試措辭） |
|---|---|---|
| closest to source | 靠近來源原則 | Recommended placement for extended ACLs so unwanted traffic is dropped before wasting bandwidth across the network. |
| `access-class` | VTY 存取控制 | Line configuration command (`access-class <acl> in`) that restricts remote Telnet/SSH logins on VTY lines. |
| `established` keyword | 已建立連線關鍵字 | Extended TCP ACL keyword that matches packets with the ACK or RST bit set (return traffic of an existing TCP session). |
| `log` keyword | 記錄日誌關鍵字 | Appended to an ACE to generate a Syslog message (`%SEC-6-IPACCESSLOGP`) when packets match that entry. |
| `show ip interface` | 檢視介面 ACL 套用 | Shows which inbound and outbound ACLs are currently applied to a specific interface. |

## 記憶口訣

**「Standard 站終點，Extended 站起點。」**
**「group 管過路，class 管登門。」**

## Check-in

**Q1.** According to Cisco best practices, where should an **Extended ACL** be applied to block `172.16.2.0/24` (connected to R1 `G0/1`) from accessing HTTP on `SRV2` behind R2?
- A. R2 `G0/1` outbound
- B. R1 `G0/2` outbound
- C. R1 `G0/1` inbound
- D. R1 `G0/1` outbound

**Q2.** Which command combination restricts incoming SSH/Telnet management sessions on VTY lines so that ONLY hosts in `10.9.9.0/24` are permitted?
- A. Apply `ip access-group VTY_IN in` under `line vty 0 4`
- B. Create `ip access-list standard VTY_IN` with `permit 10.9.9.0 0.0.0.255`, then apply `access-class VTY_IN in` under `line vty 0 4`
- C. Apply `access-class VTY_IN in` under `interface g0/0`
- D. Create `ip access-list standard VTY_IN` with `permit 10.9.9.0 255.255.255.0`, then apply `access-class VTY_IN out`

**Q3.** After applying Extended ACL 101 inbound on `G0/1`, users report that HTTP web access is blocked, yet `show access-lists 101` shows `0 matches` on the `deny ... eq www` line. What is the most likely explanation?
- A. `show access-lists` never counts denied TCP packets
- B. An earlier ACE (such as a broader `deny ip` above it) matched the packets first, or the traffic uses HTTPS (443) or is blocked elsewhere
- C. `eq www` only matches UDP port 80
- D. Inbound ACLs cannot filter TCP traffic

<!-- AI-ONLY -->
**Q1 答案：C。**
中文大意：依 Cisco 最佳實務，要擋接在 R1 `G0/1` 的 `172.16.2.0/24` 連往 R2 後方 `SRV2` 的 HTTP，Extended ACL 應套在哪裡？
解析：Extended ACL 欄位精確，應套在**最靠近來源**的介面並設為 `in`——也就是 **R1 `G0/1` inbound**，封包一進入路由器就被丟掉，不浪費 WAN 頻寬。

**Q2 答案：B。**
中文大意：哪個指令組合限制只允許 `10.9.9.0/24` 透過 VTY 線路連入路由器？
解析：VTY 線路一定要用 **`access-class <ACL> in`**（不是 `ip access-group`），搭配 Standard ACL `permit 10.9.9.0 0.0.0.255`（結尾隱含 deny any）；實務建議同時下 `transport input ssh`。

**Q3 答案：B。**
中文大意：套用 ACL 101 後使用者連不上網頁，但 `deny ... eq www` 的計數器卻一直是 `0 matches`，最可能原因為何？
解析：ACL 由上而下命中就停——可能上方有更寬泛的 `deny ip` 先吃掉了封包、或是使用者實際連的是 HTTPS (443)、或是路徑上另一台設備擋掉了。觀察其他 ACE 的 `(N matches)` 就能快速定位。

**答錯引導：** Q2 若選 A，複習口訣「`group` 管過路（介面），`class` 管登門（VTY 線路）！」
<!-- /AI-ONLY -->

## 來源

- Cisco Support — Configuring IP Access Lists（Extended ACL 靠近來源原則、`established` 比對 ACK/RST、`access-class` 限制 VTY）：https://www.cisco.com/c/en/us/support/docs/security/ios-firewall/23602-confaccesslists.html
- Cisco IOS XE Security Command Reference（`access-class`、`ip access-group`、`show ip interface`）：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/sec_data_acl/configuration/xe-16/sec-data-acl-xe-16-book/sec-create-ip-apply.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 5.6）：https://learningnetwork.cisco.com/s/ccna-exam-topics
