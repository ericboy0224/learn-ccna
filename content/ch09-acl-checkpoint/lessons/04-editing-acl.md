---
id: ch09-l04
title: 編輯 ACL：別一刪就把整份刪光
days: [35]
videos: [dUttKY_CNXE]
exam: [5.6]
xp: 10
---

## 故事鉤子

Rooty 丟來一份 ACL：「第三條寫錯了，刪掉。」你敲下 `no access-list 1 deny 192.168.3.0 0.0.0.255`，回車，整份 ACL 1 **不見了**。Switchy 倒抽一口氣：「叮！你把整本訪客名冊都撕了！」這一課教你怎麼只拆一頁。

## 比喻

叮！**Global 模式的 numbered ACL 像用原子筆寫在名冊上**：一行寫錯，只能換整本。而**進到 named 子模式編輯**，就像用可擦式便利貼：每張貼了號碼，能單獨撕下、也能夾在兩張之間。

> 比喻在此為止：拆掉整本名冊不只是重寫麻煩——如果這份 ACL 正套用在線上介面，整份被刪掉的瞬間，Cisco IOS 面對「介面引用了一張不存在的 ACL」會**直接不過濾（全數放行，fail open）**，造成嚴重資安缺口！因此實務上務必進子模式按序號修改。

## 正式說明

**兩種輸入方式**（都能用在 numbered ACL）

| | Global 模式 | Named 子模式 |
|---|---|---|
| 指令 | `access-list 1 deny ...` | `ip access-list standard 1`，再輸入 ACE |
| 新規則位置 | **只能加在最後**（序號 = 目前最大 + 10） | 可指定序號，**插在中間** |
| 刪單行 | **不行**：`no access-list 1 ...` 會刪掉**整份** | `no 30` 刪第 30 號 |

重點：用子模式輸入 numbered ACL，`show running-config` 仍然顯示成傳統 `access-list 1 ...` 的樣子，沒有差別；子模式只是**編輯工具**。所以常見做法是：global 模式先建好，需要編輯時進 `ip access-list standard 1`（或 `extended 100`）。

**Resequence（重新編號）**

`ip access-list resequence <ACL 名稱或編號> <起始序號> <遞增值>`（在 global 模式）

序號被排成 1、2、3、4、5，中間沒空位可插。用 `ip access-list resequence 199 5 10` 之後，這五條變成 **5、15、25、35、45**，順序不變。它在真實 Cisco IOS / IOS-XE 對 standard、extended、numbered、named 都有效（**Packet Tracer 提醒**：本章查核時未能找到 Cisco 官方文件說明 Packet Tracer 是否支援 `ip access-list resequence`（社群說法互相矛盾，且依 PT 版本而異），也未實機測試；若在 PT 收到 `% Invalid input detected`，屬正常現象，請改用子模式 `no <序號>` 或重建。另外 PT 對「numbered ACL 用序號編輯」的支援也依版本而異，本章 Packet Tracer 挑戰只用 named ACL 來避開此問題）。

## 指令與輸出

```
R1# show access-lists 1
Standard IP access list 1
    10 deny   192.168.1.0, wildcard bits 0.0.0.255
    20 deny   192.168.2.0, wildcard bits 0.0.0.255
    30 deny   192.168.3.0, wildcard bits 0.0.0.255
    40 permit any

R1# configure terminal
R1(config)# ip access-list standard 1
R1(config-std-nacl)# no 30
R1(config-std-nacl)# 30 deny 192.168.30.0 0.0.0.255
R1(config-std-nacl)# end
R1# show access-lists 1
Standard IP access list 1
    10 deny   192.168.1.0, wildcard bits 0.0.0.255
    20 deny   192.168.2.0, wildcard bits 0.0.0.255
    30 deny   192.168.30.0, wildcard bits 0.0.0.255
    40 permit any
```

**陷阱示範**：

```
R1(config)# no access-list 1 deny 192.168.3.0 0.0.0.255
R1(config)# do show access-lists 1
R1(config)#
```
整份 ACL 1 消失，`show access-lists 1` 沒有輸出。這是 CCNA 教材與考試採用的傳統行為（Cisco 社群資料指出舊版 IOS 會整份刪除；新版 IOS 對 global 模式 `no access-list` 的實際行為依版本而異，我們沒有找到官方文件明確說明，所以請一律用子模式 `no <序號>` 單刪一行）。若這份 ACL 還套在介面上，後果取決於 IOS：ACL 不存在時，套用的介面通常變成不過濾。

## 考試會怎麼考

- **陷阱 1**：「`no access-list 1 deny ...` 會怎樣？」答案是**刪掉整份 ACL**，不是那一條。
- **陷阱 2**：Global 模式新增的規則一定在最後；想插在中間要用 named 子模式指定序號，或先 resequence。
- **陷阱 3**：`resequence` 後規則的**相對順序**不變，只換序號。看懂 `resequence 199 5 10` 的兩個數字：起始 5、遞增 10。
- **陷阱 4**：`show running-config` 看 numbered ACL 不會顯示序號，序號要看 `show access-lists`。
- **陷阱 5**：新規則插到 `permit any` **後面**是沒效的，因為前面已經全部放行。

## Exam Keywords

| English term | 中文 | 一句英文定義（考試措辭） |
|---|---|---|
| sequence number | 序號 | An integer (default start 10, increment 10) assigned to each ACE so entries can be inserted or deleted individually. |
| `ip access-list standard <num>` | 以命名子模式編輯編號 ACL | Enters named ACL configuration mode for an existing numbered ACL to insert or delete individual lines by sequence number. |
| `ip access-list resequence` | 重新編號 ACL | Global command that renumbers all ACEs using a specified starting number and increment without changing rule order. |
| `no access-list <num>` | 刪除整份編號 ACL | Removes the entire numbered ACL in global config; even specifying one ACE after `no access-list <num>` deletes the whole list. |
| `show access-lists` | 檢視 ACL 與序號 | Displays all configured ACLs, their sequence numbers, and per-ACE match counters. |

## 記憶口訣

**「要動刀，進子模式；`no` 加序號，只刪一行。」**
**「global 模式，`no` 一下全家沒。」**

## Check-in

**Q1.** An administrator enters `no access-list 10 permit 10.1.1.0 0.0.0.255` in global configuration mode. What is the effect on ACL 10?
- A. Only that single permit entry is removed
- B. The entire numbered ACL 10 is deleted
- C. IOS rejects the command with a syntax error
- D. The entry is converted from `permit` to `deny`

**Q2.** An ACL currently has sequence numbers `1`, `2`, `3`, `4`, and `5`, leaving no gap to insert a rule between lines 2 and 3. Which global command renumbers the entries to `10, 20, 30, 40, 50` on Cisco IOS?
- A. `access-list 10 resequence 10 10`
- B. `ip access-list resequence 10 10 10`
- C. `resequence ip access-list 10 10`
- D. `ip access-group resequence 10 10`

**Q3.** Numbered ACL 1 currently has sequence numbers `10`, `20`, and `40`. How can you insert a new deny rule between lines `20` and `40` without deleting ACL 1?
- A. Enter `access-list 1 30 deny ...` in global config
- B. Enter `ip access-list standard 1`, then type `30 deny ...`
- C. Run `no access-list 1`, then retype lines 10, 20, 30, 40
- D. Enter `interface g0/0` and type `ip access-group 1 30 deny ...`

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：在 global config 模式輸入 `no access-list 10 permit 10.1.1.0 0.0.0.255`，對 ACL 10 的效果是什麼？
解析：依 CCNA 考試採用的傳統行為，Global 模式的 numbered ACL 不能單刪一行，下 `no access-list 10 ...` 會把**整份 ACL 10 刪除**！（若當時仍套在介面上，介面會暫時變成不過濾。新版 IOS 的實際行為依版本而異，故實務一律改用子模式。）

**Q2 答案：B。**
中文大意：ACL 10 序號排滿 1–5 沒空位，哪個真實 IOS 全域指令能將它重排為 10、20、30、40、50？
解析：`ip access-list resequence <ACL名稱或編號> <起始值> <遞增值>` → `ip access-list resequence 10 10 10`。（提醒：Packet Tracer 是否支援此指令未經確認。）

**Q3 答案：B。**
中文大意：編號 ACL 1 現有序號 10、20、40，怎麼不刪整份就在 20 與 40 之間插入規則？
解析：用 named 子模式編輯 numbered ACL：進 `ip access-list standard 1`，再直接輸入帶序號 `30 deny ...` 的 ACE 即可。

**答錯引導：** Q1 若選 A，強調「想單刪一行，一定要先進 `ip access-list standard 10` 子模式再用 `no <序號>`！」
<!-- /AI-ONLY -->

## 來源

- Cisco IOS XE Security Configuration Guide — Editing an IP Access List Using Sequence Numbers（`ip access-list resequence` 與子模式編輯編號 ACL）：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/sec_data_acl/configuration/xe-16/sec-data-acl-xe-16-book/sec-acl-seq-num.html
- Cisco Support — Configuring IP Access Lists：https://www.cisco.com/c/en/us/support/docs/security/ios-firewall/23602-confaccesslists.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 5.6）：https://learningnetwork.cisco.com/s/ccna-exam-topics
