---
id: ch09-l02
title: Wildcard Mask：反過來的子網遮罩
days: [34]
videos: [z023_eRUtSo]
exam: [5.6]
xp: 10
---

## 故事鉤子

Rooty 在白板上寫 `access-list 1 deny 192.168.1.0 255.255.255.0`，然後盯著你。「這行打進去，IOS **不會報錯**，但整條規則完全比對不到你要的網段。為什麼？」Switchy 小聲說：「因為 ACL 講的是**反過來的語言**。」這一關的鑰匙叫 **wildcard mask**，你在 OSPF 的 `network` 指令用過它，現在要把它用熟。

## 比喻

叮！把 wildcard mask 想成**填字遊戲的遮蓋貼紙**：

- 位址是一排 32 格的答案。
- wildcard 的 **`0` = 這格要對上**（不能貼貼紙）。
- wildcard 的 **`1` = 這格不管**（貼上貼紙，填什麼都行）。

子網遮罩的 `1` 代表「網路部分要對」，wildcard 剛好相反，所以兩者**互補**。

> 比喻在此為止：子網遮罩的 1 必須從左到右連續不中斷，但真實的 wildcard mask 其實**不必連續**（例如 `0.0.0.254` 可以只比對最後一個 bit 來挑出所有偶數或奇數主機），這是單純把「反過來」想成子網遮罩容易漏掉的強大特性。

## 正式說明

**Wildcard mask**：與 IP 位址搭配，告訴路由器「哪些 bit 必須相同、哪些 bit 可以忽略」。

**快速換算：`255.255.255.255 − 子網遮罩`**

| 網段 | 子網遮罩 | Wildcard |
|---|---|---|
| 192.168.1.0/24 | 255.255.255.0 | 0.0.0.255 |
| 10.1.0.0/16 | 255.255.0.0 | 0.0.255.255 |
| 172.16.32.0/20 | 255.255.240.0 | 0.0.15.255 |
| 192.168.10.64/26 | 255.255.255.192 | 0.0.0.63 |
| 10.0.0.0/8 | 255.0.0.0 | 0.255.255.255 |

有感覺嗎？有趣的那一格，wildcard = **區塊大小 − 1**。例如 /20 的第三個八位元區塊大小是 16，wildcard 就是 15。

**兩個特殊寫法**（本質都是 wildcard）

| 想表達 | 完整寫法 | 簡寫 |
|---|---|---|
| 單一主機 | `10.1.1.1 0.0.0.0` | `10.1.1.1` 或 `host 10.1.1.1` |
| 全部位址 | `0.0.0.0 255.255.255.255` | `any` |

**跨多個網段**：wildcard 可以一次涵蓋相鄰區塊。`10.10.2.0 0.0.1.255` 涵蓋 `10.10.2.0 – 10.10.3.255`，也就是兩個相鄰的 /24 合成一個 /23。條件是起點要對齊區塊邊界（2 的倍數）。

**進階冷知識**：wildcard 不一定要連續，例如 `192.168.1.0 0.0.0.254` 只匹配**偶數**主機位址（最後一個 bit 必須是 0）。CCNA 重點仍在連續的 wildcard。

## 指令與輸出

IOS 會自動把 /32 與全 0/全 1 的寫法簡化：

```
R1(config)# access-list 5 deny 1.1.1.1 0.0.0.0
R1(config)# access-list 5 permit 0.0.0.0 255.255.255.255
R1(config)# do show access-lists 5
Standard IP access list 5
    10 deny   1.1.1.1
    20 permit any
```

誤用子網遮罩會怎樣？不一定報錯，但意思完全不對：

```
R1(config)# access-list 6 permit 192.168.1.0 255.255.255.0
R1(config)# do show access-lists 6
Standard IP access list 6
    10 permit 192.168.1.0, wildcard bits 255.255.255.0
```
這等於「第 1、2、3 個八位元隨便，只有最後一個八位元必須是 0」，完全不是你要的網段。

## 考試會怎麼考

- **陷阱 1**：題目給 /27，你要選的是 `0.0.0.31`，不是 `0.0.0.27`，也不是 `255.255.255.224`。
- **陷阱 2**：沒對齊的起點：`10.10.1.0 0.0.1.255` 實際匹配的是 `10.10.0.0 – 10.10.1.255`（起點被「歸零」到區塊邊界）。
- **陷阱 3**：`host 1.1.1.1` 只能表示 /32；網段一定要用 `位址 + wildcard`。
- **陷阱 4**：「用最少 ACE 涵蓋 192.168.4.0 – 192.168.7.255」答案是一條：`192.168.4.0 0.0.3.255`。
- 看到 `0.0.0.0 255.255.255.255` 要馬上認出是 `any`。

## Exam Keywords

| English term | 中文 | 一句英文定義（考試措辭） |
|---|---|---|
| wildcard mask | 萬用遮罩 | A 32-bit mask used in ACLs and OSPF where `0` means the bit must match and `1` means ignore the bit. |
| `host` keyword | 單一主機關鍵字 | Shorthand for wildcard mask `0.0.0.0`, matching an exact single IPv4 host address. |
| `any` keyword | 任意位址關鍵字 | Shorthand for `0.0.0.0 255.255.255.255`, matching every IPv4 address. |
| non-contiguous wildcard | 非連續萬用遮罩 | A wildcard mask whose `0` and `1` bits alternate (such as `0.0.0.254` to match only even or odd host addresses). |
| block size | 區塊大小 | The size of a subnet range (`2^(host bits)`); a continuous wildcard equals `block size - 1` in the interesting octet. |

## 記憶口訣

**「0 要對，1 不管；wildcard = 255 減 mask。」**
「網段 wildcard = 區塊大小減一。」

## Check-in

**Q1.** What is the wildcard mask for `172.16.8.0/21`, and what IPv4 address range does it match?
- A. `0.0.3.255`; `172.16.8.0` – `172.16.11.255`
- B. `0.0.7.255`; `172.16.8.0` – `172.16.15.255`
- C. `0.0.8.255`; `172.16.8.0` – `172.16.16.255`
- D. `255.255.248.0`; `172.16.8.0` – `172.16.15.255`

**Q2.** Which range of source IPv4 addresses is matched by `access-list 1 permit 10.10.2.0 0.0.1.255`?
- A. `10.10.2.0` – `10.10.2.255`
- B. `10.10.2.0` – `10.10.3.255`
- C. `10.10.1.0` – `10.10.2.255`
- D. `10.10.0.0` – `10.10.3.255`

**Q3.** Which three ACE syntaxes are equivalent for denying ONLY the single host `203.0.113.5` in a Standard Numbered ACL? (Choose three.)
- A. `access-list 1 deny 203.0.113.5 0.0.0.0`
- B. `access-list 1 deny 203.0.113.5`
- C. `access-list 1 deny host 203.0.113.5`
- D. `access-list 1 deny 203.0.113.5 255.255.255.255`

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：`172.16.8.0/21` 的 wildcard mask 與涵蓋範圍是什麼？
解析：`/21` 的子網路遮罩是 `255.255.248.0`，`255.255.255.255 − 255.255.248.0 = 0.0.7.255`；區塊大小為 8，涵蓋 `172.16.8.0` – `172.16.15.255`。

**Q2 答案：B。**
中文大意：`access-list 1 permit 10.10.2.0 0.0.1.255` 涵蓋哪個來源 IP 範圍？
解析：第三段 wildcard 為 `1`（區塊大小 2，且 `2` 已對齊偶數邊界），第四段為 `255`，因此涵蓋 `10.10.2.0` – `10.10.3.255`（共 512 個位址）。

**Q3 答案：A、B、C。**
中文大意：在 Standard Numbered ACL 中，哪三種寫法等價於只拒絕單一主機 `203.0.113.5`？（複選三項）
解析：Standard ACL 中 `203.0.113.5 0.0.0.0`、`203.0.113.5`（省略 wildcard 預設為 `0.0.0.0`）與 `host 203.0.113.5` 三者完全等價，在 `show access-lists` 皆簡化顯示為 `deny 203.0.113.5`。D 的 `255.255.255.255` 代表忽略全部 32 bit（等同 `any`）。

**答錯引導：** Q1 若選 D，提醒「`255.255.248.0` 是子網路遮罩，ACL 要用的是反過來的 wildcard mask！」
<!-- /AI-ONLY -->

## 來源

- Cisco Support — Configuring IP Access Lists（Wildcard Mask 計算與 `host` / `any` 簡寫）：https://www.cisco.com/c/en/us/support/docs/security/ios-firewall/23602-confaccesslists.html
- Cisco IOS XE Security Configuration Guide — IP Access Lists Overview：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/sec_data_acl/configuration/xe-16/sec-data-acl-xe-16-book/sec-access-list-ov.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 5.6）：https://learningnetwork.cisco.com/s/ccna-exam-topics
