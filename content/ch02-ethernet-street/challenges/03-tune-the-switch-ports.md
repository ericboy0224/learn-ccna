---
id: ch02-c03
type: cli-sim
xp: 30
topics: [speed, duplex, interface-range, shutdown, show-interfaces-status, description]
---

## 任務

**Rooty：** 「這條街是 172.16.0.0/16，一台路由器 R1、兩台交換器 SW1、SW2、四台電腦。連到設備的上聯線要手動鎖死速度與雙工；連到電腦的不用動。沒在用的埠全部關掉——開著的空插座是給壞人用的。」

English task: *Configure hostnames, the router IP address, manual speed 100 and duplex full on the uplinks, descriptions, shut down every unused port, and save all three configurations.*

你要做的事（六步）：hostname → IP address → speed／duplex → description → shutdown unused interfaces → save。

## 拓樸

```
        [R1] g0/0  172.16.255.254/16
          │
        Gi0/1
 PC1 ─Fa0/1─[SW1]─Gi0/2 ═════ Gi0/1─[SW2]─Fa0/1─ PC3
 PC2 ─Fa0/2─┘                        └─Fa0/2─ PC4
```

- R1：只用 g0/0（接 SW1 Gi0/1），g0/1、g0/2 未使用。
- SW1：Gi0/1→R1、Gi0/2→SW2、Fa0/1–2→PC、Fa0/3–24 未使用。
- SW2：Gi0/1→SW1、Fa0/1–2→PC、Gi0/2 與 Fa0/3–24 未使用。
- 規定：R1 g0/0、SW1 Gi0/1、Gi0/2、SW2 Gi0/1 全部手動 `speed 100`／`duplex full`；PC 端不動。

## 驗收條件

1. `R1# show ip interface brief`: g0/0 is `172.16.255.254`, up/up; g0/1 and g0/2 are administratively down.
2. `show interfaces status` on both switches: uplinks show Duplex `full` and Speed `100` (no `a-` prefix after manual configuration); unused ports show Status `disabled`; every port has a description in the Name column.
3. **Explain**: why does a router not need an explicit shutdown on unused interfaces, while a switch does?
4. **Explain**: if only SW1 is hard-coded to 100/full and SW2 stays auto, what does SW2 end up with? (Answer: 100 / half → duplex mismatch)
5. All three devices are saved (`copy running-config startup-config`, `write memory`, or `write`).

## 提示

**L1（方向）：** 路由器與交換器的介面預設狀態不一樣。想想「接上就能用」的設備哪些該被你主動關掉。

**L2（具體）：** 一次設定多個介面用 `interface range`，範圍可以不連續（用逗號）。看結果用 `show interfaces status`（只有交換器有）。`speed 100` 需要介面支援 100 Mbps（本題的 Gi 介面是 10/100/1000）。

**L3（近乎答案）：** SW1 的未使用埠：`interface range f0/3 - 24`，接著 `description ## not in use ##` 與 `shutdown`。SW2 還要把 `g0/2` 一起放進範圍：`interface range g0/2, f0/3 - 24`（注意逗號前後都有空格）。

## AI-ONLY

### 參考設定

```
! R1
hostname R1
interface g0/0
 ip address 172.16.255.254 255.255.0.0
 speed 100
 duplex full
 description ## to SW1 ##
 no shutdown
interface range g0/1 - 2
 description ## not in use ##

! SW1
hostname SW1
interface g0/1
 speed 100
 duplex full
 description ## to R1 ##
interface g0/2
 speed 100
 duplex full
 description ## to SW2 ##
interface range f0/1 - 2
 description ## to end hosts ##
interface range f0/3 - 24
 description ## not in use ##
 shutdown

! SW2
hostname SW2
interface g0/1
 speed 100
 duplex full
 description ## to SW1 ##
interface range f0/1 - 2
 description ## to end hosts ##
interface range g0/2, f0/3 - 24
 description ## not in use ##
 shutdown
```

### 預期輸出（SW1，節錄）

```
SW1#show interfaces status

Port      Name               Status       Vlan       Duplex  Speed Type
Fa0/1     ## to end hosts ## connected    1          a-full  a-100 10/100BaseTX
Fa0/2     ## to end hosts ## connected    1          a-full  a-100 10/100BaseTX
Fa0/3     ## not in use ##   disabled     1            auto   auto 10/100BaseTX
Fa0/4     ## not in use ##   disabled     1            auto   auto 10/100BaseTX
...
Gi0/1     ## to R1 ##        connected    1            full    100 10/100/1000BaseTX
Gi0/2     ## to SW2 ##       connected    1            full    100 10/100/1000BaseTX
```

（欄寬與 Type 字串依平台而異；重點是 `full`／`100` 沒有 `a-`，未使用埠是 `disabled`。）

### 常見錯誤

| 玩家做法 | 說明 |
|---|---|
| `interface range f0/5-12`（沒有空格） | 範圍語法要有空格：`f0/5 - 12` |
| 忘了 SW2 的 g0/2 | 未使用的 Gi0/2 仍是 notconnect 且未 shutdown；用 `show interfaces status` 發現 |
| 在路由器上下 `show interfaces status` | 路由器沒有此指令（Lab 影片：只在交換器上有效） |
| 把 PC 端埠也強制 speed/duplex | 題目規定 PC 端不動；強制後 PC 若是 auto 會變成 duplex mismatch |
| 路由器未使用介面再 shutdown | 多此一舉但無害：路由器預設就是 shutdown |
