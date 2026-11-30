---
id: ch02-c03
type: cli-sim
xp: 30
topics: [speed, duplex, interface-range, shutdown, show-interfaces-status, description]
---

## 任務

**Rooty：** 「這條街是 172.16.0.0/16，一台路由器 R1、兩台交換器 SW1、SW2、四台電腦。連到設備的上聯線要手動鎖死速度與雙工；連到電腦的不用動。沒在用的埠全部關掉——開著的空插座是給壞人用的。」

你要做的事（六步）：hostname → IP → speed／duplex → description → 關閉未使用介面 → 存檔。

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
- 規定：R1 g0/0、SW1 Gi0/1、Gi0/2、SW2 Gi0/1 全部手動 `speed 1000`／`duplex full`；PC 端不動。

## 驗收條件

1. `R1# show ip interface brief`：g0/0 為 `172.16.255.254`、up/up；g0/1、g0/2 為 administratively down。
2. 兩台交換器 `show interfaces status`：上聯線 Duplex `full`、Speed `1000`（真機沒有 `a-` 前綴）；未使用埠 Status `disabled`；每個埠的 Name 欄有 description。
3. 玩家能說出：為什麼路由器未使用介面不用另外 shutdown，而交換器要？
4. 玩家能說出：如果只在 SW1 手動鎖 100/full、SW2 保持 auto，SW2 會變成什麼？（答：100／half → duplex mismatch）
5. 三台設備都已存檔（可用不同方法：`copy running-config startup-config`、`write memory`、`write`）。

## 提示

**L1（方向）：** 路由器與交換器的介面預設狀態不一樣。想想「接上就能用」的設備哪些該被你主動關掉。

**L2（具體）：** 一次設定多個介面用 `interface range`，範圍可以不連續（用逗號）。看結果用 `show interfaces status`（只有交換器有）。`speed 1000` 需要介面真的支援 1000。

**L3（近乎答案）：** SW1 的未使用埠：`interface range f0/3 - 24`，接著 `description ## not in use ##` 與 `shutdown`。SW2 還要把 `g0/2` 一起放進範圍：`interface range g0/2, f0/3 - 24`（注意逗號前後都有空格）。

## AI-ONLY

### 參考設定

```
! R1
hostname R1
interface g0/0
 ip address 172.16.255.254 255.255.0.0
 speed 1000
 duplex full
 description ## to SW1 ##
 no shutdown
interface range g0/1 - 2
 description ## not in use ##

! SW1
hostname SW1
interface g0/1
 speed 1000
 duplex full
 description ## to R1 ##
interface g0/2
 speed 1000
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
 speed 1000
 duplex full
 description ## to SW1 ##
interface range f0/1 - 2
 description ## to end hosts ##
interface range g0/2, f0/3 - 24
 description ## not in use ##
 shutdown
```

### 預期輸出（SW1，節錄；真機）

```
SW1#show interfaces status

Port      Name               Status       Vlan       Duplex  Speed Type
Fa0/1     ## to end hosts ## connected    1          a-full  a-100 10/100BaseTX
Fa0/2     ## to end hosts ## connected    1          a-full  a-100 10/100BaseTX
Fa0/3     ## not in use ##   disabled     1            auto   auto 10/100BaseTX
Fa0/4     ## not in use ##   disabled     1            auto   auto 10/100BaseTX
...
Gi0/1     ## to R1 ##        connected    1            full   1000 10/100/1000BaseTX
Gi0/2     ## to SW2 ##       connected    1            full   1000 10/100/1000BaseTX
```

（欄寬與 Type 字串依平台而異；重點是 `full`／`1000` 沒有 `a-`，未使用埠是 `disabled`。）

### 注意事項（Packet Tracer 行為，Lab 影片明講）

- 只配置完一端、另一端還沒設時，PT 的路由器介面可能顯示 `up / down`：這是 PT 的限制，兩端都設好就 up/up。
- PT 手動設定後 `show interfaces status` 仍可能顯示 `a-1000`／`a-full`；真機不會。

### 常見錯誤

| 玩家做法 | 說明 |
|---|---|
| `interface range f0/5-12`（沒有空格） | 範圍語法要有空格：`f0/5 - 12` |
| 忘了 SW2 的 g0/2 | 未使用的 Gi0/2 仍是 notconnect 且未 shutdown；用 `show interfaces status` 發現 |
| 在路由器上下 `show interfaces status` | 路由器沒有此指令（Lab 影片：只在交換器上有效） |
| 把 PC 端埠也強制 speed/duplex | 題目規定 PC 端不動；強制後 PC 若是 auto 會變成 duplex mismatch |
| 路由器未使用介面再 shutdown | 多此一舉但無害：路由器預設就是 shutdown |
