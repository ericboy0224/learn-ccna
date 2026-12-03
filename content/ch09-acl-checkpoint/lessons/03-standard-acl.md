---
id: ch09-l03
title: Standard ACL：只看來源的守衛
days: [34]
videos: [z023_eRUtSo]
exam: [5.6]
xp: 10
---

## 故事鉤子

城裡的 R1 後面有兩條住宅街（`172.16.1.0/24`、`172.16.2.0/24`），R2 後面是伺服器農場（`192.168.1.0/24`、`192.168.2.0/24`）。民眾投訴：PC2（`172.16.1.2`）老是去敲 Server2 的門。Rooty 說：「請 PC2 以後別去，其他人不受影響。守衛要站哪？別站錯，站錯會誤傷全城。」

## 比喻

叮！Standard ACL 是**只看名牌的警衛**。他只認「來源 IP」這張名牌，不管你要去哪個房間、找哪個人（目的地、port 一概不看）。所以站位很重要：如果他站在「出發的大門」，那個人就被擋在**所有地方**之外；如果他站在「**目的地房間的門口**」，就只擋進那個房間。

> 比喻在此為止：在網路裡，讓封包一路跑到最靠近目的地的路由器才丟棄，會白白消耗沿途頻寬與路由器 CPU，這也是為什麼需要針對特定目的／協定過濾時，實務上會改用下一段要學的 Extended ACL。

## 正式說明

**Standard ACL**：只比對**來源 IP**。分兩種寫法：

| | Numbered（編號） | Named（命名） |
|---|---|---|
| 編號範圍 | **1–99、1300–1999** | 自取名稱 |
| 進入方式 | `access-list N ...`（global） | `ip access-list standard NAME` 進入子模式 |
| 編輯 | 傳統只能整份重寫，新版 IOS 可進子模式編輯 | 可用序號插入/刪除單行 |

**放置原則：Standard ACL 靠近目的地（destination）**。因為它只看來源，放在離來源近的地方，會把該來源送往**所有**目的地的流量都擋掉。

```
PC2 172.16.1.2 ─┐                                 ┌─ Server1 net 192.168.1.0/24
                R1 ═══ 203.0.113.0/30 ═══ R2 g0/0 ┤
PC3 172.16.2.1 ─┘                           g0/1 └─ Server2 net 192.168.2.0/24
                                              ▲
                          ACL 套這裡：g0/1 out（只擋進 Server2 區的流量）
```

序號：未指定時從 `10` 開始，每條加 10，方便之後插入。`remark` 是備註，不影響比對。

## 指令與輸出

需求：`172.16.1.2` 不能進 `192.168.2.0/24`，其他人照常。在 **R2** 設定：

```
R2(config)# ip access-list standard BLOCK_PC2
R2(config-std-nacl)# remark PC2 is not welcome at Server2
R2(config-std-nacl)# deny host 172.16.1.2
R2(config-std-nacl)# permit any
R2(config-std-nacl)# exit
R2(config)# interface g0/1
R2(config-if)# ip access-group BLOCK_PC2 out
R2(config-if)# end
R2# show access-lists
Standard IP access list BLOCK_PC2
    10 deny   172.16.1.2 (4 matches)
    20 permit any (12 matches)
R2# show ip interface g0/1 | include access list
  Outgoing access list is BLOCK_PC2
  Inbound  access list is not set
```

`show access-lists` 會顯示每條 ACE 的**命中次數**，除錯很好用。`remark` 一定會出現在 running-config（`show running-config | section access-list`）；它是否也出現在 `show access-lists` 輸出中，依 IOS 版本而異（以官方文件／實機為準），所以本課範例輸出省略 remark 行。

**編輯**（插入、刪除單行、resequence）留到下一課（第 4 課）。先記住：named ACL 與 numbered ACL 用 global 模式新增時，新規則都**接在最後面**。

同樣需求用 numbered：`access-list 10 deny host 172.16.1.2` 與 `access-list 10 permit any`，套用一樣是 `ip access-group 10 out`。

## 考試會怎麼考

- **陷阱 1**：離來源近 vs 離目的地近。Standard 要「靠近目的地」；Extended 之後學，相反。
- **陷阱 2**：忘記 `permit any`——implicit deny 把其他人也擋了。
- **陷阱 3**：指令混用：numbered 用 `access-list`，named 用 `ip access-list standard`；套用都是 `ip access-group`（不是 `access-list`）。
- **陷阱 4**：編號 100–199 是 extended，不能拿來建 standard ACL（編號範圍是 1–99、1300–1999）。
- **陷阱 5**：方向。把 Standard ACL 套在靠近來源的介面（in），那個來源去**任何地方**都被擋；題目問「最佳位置」時別選這個。
- 看輸出題：`show access-lists` 看到序號 10、20，要能判斷哪條先比對。

## Exam Keywords

| English term | 中文 | 一句英文定義（考試措辭） |
|---|---|---|
| standard ACL | 標準存取控制清單 | An ACL that filters traffic based solely on the source IPv4 address (numbered `1–99` or `1300–1999`, or named). |
| numbered ACL | 編號式 ACL | An ACL identified by a number (`1–99` / `1300–1999` for standard; `100–199` / `2000–2699` for extended). |
| named ACL | 命名式 ACL | An ACL configured with `ip access-list standard <name>` using a descriptive name and sequence-numbered editing. |
| `ip access-group` | 介面套用 ACL | Interface command that activates an ACL in the `in` or `out` direction. |
| `remark` | ACL 備註 | A descriptive comment inside an ACL that has no effect on packet filtering and appears in `running-config`. |
| closest to destination | 靠近目的地原則 | The recommended placement for standard ACLs to avoid inadvertently blocking traffic to other destinations. |

## 記憶口訣

**「Standard 看來源，站在目的地；Extended 看全部，站在來源邊。」**
編號：**「標準 1–99（延伸區 1300–1999），延伸 100–199（延伸區 2000–2699）」**。

## Check-in

**Q1.** Which two numeric ranges are valid for a Standard Numbered IPv4 ACL on Cisco IOS? (Choose two.)
- A. `1–99`
- B. `100–199`
- C. `1300–1999`
- D. `2000–2699`

**Q2.** You must use a **Standard ACL** to block `172.16.2.0/24` from reaching `192.168.1.0/24` (connected to Router R2's `G0/0` interface) while still allowing `172.16.2.0/24` to reach other networks behind R2. Where should the ACL be applied?
- A. R1 `G0/1` inbound
- B. R1 `S0/0/0` outbound
- C. R2 `S0/0/0` inbound
- D. R2 `G0/0` outbound

**Q3.** A router has `access-list 7 deny 10.1.1.0 0.0.0.255` with no other entries, applied outbound on `G0/0`. What happens to packets sourced from `10.2.2.2`?
- A. They are permitted because they do not match `10.1.1.0/24`
- B. They are dropped by the implicit `deny any` at the end of ACL 7
- C. They are forwarded only if `remark` is added
- D. They trigger an IOS syntax error on `G0/0`

<!-- AI-ONLY -->
**Q1 答案：A、C。**
中文大意：Cisco IOS 上 Standard Numbered IPv4 ACL 有效的兩段編號範圍是？（複選兩項）
解析：Standard Numbered ACL 為 **`1–99`** 與擴充區 **`1300–1999`**；`100–199` 與 `2000–2699` 是 Extended ACL。

**Q2 答案：D。**
中文大意：必須用 Standard ACL 只擋 `172.16.2.0/24` 進入接在 R2 `G0/0` 的 `192.168.1.0/24`（不影響其他目的），應套在哪個介面與方向？
解析：Standard ACL 只看來源 IP，必須放在**最靠近目的地**的位置，也就是 **R2 `G0/0` outbound**；若放在 A/B/C 會把 `172.16.2.0/24` 去 `192.168.2.0/24` 的流量一併誤擋。

**Q3 答案：B。**
中文大意：ACL 7 只有一條 `deny 10.1.1.0 0.0.0.255` 並套在 `G0/0 out`，來源 `10.2.2.2` 的封包會發生什麼事？
解析：全部被**丟棄**！因為 ACL 結尾有隱含的 `deny any`，必須在最後補上 `access-list 7 permit any` 才能放行其他來源。

**答錯引導：** Q2 若選 A/B/C，請玩家追蹤 `172.16.2.1` 往 `192.168.2.100` 的封包會不會也經過那個介面。
<!-- /AI-ONLY -->

## 來源

- Cisco Support — Configuring IP Access Lists（Standard ACL 範圍 `1–99` / `1300–1999` 與靠近目的地原則）：https://www.cisco.com/c/en/us/support/docs/security/ios-firewall/23602-confaccesslists.html
- Cisco IOS XE Security Configuration Guide — Creating an IP Access List and Applying It to an Interface：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/sec_data_acl/configuration/xe-16/sec-data-acl-xe-16-book/sec-create-ip-apply.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 5.6）：https://learningnetwork.cisco.com/s/ccna-exam-topics
