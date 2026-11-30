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

**Q1.** `fd12:3456:789a:1::1/64` 屬於哪一類？它的 global ID 是哪一段？

**Q2.** `fe80::1` 的封包要經過路由器去另一個子網，路由器會轉送嗎？

**Q3.** 介面只下 `ipv6 enable`，會有哪種 IPv6 位址？

<!-- AI-ONLY -->
**Q1 答案：** unique local。Global ID 是 `12:3456:789a`（fd 之後的 40 bit）。
**Q2 答案：** 不會，link-local 目的位址不會被路由器轉送。
**Q3 答案：** 只會有自動產生的 link-local address。
<!-- /AI-ONLY -->

## 來源

- 逐字稿：BrTMMOXFhDU（global unicast 結構、ULA 的 FC00::/7 與第 8 bit、link-local fe80::/10 與 54 個 0、`ipv6 enable`、Boson 題：link-local 不可路由）。
- 外部補充（逐字稿口語化、以官方為準）：
  - RFC 4193（ULA：FC00::/7，L bit 設 1 → 實務為 FD00::/8，40-bit Global ID 偽隨機）https://datatracker.ietf.org/doc/html/rfc4193
  - RFC 4291（link-local FE80::/10；global unicast 為「其餘所有未保留前綴」）https://datatracker.ietf.org/doc/html/rfc4291
- 差異註記：逐字稿說 global unicast「原定 2000::/3，後來擴大為所有未保留位址」，與 RFC 4291 的 "everything else" 一致；考試仍以 2000::/3 為代表範圍。
