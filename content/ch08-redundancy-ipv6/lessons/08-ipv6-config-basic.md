---
id: ch08-l08
title: 第一次設定 IPv6：unicast-routing 不能忘
days: [31]
videos: [ZNuXyOXae5U, BdsIahtrWIA]
exam: [1.8]
xp: 10
---

# 第一次設定 IPv6：unicast-routing 不能忘

## 故事鉤子

叮！Rooty 把現成的 IPv4 辦公室交給你：「別拆舊的。直接把 IPv6 加上去。」這叫 dual-stack（雙協定堆疊）：同一台設備同時跑 IPv4 和 IPv6，慢慢過渡。你興沖沖設好位址，結果 PC1 能 ping 路由器，卻 ping 不到 PC2。為什麼？

## 比喻

路由器的 IPv6 轉送功能像「郵局的分揀機」。IPv4 這台出廠就開著；IPv6 這台預設關機。你把信箱（介面位址）都設好了，但分揀機沒開，信只會在門口收，不會在不同街區之間遞送。

> **比喻在此為止：** 真實路由器關閉 IPv6 routing 時，仍能對自己的介面收發 IPv6（所以 PC 能 ping 到路由器兩個介面），只是不會把封包從一個介面轉送到另一個介面。

## 正式說明

- IPv4 routing 預設啟用；**IPv6 routing 預設關閉**，要用 `ipv6 unicast-routing`（global config 模式）打開。
- 沒開時，路由器仍可收發自己的 IPv6 流量（你 ping 得到路由器介面），但不會「在網路之間轉送」。同時也不會送出 RA（下一課）。
- 大多數指令就是 IPv4 指令把 `ip` 換成 `ipv6`：
  `ip address` → `ipv6 address`，`show ip interface brief` → `show ipv6 interface brief`，`ip route` → `ipv6 route`。
- IPv6 位址設定直接寫 prefix length，縮寫版本也能輸入。
- 介面一旦啟用 IPv6，會 **自動產生 link-local address**（`FE80::/10`，第 10 課會細講），所以一個介面常有兩個位址。
- PC 端要設 IPv6 位址、prefix length、default gateway（這裡的閘道就是路由器介面位址）。

## 指令與輸出

```
R1# configure terminal
R1(config)# ipv6 unicast-routing
R1(config)# interface g0/0
R1(config-if)# ipv6 address 2001:db8:0:1::1/64
R1(config-if)# no shutdown
R1(config-if)# interface g0/1
R1(config-if)# ipv6 address 2001:db8:0:2::1/64
R1(config-if)# no shutdown
R1(config-if)# end
```

```
R1# show ipv6 interface brief
GigabitEthernet0/0     [up/up]
    FE80::2D0:97FF:FE12:3401
    2001:DB8:0:1::1
GigabitEthernet0/1     [up/up]
    FE80::2D0:97FF:FE12:3402
    2001:DB8:0:2::1
GigabitEthernet0/2     [administratively down/down]
    unassigned
```

注意：IOS 以大寫顯示 hex；輸入大小寫都可以。位址已被自動縮寫。

沒有 `ipv6 unicast-routing` 時：PC1（`2001:db8:0:1::2`）可 ping `2001:db8:0:1::1`，也可 ping 路由器另一個介面 `2001:db8:0:2::1`，但 ping `PC2 2001:db8:0:2::2` 會失敗。加上 `ipv6 unicast-routing` 後立刻成功。

## 考試會怎麼考

- **開啟 IPv6 routing 的指令**：`ipv6 unicast-routing`，在 **global config** 輸入，不是 interface，也不是 `ipv6 routing`。
- **一切設定都對卻不通？** 先懷疑漏了 `ipv6 unicast-routing`。
- **看 `show ipv6 interface brief`**：每個有 IPv6 的介面都有 FE80 開頭的 link-local。
- **陷阱**：IPv4 與 IPv6 路由表是分開的。IPv4 通不代表 IPv6 通。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| ipv6 unicast-routing | 啟用 IPv6 路由 | Global config command that enables a router to forward IPv6 packets. |
| ipv6 address | 設定 IPv6 位址 | Interface command that configures an IPv6 address with prefix length. |
| show ipv6 interface brief | 簡要顯示 IPv6 介面 | Verifies IPv6 addresses and link-local addresses on interfaces. |
| Link-local address | 鏈路本地位址 | An address automatically created on an IPv6-enabled interface; valid only on the local link. |
| Dual-stack | 雙協定堆疊 | Keeping IPv4 configured and adding IPv6 on top. |

## 記憶口訣

**「IPv6 六件事：unicast-routing、address、no shut、link-local 自動長、PC 設 gateway、show ipv6 interface brief。」**

## Check-in

**Q1.** Which command enables a Cisco router to forward IPv6 packets between interfaces, and in which configuration mode is it entered?
- A. `ipv6 routing` in interface configuration mode
- B. `ipv6 unicast-routing` in global configuration mode
- C. `ipv6 enable` in global configuration mode
- D. `ip routing ipv6` in privileged EXEC mode

**Q2.** After configuring a single global unicast IPv6 address on `G0/0`, `show ipv6 interface brief` displays two IPv6 addresses on `G0/0`. What is the second address beginning with `FE80::`?
- A. A multicast address for all routers
- B. An automatically generated link-local address
- C. A unique local address (ULA)
- D. A loopback address

**Q3.** PC1 can ping its router's IPv6 gateway address (`2001:db8:0:1::1`) and even the router's other interface (`2001:db8:0:2::1`), but pings to PC2 (`2001:db8:0:2::2`) fail even though all host settings are correct. What is the most likely missing command on the router?
- A. `ipv6 enable` on `G0/0`
- B. `ipv6 unicast-routing` in global configuration mode
- C. `no shutdown` on `G0/0`
- D. `ip default-gateway`

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：哪個指令讓 Cisco 路由器啟用 IPv6 封包轉送？在哪個設定模式輸入？
解析：全域設定模式（global config）下 **`ipv6 unicast-routing`**（預設關閉）。

**Q2 答案：B。**
中文大意：介面只設了一個 global unicast IPv6 位址，為何 `show ipv6 interface brief` 多出一個 `FE80::` 開頭的位址？
解析：只要介面啟用 IPv6，IOS 就會自動產生一個 **link-local address**（`FE80::/10`）。

**Q3 答案：B。**
中文大意：PC1 能 ping 到路由器的兩個介面位址卻 ping 不到另一網段的 PC2，最可能漏了哪個指令？
解析：路由器漏了 **`ipv6 unicast-routing`**，因此雖能處理送給自己介面的 IPv6 封包，但不會跨介面轉送。

**答錯引導：** Q1 若選 C（`ipv6 enable`），提醒 `ipv6 enable` 是在介面下啟用 link-local，不是全域開啟轉送。
<!-- /AI-ONLY -->

## 來源

- Cisco IOS IPv6 Configuration Guide — Implementing Addressing and Basic Connectivity for IPv6（`ipv6 unicast-routing`、`show ipv6 interface brief`）：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/ipv6_basic/configuration/15-mt/ip6b-15-mt-book/ip6-add-basic-conn.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 1.8）：https://learningnetwork.cisco.com/s/ccna-exam-topics
