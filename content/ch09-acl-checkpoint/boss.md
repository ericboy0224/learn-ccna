---
id: ch09-boss
chapter: ch09
boss_name: 城門封鎖戰：封包城 ACL 緊急佈防
xp: 50
badge: 城門守衛長
---

# 第 9 章 Boss 戰：城門封鎖戰

```
╔═ 第 9 章 BOSS 戰 · 城門封鎖戰 ═╗
   四關連續情境：Wildcard 計算 + 放置原則 + 序號熱修 + VTY 與 OSPF 排錯
```

## 劇情開場

叮！封包城的城門警報響起！訪客區突然湧入異常掃描流量，有人拿著錯誤的 ACL 設定亂套一通，導致 OSPF 鄰居斷線、正常部門斷網、不該開放的伺服器卻門戶大開。

Rooty 把兩台核心路由器的 Console 線甩給你：「城門現在一團亂。四道關卡，連續過關不能手抖——從算對暗號、選對站位、不斷網熱修，到抓出讓全網癱瘓的真兇。過了，城門鑰匙歸你管。」

> **規則**：全英文題目與選項（模擬 CCNA 實戰），共 4 關（總計 6 小題）。答對至少 5/6 題即可擊敗 Boss、獲得徽章「**城門守衛長**」與 +50 XP！

---

## Stage 1：暗號辨識（Wildcard Mask 陷阱）

前任值班員在 R1 留下兩條奇怪的規則：

```
access-list 10 permit 10.20.5.0 0.0.3.255
access-list 20 deny   192.168.50.0 255.255.255.0
```

**Stage 1 — Q1.** Which statement accurately describes what Cisco IOS matches with ACL 10 and ACL 20?
- A. ACL 10 matches `10.20.5.0`–`10.20.8.255`; ACL 20 is rejected by IOS with a syntax error
- B. ACL 10 matches `10.20.4.0`–`10.20.7.255`; ACL 20 is accepted by IOS and matches any IPv4 address whose last octet is `.0`
- C. ACL 10 matches only `10.20.5.0/24`; ACL 20 matches `192.168.50.0/24`
- D. ACL 10 matches `10.20.4.0`–`10.20.7.255`; ACL 20 matches all hosts in `192.168.50.0/24`

<!-- AI-ONLY -->
**Stage 1 Q1 答案：B。**
中文大意：ACL 10（`10.20.5.0 0.0.3.255`）與 ACL 20（`192.168.50.0 255.255.255.0`）在 Cisco IOS 中實際各匹配什麼？
解析：ACL 10 的第三段 wildcard 為 `3`（區塊大小 4），`5` 歸零到區塊邊界變成 `4`，實際匹配 `10.20.4.0`–`10.20.7.255`；ACL 20 誤填子網遮罩 `255.255.255.0`，IOS **不會報錯**，而是當成 wildcard（前 24 bit 全忽略、只要求末位組為 `.0`）！
<!-- /AI-ONLY -->

---

## Stage 2：站位決策（Standard vs. Extended Placement）

拓樸如下：`LAN-A (172.16.10.0/24)` 接在 R1 `G0/0`，`LAN-B (172.16.20.0/24)` 接在 R1 `G0/1`；R1 `G0/2` 經 WAN 連到 R2 `G0/0`；R2 `G0/1` 接 `SRV-FIN (192.168.10.0/24)`，R2 `G0/2` 接 `SRV-WEB (192.168.20.0/24)`。

**Stage 2 — Q2.** Which placement pair follows Cisco best practices for these two separate requirements?
- Requirement 1: Use a **Standard ACL** to block `LAN-B` from accessing `SRV-FIN` (while still allowing `LAN-B` to reach `SRV-WEB`).
- Requirement 2: Use an **Extended ACL** to block `LAN-A` from accessing TCP port 443 on `192.168.20.100` (inside `SRV-WEB`).
- A. Req 1: R1 `G0/1 in`; Req 2: R2 `G0/2 out`
- B. Req 1: R2 `G0/1 out`; Req 2: R1 `G0/0 in`
- C. Req 1: R2 `G0/0 in`; Req 2: R1 `G0/2 out`
- D. Req 1: R1 `G0/2 out`; Req 2: R1 `G0/0 out`

<!-- AI-ONLY -->
**Stage 2 Q2 答案：B。**
中文大意：哪組放置位置符合 Cisco 最佳實務？（需求 1 用 Standard ACL 擋 LAN-B 到 SRV-FIN 不傷 SRV-WEB；需求 2 用 Extended ACL 擋 LAN-A 到 SRV-WEB 的 TCP 443）
解析：Standard ACL 放**最靠近目的地**（**R2 `G0/1 out`**，只擋進 SRV-FIN 的流量）；Extended ACL 放**最靠近來源**（**R1 `G0/0 in`**，封包一進 R1 就攔截，不浪費 WAN 頻寬）。
<!-- /AI-ONLY -->

---

## Stage 3：線上熱修不斷網（Sequence Numbers & Port Position）

R1 `G0/0 in` 上已經掛了正在運作的 Extended ACL 105：

```
Extended IP access list 105
    10 deny tcp 172.16.10.0 0.0.0.255 eq 80 host 192.168.20.100
    20 permit ip any any (142 matches)
```

用戶回報 `172.16.10.0/24` 竟然還是能連 `192.168.20.100` 的 HTTP（TCP 80），而且還需要順便擋掉對 `192.168.20.100` 的 DNS（UDP 53）查詢。主管嚴禁刪除整份 ACL 105！

**Stage 3 — Q3.** Why is line 10 NOT blocking HTTP requests from `172.16.10.0/24` to `192.168.20.100`?
- A. `eq 80` is placed after the source subnet, so it matches **source port 80** instead of destination port 80
- B. HTTP uses UDP port 80 instead of TCP port 80
- C. Extended ACLs require `eq www` and reject numeric port `80`
- D. Line 20 overrides line 10 because it has more matches

**Stage 3 — Q4.** Which commands safely replace line 10 and insert the UDP 53 deny rule WITHOUT deleting ACL 105?
- A. Global config: `no access-list 105 deny tcp 172.16.10.0 0.0.0.255 eq 80 host 192.168.20.100`, then add both new lines
- B. Enter `ip access-list extended 105`, run `no 10`, add `10 deny tcp 172.16.10.0 0.0.0.255 host 192.168.20.100 eq 80`, and add `15 deny udp 172.16.10.0 0.0.0.255 host 192.168.20.100 eq 53`
- C. Enter `ip access-list extended 105`, add both new rules without sequence numbers so they append as lines 30 and 40
- D. Enter `ip access-list standard 105`, run `no 10`, then re-add the rules

<!-- AI-ONLY -->
**Stage 3 Q3 答案：A。**
中文大意：為何第 10 行沒擋住 `172.16.10.0/24` 到 `192.168.20.100` 的 HTTP 請求？
解析：`eq 80` 錯放在來源網段後面，變成了比對**來源 port 80**（用戶端發起 HTTP 請求時來源埠是隨機高埠，目的埠才是 80）！

**Stage 3 Q4 答案：B。**
中文大意：哪組指令能在不刪除整份 ACL 105 的情況下修正第 10 行並插入 UDP 53 規則？
解析：進 `ip access-list extended 105` 子模式，用 `no 10` 單刪舊第 10 行，再用序號 `10` 與 `15` 插在 `20 permit ip any any` 之前（B）。A 在 global 下 `no access-list 105 ...`，依 CCNA 採用的傳統行為會刪掉整份 ACL 造成安全空窗（新版 IOS 行為依版本而異，故以子模式為準）；C 沒指定序號會接在 `20 permit ip any any` 後面變成死規則；D 用 `standard` 無法編輯 extended 105。
<!-- /AI-ONLY -->

---

## Stage 4：全網癱瘓疑雲（OSPF + VTY `access-class` + Implicit Deny）

最後一關！有人剛在 R1 與 R2 之間的 WAN 介面（R2 `G0/0 in`）掛上一份新的入站過濾清單，並試圖鎖住 R2 的 SSH 登入，結果兩台路由器的 **OSPF 鄰居瞬間斷線**，而且 VTY 的限制設定也沒有如預期生效（R2 上的 VTY 設定有誤）：

```
! R2
ip access-list extended WAN_IN
 10 permit tcp 172.16.10.0 0.0.0.255 any eq 22
 20 permit tcp 172.16.10.0 0.0.0.255 any eq 443
interface GigabitEthernet0/0
 ip access-group WAN_IN in
!
ip access-list standard VTY_ALLOW
 10 permit host 172.16.10.10
line vty 0 15
 login local
 transport input ssh
 ip access-group VTY_ALLOW in
```

**Stage 4 — Q5.** Why did the OSPF adjacency between R1 and R2 drop immediately after `WAN_IN` was applied inbound on R2 `G0/0`?
- A. Outbound ACLs always block locally generated OSPF Hello packets
- B. `WAN_IN` has no rule permitting OSPF (IP protocol 89), so incoming OSPF packets from R1 hit the implicit `deny ip any any`
- C. OSPF uses TCP port 89, which conflicts with TCP port 22
- D. `VTY_ALLOW` blocked OSPF packets on `line vty 0 15`

**Stage 4 — Q6.** What is wrong with the VTY line configuration on R2, and how should it be fixed?
- A. `line vty 0 15` uses `ip access-group` instead of `access-class VTY_ALLOW in`
- B. `VTY_ALLOW` must end with `permit any`
- C. `access-class` must be applied in the `out` direction to filter incoming SSH sessions
- D. `VTY_ALLOW` must be configured as an Extended ACL numbered `1–99`

<!-- AI-ONLY -->
**Stage 4 Q5 答案：B。**
中文大意：套用 `WAN_IN` 到 R2 `G0/0 in` 後，為何 R1 與 R2 的 OSPF 鄰居立刻斷線？
解析：Inbound ACL 會過濾進入該介面、目的地為路由器本身的控制平面封包；`WAN_IN` 沒有放行 **OSPF（IP protocol 89）**，因此 R1 送來的 OSPF Hello 全被結尾的 implicit `deny ip any any` 丟棄！補上 `permit ospf any any`（或限定鄰居網段）即可恢復。

**Stage 4 Q6 答案：A。**
中文大意：R2 的 VTY 線路設定錯在哪裡、該怎麼修？
解析：VTY 線路下不能用 `ip access-group`（真實 IOS 會報 `% Invalid input`），必須改用 **`access-class VTY_ALLOW in`**！

### Boss 戰結算與第 10 章伏筆

- **通過條件**：答對 5/6 題以上。
  - **全對（6/6）**：+50 XP，獲得徽章「**城門守衛長**」。Rooty 點點頭：「城門守住了，連 OSPF 和 VTY 陷阱都沒中招——還行。」
  - **5/6**：+50 XP，獲得徽章，並將錯題對應主題記錄到 `.player/progress.yaml` 的 `weak_topics`。
  - **4/6 以下**：Boss 未擊敗，建議回顧 `cheatsheet.md` 與對應課程後再戰，並記錄弱點主題。
- **通關劇情（引導進入第 10 章）**：
  城門安靜了下來，但你回頭看了一眼監控終端：不同路由器的時間戳記差了 12 年、新接上來的電腦全拿到 `169.254.x.x`、全公司正擠著想連外網。Rooty 把一串新鑰匙丟進你手裡：「守門過關了。現在上樓——**IP 服務中心**（第 10 章），學會怎麼讓整座城市自動發 IP、對時、查名字、做 NAT 上網，還有替語音電話開專用車道！」
<!-- /AI-ONLY -->
