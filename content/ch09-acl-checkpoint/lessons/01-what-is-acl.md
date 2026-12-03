---
id: ch09-l01
title: ACL 是什麼：門禁名單、由上而下、隱形的最後一條
days: [34]
videos: [z023_eRUtSo]
exam: [5.6]
xp: 10
---

## 故事鉤子

封包城的海關今天貼出公告：「有可疑訪客在城裡亂晃，網管部要想辦法擋人。」Rooty 把你叫到門口，指著大門旁邊一個小小的警衛室：「路由器預設是『有路就送』，誰來都放行。要它挑人，得先給它一份名單。」Switchy 在旁邊舉手：「叮！我知道，就是社區大樓的**訪客登記表**！」

## 比喻

叮！想像社區大樓的警衛手上有一張**住戶規則表**，每一行長這樣：「從 A 棟來的 → 放行」「從 B 棟來的 → 拒絕」。訪客來了，警衛**從第一行往下對**，對到第一條符合的就照做，**後面的行他連看都不看**。如果整張表都對不到呢？警衛的最後一行是隱形的：「其他一律不准進。」

這張表只有警衛站的那個門有效，而且**進門**和**出門**可以各放一張不同的表。

**比喻在此為止：**
- 真實的 ACL 看的不是「人」，而是每一個封包（packet）的標頭欄位（來源 IP、目的 IP、port……），而且**每個封包各自獨立判斷**，沒有「這位訪客剛剛進來過」的記憶。
- 警衛是人，會變通；路由器不會，表上怎麼寫它就怎麼做。

## 正式說明

**ACL（Access Control List，存取控制清單）** 是路由器上的一份有順序的規則清單，每一條規則叫 **ACE（Access Control Entry，存取控制項目）**，內容是「符合什麼條件 → permit（放行）或 deny（丟棄）」。

### ACL 的用途

- 本章重點：**封包過濾（packet filter）**。即使路由器有路由可以轉送，ACL 說 deny，封包就會被丟掉。
- ACL 只是「用條件挑出一群封包」的工具，所以也會被別的功能借用：例如 NAT 用 ACL 指出「哪些來源 IP 要被轉換」、QoS 用 ACL 分類流量（第 10 章會看到，這時 ACL **不會**用 `ip access-group` 套到介面上，也不是用來丟封包）。
- ACL 可以比對來源／目的 IP、來源／目的 Layer 4 port 等；CCNA 只需要這幾項。

### 四個必背的運作規則

1. **先建立、再套用。** 在 global config 模式建好 ACL **不會生效**，必須套到某個介面的某個方向（`in` 或 `out`）才有作用。
2. **由上而下比對（top-down），第一個符合就停（first match）。** 後面的條目全部忽略。所以**順序決定結果**。
3. **隱含拒絕（implicit deny）：** 每個 ACL 的最後面有一條看不見的「deny any」。沒對到任何條目的封包會被丟掉。
4. **一個介面、一個方向、最多一個（IPv4）ACL。** 一個介面最多兩個（in 一個、out 一個）；對同方向再套第二個 ACL，會**取代**舊的。

### 方向怎麼想？

- **inbound（in）：** 封包「進入」這個介面時檢查，還沒查路由表（注意：進入介面的封包即使目的是路由器本身，例如 OSPF 或 SSH，也會被 inbound ACL 檢查）。
- **outbound（out）：** 路由器已經決定要從這個介面送出去，**送出前**才檢查；此外，一般介面 **outbound ACL 只過濾穿越（transit）流量，不會過濾路由器本機自己產生的封包**（例如路由器自己發出的 ping 或 Telnet/SSH）。
- 只有「經過這個介面的方向」才會被檢查。把 ACL 掛在 out，進來的封包它完全不看。

### 順序陷阱：同樣兩條，換個位置結果完全不同

| 順序 | 條目 1 | 條目 2 | 來源 192.168.1.5 的封包 |
|---|---|---|---|
| A | permit 192.168.1.0/24 | deny 192.168.0.0/16 | 對到 1 → **permit**（條目 2 不看） |
| B | deny 192.168.0.0/16 | permit 192.168.1.0/24 | 對到 1 → **deny**（條目 2 永遠輪不到） |

### ACL 的種類（先認識，後面課程逐一學）

| | numbered（用數字編號） | named（用名稱） |
|---|---|---|
| **standard** | 只比對**來源 IP** | 同左 |
| **extended** | 比 protocol、來源/目的 IP、來源/目的 port 等 | 同左 |

## 指令與輸出

本課不用指令，只用一個「該放在哪裡」的推演。拓樸（本章挑戰沿用同一張圖）：

```
 PC1 172.16.1.1 ─┐                                                 ┌─ SRV1 192.168.1.100
 PC2 172.16.1.2 ─┴─g0/0 [R1] g0/1 ─┬─ 172.16.2.0/24    s0/0/0 ══ s0/0/0 [R2] g0/0
                                    │  PC3 .1  PC4 .2   203.0.113.1/30  .2     g0/1 ┬─ SRV2 192.168.2.100
                    R1 s0/0/0 ──────┘                                              └─ 192.168.2.0/24
```

> R1：g0/0 = 172.16.1.254/24、g0/1 = 172.16.2.254/24；R2：g0/0 = 192.168.1.254/24、g0/1 = 192.168.2.254/24。

**需求：** 172.16.2.0/24 不准存取 SRV1 所在的 192.168.1.0/24，**但**它仍然要能到 192.168.2.0/24，也不能影響 172.16.1.0/24。ACL 內容（來源是目標子網路，其餘放行）：

```
deny   172.16.2.0 0.0.0.255
permit any
```

同一份 ACL 放在四個位置，已用腳本逐一驗算：

| 放哪裡 | 172.16.2.x → SRV1 | 172.16.2.x → SRV2 | 172.16.1.x → SRV1 | 判定 |
|---|---|---|---|---|
| R1 g0/1 **in** | 擋 | **也擋** | 通 | 擋太多 |
| R1 s0/0/0 **out** | 擋 | **也擋** | 通 | 擋太多 |
| R2 s0/0/0 **in** | 擋 | **也擋** | 通 | 擋太多 |
| R2 g0/0 **out** | 擋 | 通 | 通 | **剛剛好** |

重點：ACL 只寫「來源」時，離來源越近，會順便擋掉來源去其他地方的流量；放在**緊貼目的地**的介面，影響範圍最小。（這條放置規則下一課整理成口訣。）

## 考試會怎麼考

1. **「ACL 建好但沒效果」：** 沒套到介面（`ip access-group`），或套錯方向。
2. **順序題：** 給兩三條 ACE，問某來源 IP 的結果，記得 first match 就停。
3. **隱含拒絕：** 「沒有任何條目符合的封包會怎樣？」→ 被丟掉（dropped）。常見陷阱：ACL 只有 deny 沒有 `permit any`，結果整個介面的流量全死。
4. **一個介面、一個方向、一個 ACL：** 對同方向套第二個 ACL，**最後套的那個生效**，不是兩個一起生效。
5. **方向陷阱：** 回程封包的來源是對方，ACL 方向掛錯時，可能完全沒檢查到想擋的封包，或只擋到回程。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| ACL (Access Control List) | 存取控制清單 | An ordered set of permit/deny rules used to identify and filter packets. |
| ACE (Access Control Entry) | 存取控制項目 | One rule (line) inside an ACL. |
| implicit deny | 隱含拒絕 | An invisible "deny any" at the end of every ACL that drops packets matching no entry. |
| top-down processing | 由上而下比對 | The router checks ACEs in order and stops at the first match. |
| inbound / outbound | 進入／送出方向 | The direction of traffic, relative to the interface, that the ACL is applied to. |
| packet filter | 封包過濾器 | A function that permits or discards packets based on header fields. |

## 記憶口訣

**「先寫表、再掛門；由上往下、中了就停；沒中就殺（deny）。」**

## Check-in

**Q1.** Once an ACL is created in global configuration mode, does it immediately begin filtering traffic passing through the router?
- A. Yes, it filters all interfaces inbound by default
- B. Yes, it filters all interfaces outbound by default
- C. No, it does not take effect until applied to an interface and direction with `ip access-group` (or to VTY lines with `access-class`)
- D. No, it only activates after running `reload`

**Q2.** An ACL contains two ACEs in order:
`10 deny 10.1.1.0 0.0.0.255`
`20 permit 10.1.0.0 0.0.255.255`
What happens to packets sourced from `10.1.1.9` and `10.1.2.9`, respectively?
- A. Both are permitted
- B. Both are denied
- C. `10.1.1.9` is denied (matches line 10); `10.1.2.9` is permitted (matches line 20)
- D. `10.1.1.9` is permitted (matches line 20); `10.1.2.9` is denied (implicit deny)

**Q3.** An ACL contains only one entry: `deny 10.1.1.0 0.0.0.255`, and it is applied outbound on an interface. What happens to a packet sourced from `172.16.0.1`?
- A. Permitted, because it does not match the deny line
- B. Dropped, because it hits the implicit `deny any` at the end of the ACL
- C. Forwarded to the default gateway without filtering
- D. Matched against the next ACL on the same interface

<!-- AI-ONLY -->
**Q1 答案：C。**
中文大意：在 global config 建好 ACL 後，會立刻開始過濾穿越路由器的封包嗎？
解析：不會。ACL 必須以 `ip access-group <ACL> {in|out}` 套到介面方向（或用 `access-class` 套到 VTY 線路）才會生效。

**Q2 答案：C。**
中文大意：ACL 依序為 `10 deny 10.1.1.0 0.0.0.255` 與 `20 permit 10.1.0.0 0.0.255.255`，來源 `10.1.1.9` 與 `10.1.2.9` 的封包各會如何處理？
解析：ACL 由上而下比對、中了就停（first match）：`10.1.1.9` 命中第 10 行直接 **deny**；`10.1.2.9` 不符合第 10 行，往下命中第 20 行 **permit**。

**Q3 答案：B。**
中文大意：一份只有單條 `deny 10.1.1.0 0.0.0.255` 的 ACL 套在介面 out 方向，來源 `172.16.0.1` 的封包會怎樣？
解析：會被**丟掉**！每份 ACL 結尾都有看不見的 **implicit `deny any`**；若沒在最後加上 `permit any`，所有不符合前面條件的流量都會被擋掉。

**答錯引導：** Q3 若答 A（放行），請玩家回想 ACL 結尾那條看不見的最後一行規則是什麼。
<!-- /AI-ONLY -->

## 來源

- Cisco Support — Configuring IP Access Lists（implicit deny、top-down processing、router-generated traffic）：https://www.cisco.com/c/en/us/support/docs/security/ios-firewall/23602-confaccesslists.html
- Cisco IOS XE Security Configuration Guide — Creating an IP Access List and Applying It to an Interface：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/sec_data_acl/configuration/xe-16/sec-data-acl-xe-16-book/sec-create-ip-apply.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 5.6）：https://learningnetwork.cisco.com/s/ccna-exam-topics
