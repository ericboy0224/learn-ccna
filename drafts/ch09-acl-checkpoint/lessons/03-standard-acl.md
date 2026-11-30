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

`show access-lists` 會顯示每條 ACE 的**命中次數**，除錯很好用。`remark` 只在 running-config 看得到：`show running-config | section access-list`。

**編輯**（插入、刪除單行、resequence）留到 Day 35 第一課。先記住：named ACL 與 numbered ACL 用 global 模式新增時，新規則都**接在最後面**。

同樣需求用 numbered：`access-list 10 deny host 172.16.1.2` 與 `access-list 10 permit any`，套用一樣是 `ip access-group 10 out`。

## 考試會怎麼考

- **陷阱 1**：離來源近 vs 離目的地近。Standard 要「靠近目的地」；Extended 之後學，相反。
- **陷阱 2**：忘記 `permit any`——implicit deny 把其他人也擋了。
- **陷阱 3**：指令混用：numbered 用 `access-list`，named 用 `ip access-list standard`；套用都是 `ip access-group`（不是 `access-list`）。
- **陷阱 4**：編號 100–199 是 extended，不能拿來建 standard ACL（編號範圍是 1–99、1300–1999）。
- **陷阱 5**：方向。把 Standard ACL 套在靠近來源的介面（in），那個來源去**任何地方**都被擋；題目問「最佳位置」時別選這個。
- 看輸出題：`show access-lists` 看到序號 10、20，要能判斷哪條先比對。

## 記憶口訣

**「Standard 看來源，站在目的地；Extended 看全部，站在來源邊。」**
編號：**「標準 1–99，延伸 100–199」**。

## Check-in

**Q1.** Standard numbered ACL 可以用哪些編號？

**Q2.** 想只擋 `172.16.2.0/24` 進入 `192.168.1.0/24`（R2 g0/0 連接該網段），ACL 該套在哪個介面、哪個方向？

**Q3.** `access-list 7 deny 10.1.1.0 0.0.0.255` 這份 ACL 只有這一條，套在介面後，其他來源（例如 `10.2.2.2`）的流量會怎樣？為什麼？

<!-- AI-ONLY -->
**Q1 答案：** 1–99 與 1300–1999。

**Q2 答案：** R2 的 g0/0，**out**（靠近目的地、離開該介面時檢查）。ACE：`deny 172.16.2.0 0.0.0.255`，再 `permit any`。

**Q3 答案：** 全部被丟棄。ACL 只有一條 deny，其餘來源命中 implicit deny；要放行其他人必須補 `access-list 7 permit any`。
<!-- /AI-ONLY -->
