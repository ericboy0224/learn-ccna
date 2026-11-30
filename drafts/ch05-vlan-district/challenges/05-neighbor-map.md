---
id: ch05-c05
type: scenario
xp: 30
topics: [cdp, lldp, show-cdp-neighbors, show-cdp-neighbors-detail, lldp-transmit-receive]
---

# 挑戰 5：沒有網路圖？用鄰居表重畫封包城地圖

## 任務

機房搬家，網路圖遺失了。Rooty 丟給你三份 CDP 輸出：「圖要畫出來，PC 埠不准再對外說話，最後整座城換成 LLDP，因為下個月有非 Cisco 的設備進場。」

**R1**
```
R1# show cdp neighbors
Capability Codes: R - Router, T - Trans Bridge, B - Source Route Bridge
                  S - Switch, H - Host, I - IGMP, r - Repeater, P - Phone,
                  D - Remote, C - CVTA, M - Two-port Mac Relay

Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
SW1              Gig 0/0           154              S I   WS-C2960  Gig 0/1
R2               Gig 0/1           163              R B   CISCO2911 Gig 0/2
```

**R2**
```
R2# show cdp neighbors
Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
R1               Gig 0/2           141              R B   CISCO2911 Gig 0/1
SW2              Gig 0/0           149              S I   WS-C2960  Gig 0/1
```

**SW1**
```
SW1# show cdp neighbors
Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
R1               Gig 0/1           160              R B   CISCO2911 Gig 0/0

SW1# show interfaces status
Port      Name               Status       Vlan       Duplex  Speed Type
Fa0/10                       connected    1          a-full  a-100 10/100BaseTX
Gi0/1                        connected    trunk      a-full  a-1000 10/100/1000BaseTX
```

另外，R1 的 `show cdp entry R2` 節錄：
```
Device ID: R2
Entry address(es):
  IP address: 10.0.1.2
Platform: Cisco CISCO2911/K9,  Capabilities: Router Source-Route-Bridge Switch IGMP
Interface: GigabitEthernet0/1,  Port ID (outgoing port): GigabitEthernet0/2
```

## 拓樸

玩家要自己畫出來：以 R1 為中心，列出 SW1、R2、SW2 與 SW1 Fa0/10 後面的 PC。

## 驗收條件

1. 畫出（或以文字列出）每一條連線，格式：`裝置:介面 ↔ 裝置:介面`。
2. 指出 R1 與 R2 之間連線的對端 IP 位址，並說明你用哪個指令取得（R1 的 `show cdp neighbors` 看得到嗎？）。
3. SW1 Fa0/10 接的是 PC，PC 不會講 CDP；說明你如何知道它存在，並寫出只在該埠停止 CDP 的指令。
4. 把 R1 從 CDP 改成 LLDP：寫出全域與介面層級的標準指令（只在連到其他網路設備的 Gi0/0 與 Gi0/1 啟用）。
5. 選擇題：下列何者**不是**能從 `show cdp neighbors` 直接看到的資訊？（IP 位址／鄰居的 Port ID／Device ID／Platform）
6. 加分：LLDP 預設的訊息間隔與 hold time 各是幾秒？CDP 呢？

## 提示

**L1（方向）**：Local Intrfce 是「我這邊」，Port ID 是「對方那邊」。

**L2（具體）**：IP 與軟體版本要用 `detail` 或 `show cdp entry`；PC 要用 `show interfaces status` 或 MAC address table 發現。

**L3（近乎答案）**：LLDP 的介面層級要分別設 `lldp transmit` 與 `lldp receive`；CDP 在介面只要 `no cdp enable`。

## AI-ONLY

<!-- AI-ONLY -->
**1. 連線**

- R1:Gi0/0 ↔ SW1:Gi0/1
- R1:Gi0/1 ↔ R2:Gi0/2
- R2:Gi0/0 ↔ SW2:Gi0/1
- SW1:Fa0/10 ↔ PC（CDP 看不到，用 `show interfaces status` 發現）

交叉檢查：SW1 的表（Local Gig 0/1 / Port ID Gig 0/0）與 R1 的表（Local Gig 0/0 / Port ID Gig 0/1）互相吻合，可用來確認自己沒把 Local 與 Port ID 看反。

**2.** R1–R2 連線上 R2 的位址是 `10.0.1.2`，用 `show cdp entry R2`（或 `show cdp neighbors detail`）取得；`show cdp neighbors` 不顯示 IP。

**3.** 在 SW1 看 `show interfaces status`：Fa0/10 是 connected 且不是 trunk，而 CDP 鄰居表中沒有對應設備，推論它接的是終端（也可看 `show mac address-table`）。停止該埠的 CDP：
```
SW1(config)# interface fastEthernet 0/10
SW1(config-if)# no cdp enable
```
（不是 `no cdp run`，那會全域關閉。）

**4.**
```
R1(config)# no cdp run
R1(config)# lldp run
R1(config)# interface range gigabitEthernet 0/0 - 1
R1(config-if-range)# lldp transmit
R1(config-if-range)# lldp receive
```
備註：影片提到在某些設備上 `lldp run` 會連帶開啟各介面，但考試標準答案是全域 + 介面兩個方向都要設；以 `show lldp interface` 確認 Tx/Rx 皆為 enabled。

**5.** IP 位址（以及軟體版本）。`show cdp neighbors` 可看到 Device ID、Local Intrfce、Holdtme、Capability、Platform、Port ID。

**6.** LLDP：30 秒送一次、hold time 120 秒（reinit 2 秒）。CDP：60 秒、hold time 180 秒。

**常見錯誤**：把 Local Intrfce 當成對方的埠、用 `no cdp run` 想關單一介面、LLDP 只下 `lldp transmit` 而忘了 `lldp receive`（結果只送不收，鄰居表會是空的）。

**驗證輸出（改成 LLDP 後）**
```
R1# show lldp neighbors
Capability codes:
    (R) Router, (B) Bridge, (T) Telephone, (C) DOCSIS Cable Device
    (W) WLAN Access Point, (P) Repeater, (S) Station, (O) Other

Device ID           Local Intf     Hold-time  Capability      Port ID
SW1                 Gi0/0          120        B               Gi0/1
R2                  Gi0/1          120        R               Gi0/2

Total entries displayed: 2
```
<!-- /AI-ONLY -->
