---
id: ch07-quiz
chapter: ch07
pass_score: 80
xp: 25
---

# 第 7 章測驗：動態路由高速公路（CCNA 200-301 題型）

共 15 題，涵蓋 CCNA 200-301 v1.1 Exam Topics **3.1、3.2、3.3、3.4**（路由選路原則、AD、浮動靜態路由、RIP、EIGRP 與核心重點 OSPFv2）。全英文題幹與選項，答對 80%（12/15）以上即通過。

---

### Q1 [longest-prefix] [難度 2]
A router's routing table contains the following four entries:
- `O 10.20.0.0/16 [110/20] via 172.16.0.1`
- `D 10.20.4.0/22 [90/28672] via 172.16.0.2`
- `R 10.20.5.0/24 [120/3] via 172.16.0.3`
- `S 10.20.5.128/25 [1/0] via 172.16.0.4`

Which next hop will the router use to forward a packet destined to `10.20.5.100`?
- A. `172.16.0.1` (OSPF)
- B. `172.16.0.2` (EIGRP)
- C. `172.16.0.3` (RIP)
- D. `172.16.0.4` (Static)

<!-- AI-ONLY -->
**答案：C。**
中文大意：路由表有四條路由，目的 IP `10.20.5.100` 會送往哪個下一跳？
解析：`10.20.5.128/25` 涵蓋 `.128`–`.255`，**不包含** `.100`！剩下三條都匹配 `.100`，依 **Longest Prefix Match（最長前綴最優先）** 選 `/24` 的 RIP（`172.16.0.3`），完全不比 AD。
<!-- /AI-ONLY -->

---

### Q2 [admin-distance] [難度 1]
A router learns the exact same prefix `192.168.50.0/24` simultaneously from internal EIGRP, OSPFv2, RIPv2, and a floating static route configured with Administrative Distance `115`. Which route is installed in the routing table?
- A. Floating static (AD 115)
- B. OSPFv2 (AD 110)
- C. Internal EIGRP (AD 90)
- D. RIPv2 (AD 120)

<!-- AI-ONLY -->
**答案：C。**
中文大意：路由器同時從內部 EIGRP、OSPFv2、RIPv2 與 AD 115 的浮動靜態學到同一個 `192.168.50.0/24`，哪條進路由表？
解析：前綴完全相同時比 **AD（越小越優先）**：Internal EIGRP (`90`) < OSPF (`110`) < Floating Static (`115`) < RIP (`120`)。
<!-- /AI-ONLY -->

---

### Q3 [rip] [難度 2]
Which two statements accurately describe RIPv2? (Choose two.)
- A. It is a classless distance vector protocol that multicasts updates to `224.0.0.9` over UDP port 520
- B. It calculates its metric using interface bandwidth and cumulative delay
- C. Its default Administrative Distance is `120`, and routes with a hop count of `16` are considered unreachable
- D. Its default Update, Invalid, and Flush timers are 10, 40, and 120 seconds

<!-- AI-ONLY -->
**答案：A、C。**
中文大意：關於 RIPv2 的敘述，哪兩項正確？（複選兩項）
解析：RIPv2 為 classless distance vector、multicast `224.0.0.9` / UDP 520（A 對）；預設 AD `120`、最大 15 hop、16 不可達（C 對）。B 是 EIGRP；D 錯，RIP 預設 Update 30s / Invalid 180s / Flush 240s（10/40 是 OSPF）。
<!-- /AI-ONLY -->

---

### Q4 [eigrp-variance] [難度 3]
In EIGRP, the Successor route to `192.168.4.0/24` has a Feasible Distance (FD) of `28672`. Consider two alternate paths in the EIGRP topology table:
- Path 2 via R3: `FD = 30976`, `RD = 28416`
- Path 3 via R5: `FD = 35000`, `RD = 29000`

If the administrator configures `variance 2`, which paths are installed in the IP routing table?
- A. Successor only
- B. Successor and Path 2 only
- C. Successor, Path 2, and Path 3
- D. Path 2 and Path 3 only

<!-- AI-ONLY -->
**答案：B。**
中文大意：Successor FD = `28672`，設 `variance 2`（上限 `57344`）後，Path 2（FD `30976`/RD `28416`）與 Path 3（FD `35000`/RD `29000`）哪些會進路由表？
解析：Path 2 的 `RD (28416) < Successor FD (28672)` 是 Feasible Successor，且 `30976 ≤ 2 × 28672` → 進路由表；Path 3 雖然 `35000 ≤ 57344`，但 `RD (29000) ≥ 28672` **不是 Feasible Successor**，絕不進路由表！
<!-- /AI-ONLY -->

---

### Q5 [eigrp-vs-ospf] [難度 2]
Which two statements accurately compare EIGRP and OSPFv2? (Choose two.)
- A. Both protocols require matching process/AS numbers between directly connected neighbors
- B. EIGRP requires matching AS numbers between neighbors, whereas the OSPF Process ID is locally significant and does not need to match
- C. EIGRP is the only IGP that supports unequal-cost load balancing via `variance`, whereas OSPF supports only ECMP
- D. EIGRP is a link-state protocol, whereas OSPF is a distance-vector protocol

<!-- AI-ONLY -->
**答案：B、C。**
中文大意：關於 EIGRP 與 OSPFv2 的比較，哪兩項正確？（複選兩項）
解析：EIGRP 鄰居 AS 號必須一致，OSPF Process ID 僅具本機意義（B 對）；EIGRP 是唯一支援不等成本負載平衡的 IGP，OSPF 只支援 ECMP（C 對）。D 寫反了（EIGRP = DV、OSPF = LS）。
<!-- /AI-ONLY -->

---

### Q6 [router-id] [難度 2]
Router R1 has NO manually configured OSPF `router-id`. Its active interfaces are:
- `GigabitEthernet0/0`: `203.0.113.1/30` (up/up)
- `GigabitEthernet0/1`: `192.168.10.1/24` (up/up)
- `Loopback0`: `10.1.1.1/32` (up/up)
- `Loopback1`: `172.16.1.1/32` (administratively down/down)

Which IP address does OSPF select as R1's Router ID?
- A. `203.0.113.1`
- B. `192.168.10.1`
- C. `10.1.1.1`
- D. `172.16.1.1`

<!-- AI-ONLY -->
**答案：C。**
中文大意：R1 無手動 `router-id`，`Gi0/0 = 203.0.113.1 (up)`、`Lo0 = 10.1.1.1 (up)`、`Lo1 = 172.16.1.1 (admin down)`，OSPF 會選哪個當 RID？
解析：RID 優先順序：手動 > 最高 **up/up** Loopback > 最高 up/up 實體介面。`Lo1` 被 shutdown 不算，因此選 **`10.1.1.1`**（Loopback 永遠優先於實體介面）。
<!-- /AI-ONLY -->

---

### Q7 [ospf-cost] [難度 2]
An engineer configures `auto-cost reference-bandwidth 100000` (100 Gbps) on every router in an OSPF network. What is the OSPF metric on R1 to reach R2's `Loopback0` (`2.2.2.2/32`) across a single `GigabitEthernet` (`1 Gbps`) link between R1 and R2?
- A. `2`
- B. `100`
- C. `101`
- D. `200`

<!-- AI-ONLY -->
**答案：C。**
中文大意：全網設 `auto-cost reference-bandwidth 100000`，R1 經一條 GigabitEthernet 鏈路到 R2 的 `Loopback0`，OSPF 總 metric 為何？
解析：GigabitEthernet cost = `100000 ÷ 1000 = 100`；Loopback 介面在 Cisco IOS 的預設 OSPF cost 固定為 **`1`**（不受參考頻寬影響）。總出口 cost = `100 + 1 = 101`。
<!-- /AI-ONLY -->

---

### Q8 [ospf-states] [難度 1]
What is the correct order of the seven standard OSPF neighbor states on an Ethernet broadcast segment?
- A. `Down → 2-Way → Init → ExStart → Exchange → Loading → Full`
- B. `Down → Init → 2-Way → ExStart → Exchange → Loading → Full`
- C. `Down → Init → 2-Way → Exchange → ExStart → Loading → Full`
- D. `Down → Init → ExStart → 2-Way → Exchange → Loading → Full`

<!-- AI-ONLY -->
**答案：B。**
中文大意：乙太網路廣播網段上七個標準 OSPF 鄰居狀態的正確順序為何？
解析：`Down → Init → 2-Way → ExStart → Exchange → Loading → Full`（口訣：認識 Down/Init/2-Way → 同步 ExStart/Exchange/Loading → 完成 Full）。
<!-- /AI-ONLY -->

---

### Q9 [ospf-packets] [難度 1]
Which OSPF packet type is sent during the `Loading` state to carry the complete Link State Advertisements (LSAs) requested by a neighbor?
- A. Type 1 — Hello
- B. Type 2 — DBD
- C. Type 3 — LSR
- D. Type 4 — LSU

<!-- AI-ONLY -->
**答案：D。**
中文大意：在 `Loading` 階段中，哪種 OSPF 封包攜帶鄰居所請求的完整 LSA 內容？
解析：**Type 4 — LSU（Link State Update）** 真正攜帶 LSA 內容；LSR 只是發出索取請求；DBD 是目錄清單；LSAck 是確認。
<!-- /AI-ONLY -->

---

### Q10 [dr-bdr] [難度 2]
Four routers share an Ethernet broadcast segment in OSPF Area 0 and boot simultaneously:
- R1: `priority 10`, `RID 1.1.1.1`
- R2: `priority 0`, `RID 9.9.9.9`
- R3: `priority 1`, `RID 3.3.3.3`
- R4: `priority 1`, `RID 4.4.4.4`

Which routers become DR and BDR, respectively?
- A. DR = R2, BDR = R1
- B. DR = R1, BDR = R4
- C. DR = R1, BDR = R3
- D. DR = R4, BDR = R3

<!-- AI-ONLY -->
**答案：B。**
中文大意：四台路由器在同乙太廣播網段同時開機（R1 pri 10 / 1.1.1.1、R2 pri 0 / 9.9.9.9、R3 pri 1 / 3.3.3.3、R4 pri 1 / 4.4.4.4），誰當 DR 與 BDR？
解析：先比 priority 大者勝、再比 RID 大者勝，且 **priority `0` 永不參選 DR/BDR**！所以 R2（pri 0）出局，DR = **R1**（pri 10）、BDR = **R4**（pri 1 平手，RID 4.4.4.4 > 3.3.3.3）。
<!-- /AI-ONLY -->

---

### Q11 [cli-neighbor-table] [難度 3]
Refer to the following `show ip ospf neighbor` output on Router R3 (a DROther on a 5-router Ethernet broadcast subnet):
```
Neighbor ID     Pri   State           Dead Time   Address         Interface
1.1.1.1           1   2WAY/DROTHER    00:00:34    10.0.123.1      GigabitEthernet0/0
2.2.2.2           1   2WAY/DROTHER    00:00:37    10.0.123.2      GigabitEthernet0/0
4.4.4.4           1   FULL/BDR        00:00:32    10.0.123.4      GigabitEthernet0/0
5.5.5.5           1   FULL/DR         00:00:39    10.0.123.5      GigabitEthernet0/0
```
Which two statements about this output are true? (Choose two.)
- A. The `2WAY/DROTHER` entries indicate an MTU mismatch between R3 and R1/R2
- B. The `2WAY/DROTHER` state between DROther routers is completely normal on a broadcast segment
- C. R3 sends its LSAs to the DR (`5.5.5.5`) and BDR (`4.4.4.4`) using multicast address `224.0.0.6`
- D. R3 will never receive routes originated by R1 or R2 because they are not `FULL` with R3

<!-- AI-ONLY -->
**答案：B、C。**
中文大意：依 DROther R3 的 `show ip ospf neighbor` 輸出，哪兩項敘述正確？（複選兩項）
解析：DROther 之間維持 `2WAY/DROTHER` 是廣播網段的正常行為（B 對）；DROther 送 LSA 給 DR/BDR 用 **`224.0.0.6`**，再由 DR 用 `224.0.0.5` 轉發全體（C 對）。MTU 不合會卡在 `EXSTART`，不是 `2WAY`；R3 仍會透過 DR 同步拿到所有人的完整 LSDB。
<!-- /AI-ONLY -->

---

### Q12 [troubleshoot-exstart] [難度 2]
Two OSPF routers are directly connected over Ethernet. Refer to the output below. `show ip ospf interface` on both routers confirms matching Area 0, the same subnet, and Hello/Dead timers of 10/40. What is the most likely cause?
```
R1# show ip ospf neighbor
Neighbor ID     Pri   State           Dead Time   Address         Interface
2.2.2.2           1   EXSTART/DR      00:00:36    192.168.1.2     GigabitEthernet0/0
```
- A. Different OSPF Process IDs
- B. Different IP MTU sizes configured on the two interfaces
- C. `passive-interface` configured on one side
- D. `auto-cost reference-bandwidth` mismatch

<!-- AI-ONLY -->
**答案：B。**
中文大意：兩台乙太直連 OSPF 路由器 Area、子網、Hello/Dead 都一致，但鄰居反覆卡在 `EXSTART`，最可能原因為何？
解析：**IP MTU 不一致**會導致 DBD 交換失敗、鄰居卡死在 `EXSTART` / `EXCHANGE`（可統一 MTU 或於介面下 `ip ospf mtu-ignore`）。A/D 不會擋鄰居；C 會連 `EXSTART` 都進不去（完全沒鄰居）。
<!-- /AI-ONLY -->

---

### Q13 [network-type] [難度 3]
Router R3 and Router R4 are directly connected in Area 0 and use default Hello/Dead timers. Refer to the output below. What symptom is most likely to occur?
```
R3# show ip ospf interface GigabitEthernet0/1 | include Network Type
  Process ID 1, Router ID 3.3.3.3, Network Type BROADCAST, Cost: 1
R4# show ip ospf interface GigabitEthernet0/0 | include Network Type
  Process ID 1, Router ID 4.4.4.4, Network Type POINT_TO_POINT, Cost: 1
```
- A. They never form a neighbor relationship because their Hello timers differ
- B. They typically reach `FULL` adjacency (since both use 10/40 timers), but OSPF routes across this link are missing from the routing table
- C. Both routers automatically switch to `point-to-point`
- D. OSPF crashes with a duplicate Router ID error

<!-- AI-ONLY -->
**答案：B。**
中文大意：R3 介面為預設 `BROADCAST`、對端 R4 改為 `POINT_TO_POINT`，會出現什麼現象？
解析：Broadcast 與 Point-to-Point 預設都是 **Hello 10s / Dead 40s**，所以兩邊會建立到 **`FULL`**，但 OSPF 封包並不攜帶 network type，一端以 Broadcast（有 DR/Type 2 LSA）、另一端以點對點看待同一條鏈路，SPF 在該鏈路上算不出完整連線，典型結果是路由裝不進路由表（`FULL` 卻學不到路由）。
<!-- /AI-ONLY -->

---

### Q14 [lsa-types] [難度 2]
Which OSPF LSA types are originated by **every OSPF router**, by the **DR of a multi-access segment**, and by an **ASBR**, respectively?
- A. Type 1 (Router), Type 2 (Network), Type 5 (AS External)
- B. Type 1 (Router), Type 3 (Summary), Type 5 (AS External)
- C. Type 2 (Network), Type 3 (Summary), Type 4 (ASBR Summary)
- D. Type 1 (Router), Type 2 (Network), Type 3 (Summary)

<!-- AI-ONLY -->
**答案：A。**
中文大意：分別由「每台 OSPF 路由器」、「多點存取網段 DR」與「ASBR」產生的 LSA 類型依序為何？
解析：**Type 1 (Router LSA)** = 每台 OSPF 路由器；**Type 2 (Network LSA)** = 多點存取網段 DR；**Type 5 (AS External LSA)** = ASBR。（Type 3 與 Type 4 由 ABR 產生。）
<!-- /AI-ONLY -->

---

### Q15 [default-originate] [難度 2]
An engineer configures `default-information originate` under `router ospf 1` on border router R1, yet internal OSPF routers never receive an `O*E2 0.0.0.0/0` default route. What is the most likely reason?
- A. R1 must be an ABR connecting Area 0 and Area 1
- B. R1 does not currently have a default route (`0.0.0.0/0`) in its own routing table (and the `always` keyword was not used)
- C. `default-information originate` only works with RIPv2
- D. OSPF requires `passive-interface default` before originating a default route

<!-- AI-ONLY -->
**答案：B。**
中文大意：邊界路由器 R1 已設 `default-information originate`，但內部 OSPF 路由器沒收到 `O*E2 0.0.0.0/0`，最可能原因為何？
解析：不加 `always` 時，`default-information originate` 要求 R1 **自己的路由表必須先存在一條 `0.0.0.0/0` 預設路由**（例如靜態預設路由指向 ISP），才會產生 Type 5 LSA 泛洪出去。
<!-- /AI-ONLY -->
