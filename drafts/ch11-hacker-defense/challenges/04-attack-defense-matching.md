---
id: ch11-c04
title: 對症下藥：攻擊與防禦配對
type: matching
xp: 30
topics: [attack-types, cia, dhcp-snooping, dai, port-security, mfa, user-awareness, physical-access-control]
---

# 挑戰 4：對症下藥

## 任務

Rooty 在牆上貼了三排卡片：左邊是 Hex 用過（或可能用）的招式，中間是它打的 CIA 項目，右邊是你的防禦手段。「配錯一張，就是放 Hex 進城。三部分都做完才算過。」

English task: *Match 10 attacks to their primary CIA triad impact and mitigation technique, classify 10 behaviors across Port Security (PS), DHCP Snooping (DS), and DAI, and diagnose 7 security incident scenarios.*

## 第一部分：攻擊 ↔ 打的 CIA 項目 ↔ 最對症的防禦

**攻擊（編號 1–10）**

1. DHCP starvation（耗盡）：用大量偽造 MAC 送 DHCP Discover，吃光位址池
2. Rogue DHCP server（冒牌 DHCP 伺服器）：搶先回 Offer，把自己塞成預設閘道
3. ARP spoofing / poisoning：用偽造的 gratuitous ARP 宣稱「閘道 IP＝我的 MAC」
4. MAC flooding：從單一介面灌入大量偽造來源 MAC，塞滿交換器的 MAC 位址表，使交換器開始 flood frame
5. Reconnaissance：`nslookup`、`whois`、掃描開放埠
6. TCP SYN flood（偽造來源 IP）
7. DDoS：被感染的 botnet 同時灌同一個目標
8. Vishing：打電話假冒 IT 部門騙密碼
9. Tailgating：跟著授權人員溜進網路機房
10. Dictionary / brute-force：用字典或窮舉猜密碼

**CIA 項目（選 C、I、A，可複選，如 `C+I`）**

**防禦手段（A–I，可重複使用）**

| 代號 | 防禦手段 |
|---|---|
| A | Port security：限制每個介面的 MAC 數量（`maximum`） |
| B | DHCP snooping：untrusted 口丟棄 OFFER/ACK/NAK，並用 `limit rate` 限速 |
| C | Dynamic ARP Inspection（DAI）：以 binding table 驗證 ARP 的 sender MAC/IP |
| D | User awareness 與 user training |
| E | Physical access control（門禁 + 生物辨識） |
| F | 強密碼政策 + MFA（multi-factor authentication） |
| G | 在網路邊界與主機層做 DoS 緩解（流量過濾、清洗、備援）；單靠 L2 交換器功能不足 |
| H | 減少對外公開的資訊與暴露面（它本身是公開資訊的蒐集，不算「攻擊」） |
| I | 以上皆非 |

請寫出每個編號的「CIA 項目」與「防禦代號」（每個攻擊選一個**最對症**的防禦）。

## 第二部分：功能 ↔ L2 安全功能

下列敘述分別屬於哪個功能？選項：**PS**（port security）、**DS**（DHCP snooping）、**DAI**、**兩個以上都是**（寫出是哪些）。

1. 預設所有介面都是 untrusted，管理者要自己指定 trusted。
2. 預設 maximum 為 1，violation mode 預設為 shutdown。
3. 在 untrusted 口收到 DHCP OFFER 會直接丟棄。
4. 用 sender MAC 與 sender IP 對照 DHCP snooping binding table。
5. 違規時可能讓介面進入 err-disabled，且可用 `errdisable recovery` 自動恢復。
6. 啟用時沒有全域開關，只有 `... vlan <id>` 這種針對 VLAN 的指令。
7. 可以把允許的位址「黏」進 running-config（sticky）。
8. 預設 untrusted 介面就有 15 pps 的限速。
9. 預設不限速、設定單位只有 pps（沒有 burst interval）。
10. 能擋掉「單一 MAC 的冒牌 DHCP 伺服器」，而光靠 `maximum 1` 擋不住它。

## 第三部分：情境判斷（寫出「攻擊名稱」與「最關鍵的一個設定或措施」）

S1. 會議室網路孔接上一台設備後，DHCP 伺服器的位址池在 30 秒內全被租光；交換器該介面的 MAC 表有數千筆。
S2. 一名員工的 PC 拿到的預設閘道是 192.168.10.66，而公司的閘道是 192.168.10.1；路由器的 DHCP binding 沒有這台 PC。
S3. PC1 的 ARP 表中，192.168.10.1 突然對應到一個不是路由器的 MAC；PC1 的流量被某台筆電轉送。
S4. 官網在促銷日被灌爆，來源 IP 分散在世界各地，而且都是受感染的家用 IoT 設備。
S5. 清潔人員的門禁卡被複製，Hex 持卡進入網路機房。公司想要「卡片被盜也進不去」。
S6. 某員工收到「本月薪資調整，請登入此連結確認」的簡訊。
S7. 交換器 Gi0/2 因 DHCP 訊息速率太高進入 err-disabled，Hex 的筆電還插著。你要怎麼恢復？

## 驗收條件

- 第一部分 10 題、第二部分 10 題、第三部分 7 題，答對 80% 以上（至少 22 題）才算過。
- 第三部分至少要寫出「攻擊名稱」與「一個正確的防禦」才算對一題；S7 要寫對順序。

English check: *At least 80% accuracy (22/27 items) across Parts 1–3, including exact remediation order for S7 (remove offending host before `shutdown`/`no shutdown` or recovery).*

## 提示

- **L1（方向）**：先問「這招打的是機密性、完整性還是可用性？」再問「發生在 L2 的哪一種訊息：MAC、DHCP、ARP，還是根本不是 L2？」
- **L2（具體）**：三個 L2 功能各管一種訊息：port security 看「來源 MAC 與數量」，DHCP snooping 看「DHCP 訊息誰發、發多快」，DAI 看「ARP 訊息的 sender 欄位對不對得上 binding table」。非 L2 的題目（社交工程、密碼、實體）想想資安計畫三要素與 MFA。
- **L3（近乎答案）**：2、3 是兩種不同的 DHCP 攻擊，防禦重點分別是限速與丟棄伺服器訊息。S5 要用到「兩種不同類別」的因素。S7 的順序是「先拔裝置，再 shutdown / no shutdown 或等 recovery」，其餘自己配。

## AI-ONLY

<!-- AI-ONLY -->
**第一部分標準答案**

| # | 攻擊 | CIA | 最對症的防禦 | 說明 |
|---|---|---|---|---|
| 1 | DHCP starvation | A | B 或 A 皆算對 | DHCP snooping rate limit 擋 DHCP 訊息速率；port security `maximum` 限制單口 MAC 數量，同樣能擋偽造大量 MAC。兩者皆可，說明理由即可 |
| 2 | Rogue DHCP server | C+I（MITM） | B | untrusted 口丟棄 OFFER/ACK/NAK。單一 MAC 的冒牌伺服器用 port security 擋不住 |
| 3 | ARP spoofing | C+I | C | DAI 比對 binding table |
| 4 | MAC flooding | A（兼有 C：frame 被 flood 可被偷看） | A | Port security 限制每口 MAC 數量。耗盡攻擊的副作用之一；答 A 即可，C 為加分 |
| 5 | Reconnaissance | 本身不直接破壞 CIA（蒐集公開資訊） | H | 不算攻擊本身；若硬要選 CIA 可寫「無／為後續攻擊鋪路」 |
| 6 | TCP SYN flood | A | G | 偽造來源 IP 所以 SYN-ACK 不會回到攻擊者 |
| 7 | DDoS | A | G | Botnet 來源分散 |
| 8 | Vishing | C（及後續 I） | D | 攻擊的是人 |
| 9 | Tailgating | C（及後續 I、A） | E | 實體門禁 + 生物辨識；亦可加 D |
| 10 | Dictionary / brute force | C | F | 強密碼 + MFA |

**第二部分標準答案**

1. DS 與 DAI（兩者預設都是全部 untrusted）。
2. PS。
3. DS。
4. DAI。
5. 三個都是：PS（`psecure-violation`）、DS（`dhcp-rate-limit`）、DAI（`arp-inspection`）。
6. DAI（DHCP snooping 還有全域指令 `ip dhcp snooping`；port security 是介面指令，不適用這句）。
7. PS。
8. DAI（untrusted 口預設 15 pps；trusted 口預設不限速）。
9. DS（DHCP snooping 的 rate limit 預設關閉、只有 pps；DAI 才有 burst interval）。
10. DS（用 trust 與丟棄 OFFER；`maximum 1` 只看 MAC 數量，單一 MAC 的冒牌伺服器不會超標）。

**第三部分標準答案**

- S1：DHCP starvation（MAC 偽造 + DoS）。關鍵：port security `switchport mode access` + `switchport port-security maximum 1` + violation shutdown；同時 DHCP snooping `limit rate`。先拔裝置，R1 `clear ip dhcp binding *`。
- S2：Rogue DHCP server / DHCP poisoning（MITM）。關鍵：DHCP snooping，連 R1 的口設 `ip dhcp snooping trust`，其他口保持 untrusted，OFFER 被丟。
- S3：ARP spoofing / ARP poisoning（MITM）。關鍵：DAI（`ip arp inspection vlan <id>`，上行口 `ip arp inspection trust`），依賴 DHCP snooping 的 binding table。
- S4：DDoS（botnet，打 A）。關鍵：非 L2 功能可解，需要上游過濾、流量清洗、備援；L2 的 port security 等無法解決。
- S5：卡片被盜 = 只有「something you have」，要加第二個類別：something you are（指紋）或 something you know（PIN），即 MFA 的 physical access control。
- S6：Smishing（SMS phishing，社交工程）。關鍵：user awareness / training，不要點連結；公司可做模擬釣魚。
- S7：先移除違規裝置；再 `shutdown` → `no shutdown`，或 `errdisable recovery cause dhcp-rate-limit`（預設 300 秒檢查）。**順序錯誤**（裝置還在就恢復）會再度被關或被灌；若是 port security 動態學到的 MAC，違規裝置甚至可能成為新的合法 MAC。

**常見錯誤**

| 錯誤答法 | 說明 |
|---|---|
| 把 reconnaissance 當成「攻擊」並要求 L2 功能防禦 | 它蒐集的是公開資訊，不是 L2 問題 |
| 把 rogue DHCP server 的防禦寫成 port security | 單一 MAC 通過 `maximum 1`，要用 DHCP snooping |
| 把 DAI 當成能獨立運作 | 它靠 binding table（或 ARP ACL） |
| 把視網膜 + 指紋當成 MFA | 兩者都是 something you are |
| 把 ARP spoofing 當成 DoS | 它主要打 C 與 I |
<!-- /AI-ONLY -->

## 來源

- CCNA 200-301 v1.1 考綱 5.1、5.2、5.4、5.7、5.8 — https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）
- Cisco Catalyst Layer 2 Security（Port Security、DHCP Snooping、DAI）— https://www.cisco.com/ （經 WebSearch 摘要確認）。
