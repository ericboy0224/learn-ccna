---
id: ch09-quiz
chapter: ch09
pass_score: 80
xp: 25
---

# 第 9 章測驗：ACL 關卡（CCNA 200-301 題型）

共 15 題，涵蓋 CCNA 200-301 v1.1 Exam Topic **5.6 Configure and verify access control lists**（運作規則、Wildcard Mask、Standard / Extended ACL、序號編輯、放置原則、VTY `access-class` 與排錯）。全英文題幹與選項，答對 80%（12/15）以上即通過。

---

### Q1.
Refer to the following Standard ACL applied inbound on Router R1's `G0/0` interface:
```
Standard IP access list 10
    10 permit 192.168.10.0, wildcard bits 0.0.0.127
    20 deny   192.168.10.0, wildcard bits 0.0.0.255
    30 permit any
```
What action does R1 take for packets sourced from `192.168.10.127` and `192.168.10.128`, respectively?
- A. Both are permitted
- B. Both are denied
- C. `192.168.10.127` is permitted (line 10); `192.168.10.128` is denied (line 20)
- D. `192.168.10.127` is denied (line 20); `192.168.10.128` is permitted (line 30)

<!-- AI-ONLY -->
**答案：C。**
中文大意：依 ACL 10 輸出，來源 `192.168.10.127` 與 `192.168.10.128` 各會被如何處理？
解析：`192.168.10.0 0.0.0.127` 涵蓋 `192.168.10.0`–`192.168.10.127`，所以 `.127` 命中第 10 行 **permit** 就停；`.128` 不符合第 10 行，往下命中第 20 行 `192.168.10.0 0.0.0.255` 被 **deny**。
<!-- /AI-ONLY -->

---

### Q2.
An engineer applies `ip access-group 10 out` to interface `G0/1`, and later configures `ip access-group 20 out` on the same interface without removing ACL 10 first. What is the result?
- A. Both ACL 10 and ACL 20 evaluate outbound traffic in sequence
- B. IOS rejects the second command until `no ip access-group 10 out` is entered
- C. ACL 20 replaces ACL 10 as the active outbound IPv4 ACL on `G0/1`
- D. ACL 10 automatically moves to the inbound direction of `G0/1`

<!-- AI-ONLY -->
**答案：C。**
中文大意：對 `G0/1 out` 先套 `ip access-group 10 out` 後再直接下 `ip access-group 20 out`，結果為何？
解析：每個介面、每個方向、每種協定最多只能套用一份 ACL；直接套用新 ACL 會**直接取代**舊的，因此只有 ACL 20 生效。
<!-- /AI-ONLY -->

---

### Q3.
Which wildcard mask matches ONLY the subnet `192.168.50.64/27` (`192.168.50.64` – `192.168.50.95`)?
- A. `0.0.0.27`
- B. `0.0.0.31`
- C. `0.0.0.63`
- D. `255.255.255.224`

<!-- AI-ONLY -->
**答案：B。**
中文大意：哪個 wildcard mask 精確匹配 `192.168.50.64/27`？
解析：`/27` 子網遮罩是 `255.255.255.224`（區塊大小 32），`255.255.255.255 − 255.255.255.224 = 0.0.0.31`。D 是子網遮罩而非 wildcard。
<!-- /AI-ONLY -->

---

### Q4.
An administrator wants to summarize the contiguous subnets `192.168.16.0/24` through `192.168.23.0/24` using a SINGLE ACE. Which address and wildcard mask pair is correct?
- A. `192.168.16.0 0.0.3.255`
- B. `192.168.16.0 0.0.7.255`
- C. `192.168.16.0 0.0.8.255`
- D. `192.168.16.0 0.0.15.255`

<!-- AI-ONLY -->
**答案：B。**
中文大意：要用單條 ACE 涵蓋 `192.168.16.0/24` 到 `192.168.23.0/24`，哪組位址與 wildcard 正確？
解析：16 到 23 共 8 個 `/24` 網段（區塊大小 8，且 16 是 8 的倍數），第三段 wildcard = `8 − 1 = 7`，故為 `192.168.16.0 0.0.7.255`（即 `/21`）。
<!-- /AI-ONLY -->

---

### Q5.
Which IPv4 address range is ACTUALLY matched by the ACE `permit 10.10.5.0 0.0.3.255`?
- A. `10.10.5.0` – `10.10.8.255`
- B. `10.10.5.0` – `10.10.7.255`
- C. `10.10.4.0` – `10.10.7.255`
- D. `10.10.0.0` – `10.10.7.255`

<!-- AI-ONLY -->
**答案：C。**
中文大意：`permit 10.10.5.0 0.0.3.255` 實際匹配的 IP 範圍是哪一段？
解析：第三段 wildcard 為 `3`（二進位 `00000011`，區塊大小 4），代表最後 2 bit 不管；`5`（`00000101`）把不管的 bit 歸零後變成 `4`（`00000100`），實際匹配 `10.10.4.0` – `10.10.7.255`！
<!-- /AI-ONLY -->

---

### Q6.
Which single ACE matches ONLY the **odd-numbered** host addresses inside `10.0.10.0/24` (such as `10.0.10.1`, `10.0.10.3`, `10.0.10.5`, ...)?
- A. `permit 10.0.10.0 0.0.0.254`
- B. `permit 10.0.10.1 0.0.0.254`
- C. `permit 10.0.10.1 0.0.0.255`
- D. `permit 10.0.10.1 0.0.0.1`

<!-- AI-ONLY -->
**答案：B。**
中文大意：哪條非連續 wildcard ACE 只匹配 `10.0.10.0/24` 裡的「奇數」主機位址？
解析：第四段 wildcard `254`（`11111110`）代表前 7 bit 不管、**只比對最後 1 bit**；搭配位址末位為 `1`（`10.0.10.1`）就強制末位必為 `1`（奇數）。A 匹配偶數；C 的 `255` 忽略末位（奇偶全收）。
<!-- /AI-ONLY -->

---

### Q7.
Which two numeric ranges belong to **Extended Numbered IPv4 ACLs** in Cisco IOS? (Choose two.)
- A. `1–99`
- B. `100–199`
- C. `1300–1999`
- D. `2000–2699`

<!-- AI-ONLY -->
**答案：B、D。**
中文大意：Cisco IOS 中哪兩段編號屬於 Extended Numbered IPv4 ACL？（複選兩項）
解析：Extended Numbered ACL 為 `100–199` 與擴充區 `2000–2699`；`1–99` 與 `1300–1999` 是 Standard ACL。
<!-- /AI-ONLY -->

---

### Q8.
An engineer must use a **Standard ACL** to block `172.16.20.0/24` (on R1 `G0/1`) from accessing Server Farm A (`192.168.1.0/24` on R2 `G0/0`), while still permitting `172.16.20.0/24` to reach Server Farm B (`192.168.2.0/24` on R2 `G0/1`). Where should the Standard ACL be applied?
- A. R1 `G0/1` inbound
- B. R1 WAN interface outbound
- C. R2 WAN interface inbound
- D. R2 `G0/0` outbound

<!-- AI-ONLY -->
**答案：D。**
中文大意：必須用 Standard ACL 擋 `172.16.20.0/24` 到 R2 `G0/0` 的伺服器區 A，同時讓它仍能存取 R2 `G0/1` 的伺服器區 B，Standard ACL 該套在哪裡？
解析：Standard ACL 只看來源 IP，必須放在**最靠近目的地**的位置（**R2 `G0/0` outbound**），才不會把去伺服器區 B 的流量一起擋掉。
<!-- /AI-ONLY -->

---

### Q9.
Refer to the following configuration on Router R1:
```
R1# show access-lists 10
Standard IP access list 10
    10 deny   192.168.1.0, wildcard bits 0.0.0.255
    20 deny   192.168.2.0, wildcard bits 0.0.0.255
    30 permit any
```
The administrator wants to remove ONLY line 20 while ACL 10 remains applied to `G0/0 in`. Which sequence of commands achieves this safely without deleting the entire ACL?
- A. In global config, enter `no access-list 10 deny 192.168.2.0 0.0.0.255`
- B. Enter `ip access-list standard 10`, then enter `no 20`
- C. Enter `interface g0/0`, then enter `no ip access-group 10 20`
- D. Enter `ip access-list resequence 10 10 20`

<!-- AI-ONLY -->
**答案：B。**
中文大意：在不刪整份 ACL 10 的前提下，如何安全地只刪除第 20 行？
解析：用 named 子模式編輯 numbered ACL：`ip access-list standard 10` → `no 20`。A 在 global config 下，依 CCNA 採用的傳統行為會刪掉**整份** ACL 10（新版 IOS 實際行為依版本而異；若整份消失，介面會 fail open 不過濾！），不是「安全」的做法。
<!-- /AI-ONLY -->

---

### Q10.
Which statement is true about an **outbound** IPv4 ACL applied to a router's `G0/0` interface?
- A. It filters all transit traffic exiting `G0/0` as well as pings locally originated by the router itself out `G0/0`
- B. It filters transit traffic exiting `G0/0` AFTER the routing table lookup, and does NOT filter locally router-generated packets
- C. It filters traffic BEFORE the routing table lookup
- D. It automatically permits all return traffic using a stateful session table

<!-- AI-ONLY -->
**答案：B。**
中文大意：關於套在路由器 `G0/0` 介面的 outbound IPv4 ACL，哪項敘述正確？
解析：Outbound ACL 在查完路由表決定出口後才檢查穿越（transit）封包，且**不過濾路由器本機自己產生的封包**（例如路由器自己發的 ping）。C 是 inbound；D 傳統 ACL 為無狀態。
<!-- /AI-ONLY -->

---

### Q11.
Which extended ACE blocks hosts in `172.16.10.0/24` from establishing HTTPS (TCP 443) sessions to server `192.168.100.50`?
- A. `deny tcp 172.16.10.0 0.0.0.255 eq 443 host 192.168.100.50`
- B. `deny tcp 172.16.10.0 0.0.0.255 host 192.168.100.50 eq 443`
- C. `deny udp 172.16.10.0 0.0.0.255 host 192.168.100.50 eq 443`
- D. `deny ip 172.16.10.0 0.0.0.255 host 192.168.100.50 eq 443`

<!-- AI-ONLY -->
**答案：B。**
中文大意：哪條 extended ACE 正確阻擋 `172.16.10.0/24` 以 HTTPS（TCP 443）連線到 `192.168.100.50`？
解析：HTTPS 走 TCP 443，且目的埠 `eq 443` 必須緊接在目的位址 `host 192.168.100.50` 後面。A 把 `eq 443` 放來源後變成比對來源埠；C 協定錯寫 UDP；D 的 `ip` 不支援埠號比對。
<!-- /AI-ONLY -->

---

### Q12.
What is the purpose of the `established` keyword in the following ACE?
`permit tcp any 192.168.10.0 0.0.0.255 established`
- A. It enables stateful firewall inspection for both TCP and UDP
- B. It matches TCP packets with the ACK or RST flag set, allowing return traffic for sessions initiated from inside
- C. It matches only initial TCP SYN packets from external hosts
- D. It logs every newly established TCP connection to Syslog

<!-- AI-ONLY -->
**答案：B。**
中文大意：`permit tcp any 192.168.10.0 0.0.0.255 established` 中 `established` 的作用是什麼？
解析：`established` 檢查 TCP 標頭是否帶有 **ACK 或 RST** 旗標（代表非新建連線的 SYN 封包，常用於放行內部主動連線後的回程流量），但仍是無狀態檢查，不等於狀態防火牆。
<!-- /AI-ONLY -->

---

### Q13.
After an administrator applies a new inbound Extended ACL on Router R1's `G0/0` interface (`ip access-group FILTER_IN in`), the OSPF neighbor adjacency on `G0/0` drops to `DOWN`. Which ACE should be added above the implicit deny to restore OSPF?
- A. `permit tcp any any eq 89`
- B. `permit udp any any eq 89`
- C. `permit ospf any any` (IP protocol 89)
- D. `permit eigrp any any` (IP protocol 88)

<!-- AI-ONLY -->
**答案：C。**
中文大意：在 R1 `G0/0` 套用 inbound Extended ACL 後 OSPF 鄰居斷線，應補上哪條 ACE 才能恢復 OSPF？
解析：OSPF 直接封裝在 IP 上，使用 **IP protocol number 89**（不走 TCP 也不走 UDP！），且 inbound ACL 會過濾送給路由器本身的封包，因此須補 `permit ospf any any`（或限定鄰居／`224.0.0.5`/`224.0.0.6`）。
<!-- /AI-ONLY -->

---

### Q14.
An engineer wants ONLY management host `10.50.1.10` to be able to connect to Router R1 via SSH on VTY lines `0 4`. Which configuration is correct?
- A.
  ```
  access-list 50 permit host 10.50.1.10
  line vty 0 4
   ip access-group 50 in
  ```
- B.
  ```
  access-list 50 permit host 10.50.1.10
  line vty 0 4
   access-class 50 in
  ```
- C.
  ```
  access-list 50 permit host 10.50.1.10
  interface g0/0
   access-class 50 in
  ```
- D.
  ```
  access-list 50 permit host 10.50.1.10
  line vty 0 4
   access-class 50 out
  ```

<!-- AI-ONLY -->
**答案：B。**
中文大意：要限制只有 `10.50.1.10` 能 SSH 連入 R1 的 VTY `0 4`，哪段設定正確？
解析：VTY 線路必須用 **`access-class <ACL> in`**（控制連入路由器的遠端連線）。A 在 VTY 錯用 `ip access-group`；C 在介面錯用 `access-class`；D 的 `out` 是限制從路由器往外連出去。
<!-- /AI-ONLY -->

---

### Q15.
Refer to the following troubleshooting output on Router R1:
```
R1# show access-lists
Extended IP access list BLOCK_WEB
    10 permit ip 172.16.20.0 0.0.0.255 any (48 matches)
    20 deny tcp 172.16.20.0 0.0.0.255 host 192.168.100.100 eq www
    30 permit ip any any (12 matches)
```
Users in `172.16.20.0/24` are STILL able to open HTTP pages on `192.168.100.100`. Why is line 20 not blocking them?
- A. `eq www` only matches HTTPS (port 443)
- B. Line 10 (`permit ip 172.16.20.0 0.0.0.255 any`) matches all traffic from `172.16.20.0/24` first, so line 20 is never evaluated
- C. `BLOCK_WEB` is missing `deny ip any any` at the bottom
- D. Extended ACLs must be applied outbound on `G0/1` to inspect TCP port 80

<!-- AI-ONLY -->
**答案：B。**
中文大意：依 `show access-lists` 輸出，為何 `172.16.20.0/24` 仍能開啟 `192.168.100.100` 的 HTTP 網頁？
解析：ACL 由上而下命中就停：第 10 行寬泛的 `permit ip 172.16.20.0 0.0.0.255 any` 已經把所有來自該網段的封包（48 matches）全部放行了，第 20 行的具體 `deny` 規則永遠沒有機會被比對到！修正方式是把更具體的 `deny` 移到第 10 行前面（例如序號 `5`）。
<!-- /AI-ONLY -->
