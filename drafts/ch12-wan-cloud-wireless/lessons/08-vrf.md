---
id: ch12-l08
title: 一台路由器切成好幾台：VRF
days: [54]
videos: [Ge4644KUvh4]
exam: [1.12]
xp: 10
---

# 一台路由器切成好幾台：VRF

## 故事鉤子

叮！封包城的 ISP 路由器同時服務兩家客戶，結果兩家客戶都用 `192.168.1.0/30`。Rooty 看了一眼：「同一台路由器兩個介面同子網？IOS 不會答應的。……除非你會 **VRF**。」

## 比喻

叮！VLAN 是把一台 Switch 切成好幾台「虛擬 Switch」；**VRF（Virtual Routing and Forwarding）是把一台路由器切成好幾台「虛擬路由器」**，每台有自己的路由表。像一棟大樓的不同樓層各自有一本通訊錄：A 公司和 B 公司都有「分機 101」，但互不衝突。

> 比喻在此為止：VRF 隔離的是「路由表」（Layer 3），不是樓層的實體隔間；VRF 之間也可以用 VRF leaking 刻意打通（CCNA 不考）。

## 正式說明

**VRF**：在同一台實體路由器上建立多個**獨立路由表**。

- 預設所有路由器介面都在同一個「路由域」（routing domain），可以互相轉發；VRF 把介面分到不同 **VRF instance**，**不同 VRF 之間的流量預設不能互通**（要互通需 VRF leaking，進階主題，CCNA 不考）。
- **只作用於 Layer 3 介面**：路由器介面、**SVI（Switch Virtual Interface）**、多層交換器的 routed port。不適用於 Layer 2 port。
- 這裡講的是 **VRF-lite（VRF light，不搭配 MPLS）**；VRF 也常用來實現 MPLS VPN，但那不是本課範圍。
- 設定細節不是 CCNA 考試內容（考綱 1.12 要求 explain 概念），只需理解目的。Packet Tracer 對 VRF 的支援不明（社群回報指令會報 `Invalid input`，未找到官方說明），本章不安排 PT 實作；要實作建議用 Cisco Modeling Labs（CML）、GNS3 或實體設備。
- 主要用途：ISP 用一台設備服務多個客戶 → ① 客戶流量彼此隔離 ② **客戶 IP 可以重疊**。

### VLAN vs VRF

| | VLAN | VRF |
|---|---|---|
| 切分對象 | Switch（L2） | Router（L3） |
| 隔離機制 | 不同 broadcast domain | 不同 routing table |
| IP 可重疊？ | 不涉及 | 可以 |

> 小提醒：交換器的 MAC 位址表（CAM table）雖會在查詢與學習時以「VLAN + MAC」區分（獨立 VLAN 學習），但 VLAN 的核心隔離機制是切分 Layer 2 **broadcast domain**；相對地，VRF 是在 Layer 3 建立完全獨立的 **routing table**（路由器介面本來就各自是獨立的 broadcast domain，VRF 並不是用來切 broadcast domain）。

## 指令與輸出

拓樸：SPR1（service provider router）同時連 Customer1（Gi0/0、Gi0/1）與 Customer2（Gi0/2、Gi0/3），兩家客戶都用 192.168.1.0/30。以下 VRF 語法是 Lab 使用的傳統 `ip vrf` 形式；新版 IOS／IOS XE 文件改用 `vrf definition <name>` 搭配介面下的 `vrf forwarding <name>`，兩者概念相同（以官方文件與你的 IOS 版本為準）。

**① 沒有 VRF：第二家客戶的介面設不上去**

```
SPR1(config)# interface g0/0
SPR1(config-if)# ip address 192.168.1.1 255.255.255.252
SPR1(config-if)# interface g0/2
SPR1(config-if)# ip address 192.168.1.1 255.255.255.252
% 192.168.1.0 overlaps with GigabitEthernet0/0
```

即使 g0/2 改用同子網的 192.168.1.2 也一樣會被拒絕：**同一台路由器上，沒有 VRF 時兩個介面不能在同一子網**。

**② 建立 VRF 並把介面指派進去**

```
SPR1(config)# ip vrf Customer1
SPR1(config-vrf)# exit
SPR1(config)# ip vrf Customer2
SPR1(config-vrf)# exit
SPR1(config)# interface g0/0
SPR1(config-if)# ip vrf forwarding Customer1
% Interface GigabitEthernet0/0 IPv4 disabled and address(es) removed due to enabling VRF Customer1
SPR1(config-if)# ip address 192.168.1.1 255.255.255.252
! g0/1 進 Customer1；g0/2、g0/3 進 Customer2，步驟相同；此時 g0/2 即可設 192.168.1.1/30
```

> 指派進 VRF 會**清掉原有 IP**，要重設。實務上：先指派 VRF，再設 IP。`Customer1` 區分大小寫，之後的指令名稱要一致。

驗證：

```
SPR1# show ip vrf
  Name                             Default RD          Interfaces
  Customer1                        <not set>           Gi0/0
                                                       Gi0/1
  Customer2                        <not set>           Gi0/2
                                                       Gi0/3
```

**③ 看路由表要指定 VRF**

```
SPR1# show ip route                     ← 全域（global）路由表，介面都在 VRF 內時是空的
SPR1# show ip route vrf Customer1       ← Customer1 專屬路由表
SPR1# ping vrf Customer1 192.168.1.2    ← 在 Customer1 的路由表裡 ping
```

不加 `vrf`，ping 與 show 都走全域路由表；沒在 VRF 的介面才會出現在全域表。同一個 `192.168.1.2`，指定 `vrf Customer1` 會 ping 到 C1R1，指定 `vrf Customer2` 會 ping 到 C2R1。

## 考試會怎麼考

1. **VRF 的目的？** 一台路由器虛擬成多台，各自獨立路由表；允許重疊 IP。
2. **為什麼 `show ip route` 沒看到任何路由？** 介面都在 VRF 內，全域路由表是空的，要加 `vrf <name>`。
3. **為什麼介面 IP 不見了？** 剛執行 `ip vrf forwarding`，會清掉原有 IP。
4. **VRF 與 VLAN 比較**（選三個的題型）：VRF 切 routing table、VLAN 切 broadcast domain、不同 VRF 的介面可用相同 IP。
5. **陷阱**：VRF 也可用在多層交換器的 SVI 與 routed port，不只路由器。CCNA 不要求會設定，只要懂目的。核心對比：VLAN 切的是 Layer 2 broadcast domain，VRF 切的是 Layer 3 routing table（VRF 不會建立獨立的 broadcast domain）。

## Exam Keywords

| English term | 中文 | 一句英文定義（考試措辭） |
|---|---|---|
| VRF | 虛擬路由與轉發 | Virtual Routing and Forwarding: divides one physical router into multiple virtual routers, each with its own routing table. |
| VRF instance | VRF 實例 | A separate virtual router with its own routing table to which Layer 3 interfaces are assigned. |
| VRF-lite | 不含 MPLS 的 VRF | VRF used without MPLS. |
| routing table | 路由表 | The table a router uses to decide where to forward a packet; with VRF a router maintains multiple. |
| global routing table | 全域路由表 | The normal routing table used by interfaces that are not assigned to any VRF. |
| overlapping IP addresses | 重疊 IP 位址 | Different VRFs (for example different customers) can use the same IP addresses without conflict. |
| VRF leaking | VRF 路由洩漏 | A configuration that allows traffic to pass between VRFs (advanced; not required for CCNA). |

## 記憶口訣

**「VLAN 切廣播，VRF 切路由表」**。

## Check-in

**Q1.** GigabitEthernet0/0 already has an IP address configured. After an engineer enters `ip vrf forwarding RED` on the interface, `show ip interface brief` shows the interface IP address as `unassigned`. Why?
A. VRF disables GigabitEthernet interfaces permanently
B. Assigning an interface to a VRF automatically removes its previously configured IPv4 address, so it must be reconfigured
C. `show ip interface brief` never displays VRF interfaces
D. The interface entered err-disabled state

**Q2.** Can GigabitEthernet0/0 and GigabitEthernet0/2 on the **same** physical router both be configured with `192.168.1.1/30`?
A. No, overlapping IP subnets are never allowed on one router under any circumstance
B. Yes, if the two interfaces are assigned to different VRF instances
C. Yes, as long as both interfaces belong to VLAN 1
D. Yes, if HSRP is disabled

**Q3.** Every Layer 3 interface on router SPR1 is assigned to a customer VRF. What happens if an administrator runs `ping 192.168.1.10` without specifying a VRF name?
A. The router searches all VRF routing tables automatically
B. The router uses the global routing table, which has no routes to those VRF interfaces, so the ping fails
C. The router automatically creates a default VRF
D. The ping succeeds via VRF leaking by default

<!-- AI-ONLY -->
**Q1 答案：B。** 中文大意：已有 IP 的介面在執行 `ip vrf forwarding RED` 後 IP 變回 unassigned，為什麼？把介面加入 VRF 時，IOS 會清除原本的 IPv4 位址，因此必須在加入 VRF 之後重新設定 IP。
**Q2 答案：B。** 中文大意：同一台實體路由器的兩個介面能同時設成 `192.168.1.1/30` 嗎？可以，只要兩個介面屬於不同的 VRF instance，各自擁有獨立的路由表即可不衝突。
**Q3 答案：B。** 中文大意：當路由器所有介面都歸屬某個 VRF 時，不加 VRF 名稱直接 `ping` 會怎樣？會查詢全域（global）路由表；因全域路由表沒有這些介面的路由，封包無法送出而失敗，必須使用 `ping vrf <VRF名稱> <IP>`。
<!-- /AI-ONLY -->

## 來源

- Cisco，Configuring VRF-lite（`vrf definition` / `vrf forwarding` 新語法）：https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9500/software/release/17-12/configuration_guide/rtng/b_1712_rtng_9500_cg/configuring_vrf_lite.html （經 WebSearch 摘要確認）
- Cisco，Configuring VRF-lite（`ip vrf` 傳統語法，Catalyst 9200 17.5）：https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9200/software/release/17-5/configuration_guide/rtng/b_175_rtng_9200_cg/configuring_vrf_lite.pdf （經 WebSearch 摘要確認）
- CCNA 200-301 v1.1 考綱 1.12（VRFs）— https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認；`show ip vrf` 與 `overlaps` 錯誤訊息排版以實機 IOS 為準）。

