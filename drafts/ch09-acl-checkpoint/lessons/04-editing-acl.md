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

序號被排成 1、2、3、4、5，中間沒空位可插。用 `ip access-list resequence 199 5 10` 之後，這五條變成 **5、15、25、35、45**，順序不變。它對 standard、extended、numbered、named 都有效。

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
整份 ACL 1 消失，`show access-lists 1` 沒有輸出。若這份 ACL 還套在介面上，後果取決於 IOS：ACL 不存在時，套用的介面通常變成不過濾。

## 考試會怎麼考

- **陷阱 1**：「`no access-list 1 deny ...` 會怎樣？」答案是**刪掉整份 ACL**，不是那一條。
- **陷阱 2**：Global 模式新增的規則一定在最後；想插在中間要用 named 子模式指定序號，或先 resequence。
- **陷阱 3**：`resequence` 後規則的**相對順序**不變，只換序號。看懂 `resequence 199 5 10` 的兩個數字：起始 5、遞增 10。
- **陷阱 4**：`show running-config` 看 numbered ACL 不會顯示序號，序號要看 `show access-lists`。
- **陷阱 5**：新規則插到 `permit any` **後面**是沒效的，因為前面已經全部放行。

## 記憶口訣

**「要動刀，進子模式；`no` 加序號，只刪一行。」**
**「global 模式，`no` 一下全家沒。」**

## Check-in

**Q1.** `no access-list 10 permit 10.1.1.0 0.0.0.255` 對 ACL 10 的效果是？
A. 只刪那條　B. 整份 ACL 10 被刪　C. 指令被拒絕　D. 變成 deny

**Q2.** 一份 ACL 序號是 1、2、3、4、5，下哪個指令後可以輕鬆在中間插規則？

**Q3.** 現有序號 10、20、40，想在 20 與 40 之間插入一條，要在哪裡做、怎麼做？

<!-- AI-ONLY -->
**Q1 答案：** B。Global 模式的 numbered ACL 不能單獨刪除一條，`no` 會刪整份。

**Q2 答案：** `ip access-list resequence <ACL> 10 10`（global 模式；起始 10、遞增 10），之後序號變成 10、20、30、40、50。

**Q3 答案：** 進入 `ip access-list standard|extended <編號或名稱>`，輸入帶序號的規則，如 `30 deny ...`；30 介於 20 與 40 之間，會被插在中間。
<!-- /AI-ONLY -->
