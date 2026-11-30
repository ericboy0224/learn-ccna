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
- 介面一旦啟用 IPv6，會 **自動產生 link-local address**（`FE80::/10`，下一天會細講），所以一個介面常有兩個位址。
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

**Q1.** 哪個指令讓路由器開始轉送 IPv6 封包？在哪個模式輸入？

**Q2.** R1 的 `show ipv6 interface brief` 每個介面都顯示兩個位址，只設了一個，另一個是什麼？

**Q3.** PC1 能 ping 自己的 gateway，但 ping 不到另一個子網的 PC2，其他設定都正確。最可能漏了什麼？

<!-- AI-ONLY -->
**Q1 答案：** `ipv6 unicast-routing`，global configuration mode。
**Q2 答案：** 自動產生的 link-local address（FE80::/10 開頭）。
**Q3 答案：** 路由器上沒有 `ipv6 unicast-routing`。
<!-- /AI-ONLY -->
