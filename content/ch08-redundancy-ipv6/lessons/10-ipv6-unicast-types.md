---
id: ch08-l10
title: Unicast 三兄弟：Global、Unique Local、Link-Local
days: [32]
videos: [BrTMMOXFhDU, Zfhpd7dl6QI]
exam: [1.9]
xp: 10
---

# Unicast 三兄弟：Global、Unique Local、Link-Local

## 故事鉤子

叮！新城居民有三種地址：可以出城的「公共門牌」、只在公司內部使用的「廠區編號」、還有只在同一條街上喊得到的「巷口綽號」。Rooty：「考試會給你一個位址，問你它是哪一種。看開頭就能判斷。」

## 比喻

- **Global unicast** = 完整的郵寄地址（國家、城市、街道），全世界找得到。
- **Unique local** = 公司內部分機號碼，外面打不進來，但公司內部可以跨樓層使用。
- **Link-local** = 同一條走廊裡互相喊名字，出了走廊就沒人認識。

> **比喻在此為止：** 「廠區分機」不會有「必須隨機產生 global ID 避免合併時撞號」這類規則；unique local 的內部位址在公司內 **可以跨子網路由**，不像走廊式的 link-local 完全不被轉送。

## 正式說明

| 類型 | 前綴 | 可路由 | 說明 |
|---|---|---|---|
| Global unicast | 原定 `2000::/3`（2 或 3 開頭），現在泛指未保留給其他用途者 | 是（公開，Internet） | 需要註冊，要全球唯一 |
| Unique local | `fc00::/7`，實務上都是 `fd` 開頭 | 內部可路由、**不能上 Internet**（ISP 會丟棄） | 像私有 IPv4，不用註冊 |
| Link-local | `fe80::/10`，實際只會看到 `fe80` | **不會被路由器轉送** | 每個啟用 IPv6 的介面都必須有 |

**Global unicast 結構：**

```
|<-- 48 bit -->|<- 16 bit ->|<----- 64 bit ----->|
 global routing   subnet ID     interface ID
 prefix (ISP給)  (公司自己切)  (EUI-64 或手動)
|<---- network prefix (/64) ---->|
```

**Unique local 結構：** `fd` + 40 bit global ID（**隨機產生**）+ 16 bit subnet ID + 64 bit interface ID。

```
fd12:3456:789a:1::/64
  fd | 12:3456:789a (global ID) | 0001 (subnet ID)
```

為什麼 global ID 要隨機？兩家公司合併時，如果都用全 0 的 global ID，內部子網容易重疊，會打架。

**Link-local 重點：**

- 介面設好任何 IPv6 位址，或下 `ipv6 enable`，就會自動產生。`ipv6 enable` **只產生** link-local，不會有其他位址。
- interface ID 通常用 EUI-64 產生。
- 前綴是 `fe80::/10`，但標準規定 `fe80` 後面的 54 bit 全為 0，所以實務上只看得到 `fe80::`，不會是 `fe9x`、`fea x`、`feb x`。
- 路由器 **不會轉送** 目的地是 link-local 的封包，所以 R1 無法 ping 兩跳外的 R3 的 link-local。
- 但它很有用：routing protocol 鄰居（OSPFv3）、static route 的 next hop、NDP 都靠它。

## 指令與輸出

```
R1(config)# interface g0/0
R1(config-if)# ipv6 enable
R1(config-if)# end
R1# show ipv6 interface brief g0/0
GigabitEthernet0/0     [up/up]
    FE80::212:7FFF:FE00:A1C1
```

手動指定 link-local（常用於讓 next hop 好記）：

```
R1(config-if)# ipv6 address fe80::1 link-local
```

## 考試會怎麼考

- 看開頭判斷類型：`2001:` / `2xxx` → global；`fd..` → unique local；`fe80` → link-local；`ff..` → multicast。
- **不能被路由器轉送的**：link-local（以及 link-local scope 的 multicast）。
- **不能上 Internet**：unique local。
- `ipv6 enable` 後會得到什麼？Link-local，不是 EUI-64 類型（EUI-64 是產生方法）。
- **陷阱**：`fc00::/7` 規格上包含 `fc` 與 `fd`，但實務只用 `fd`（第 8 bit 要設 1）。
- **陷阱**：Unique local 在內部 **可以** 被路由（跨子網），只是不能上公網。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| Global unicast address | 全球單點傳送位址 | A public, globally unique IPv6 address that is routable on the Internet (originally 2000::/3). |
| Unique local address (ULA) | 唯一本地位址 | A private IPv6 address (FC00::/7, in practice FD00::/8) not routable on the Internet. |
| Link-local address | 鏈路本地位址 | An FE80::/10 address valid only on the local link; routers do not forward it. |
| Global ID | 全域 ID | The 40-bit randomly generated portion of a unique local address. |
| Global routing prefix | 全球路由前綴 | The /48 block assigned to an organization by its ISP. |
| ipv6 enable | 啟用 IPv6 | Enables IPv6 on an interface and auto-generates only a link-local address. |

## 記憶口訣

**「2 是全球、fd 是內部、fe80 是同街。」**

## Check-in

**Q1.** Which IPv6 address type is `fd12:3456:789a:1::1/64`, and which portion is its 40-bit Global ID?
- A. Global unicast; `fd12:3456:789a`
- B. Unique local (ULA); `12:3456:789a`
- C. Link-local; `3456:789a:1`
- D. Multicast; `fd12:3456`

**Q2.** A host sends a packet destined for link-local address `fe80::1` located on another subnet across a router. What does the router do with this packet?
- A. Forwards it using the default route `::/0`
- B. Translates it using NAT66
- C. Drops it / refuses to forward it because link-local addresses are valid only on the local link
- D. Encapsulates it in an IPv4 header

**Q3.** When an engineer enters ONLY `ipv6 enable` on a router interface (with no `ipv6 address` command), what type of IPv6 address is assigned to that interface?
- A. A global unicast address
- B. A unique local address
- C. An automatically generated link-local address only
- D. No IPv6 address is generated

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：`fd12:3456:789a:1::1/64` 屬於哪種 IPv6 位址？它的 40-bit Global ID 是哪一段？
解析：`fd` 開頭屬於 **Unique Local Address（ULA，`FC00::/7`，L bit=1 實務為 `FD00::/8`）**，緊接在 `fd` 之後的 40 bit（10 個 hex 字元）`12:3456:789a` 是偽隨機 Global ID。

**Q2 答案：C。**
中文大意：目的地為 `fe80::1` 的封包想跨過路由器到另一個子網，路由器會如何處理？
解析：**不會轉送**。Link-local 位址（`FE80::/10`）僅在單一本地鏈路有效，路由器絕不轉送目的地為 link-local 的封包。

**Q3 答案：C。**
中文大意：在介面只輸入 `ipv6 enable` 時，會產生哪種 IPv6 位址？
解析：`ipv6 enable` 只會自動產生 **link-local address**，不會產生 global unicast 或 ULA。

**答錯引導：** Q1 若誤以為 ULA 不能跨子網路由，提醒「ULA 在企業**內部**可跨子網路由，只是不能上公網 Internet；不能跨路由器的才是 link-local！」
<!-- /AI-ONLY -->

## 來源

- RFC 4193 — Unique Local IPv6 Unicast Addresses（`FC00::/7`、L bit=1 實務 `FD00::/8`、40-bit 偽隨機 Global ID）：https://datatracker.ietf.org/doc/html/rfc4193
- RFC 4291 — IP Version 6 Addressing Architecture（Link-local `FE80::/10` 與 Global Unicast，考試以 `2000::/3` 為代表範圍）：https://datatracker.ietf.org/doc/html/rfc4291
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 1.9）：https://learningnetwork.cisco.com/s/ccna-exam-topics
