---
id: ch05-c05
type: scenario
xp: 30
topics: [cdp, lldp, show-cdp-neighbors, show-cdp-neighbors-detail, lldp-transmit-receive]
---

# 挑戰 5：沒有網路圖？用鄰居表重畫封包城地圖

## 任務

機房搬家，網路圖遺失了。Rooty 丟給你三份 CDP 輸出：「圖要畫出來，PC 埠不准再對外說話，最後整座城換成 LLDP，因為下個月有非 Cisco 的設備進場。」

*Task: Draw the topology from the CDP output, stop CDP on the PC-facing port, find the neighbor's IP address, and replace CDP with LLDP on R1.*

**R1**
```
R1# show cdp neighbors
Capability Codes: R - Router, T - Trans Bridge, B - Source Route Bridge
                  S - Switch, H - Host, I - IGMP, r - Repeater, P - Phone,
                  D - Remote, C - CVTA, M - Two-port Mac Relay

Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
SW1              Gig 0/0           154              S I   WS-C2960- Gig 0/1
R2               Gig 0/1           163            R B S I CISCO2911/K Gig 0/2
```

**R2**
```
R2# show cdp neighbors
Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
R1               Gig 0/2           141            R B S I CISCO2911/K Gig 0/1
SW2              Gig 0/0           149              S I   WS-C2960- Gig 0/1
```

**SW1**
```
SW1# show cdp neighbors
Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
R1               Gig 0/1           160            R B S I CISCO2911/K Gig 0/0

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

1. Draw (or list) every link in the format `device:interface <-> device:interface`.
2. Identify the IP address of R2 on the R1–R2 link and state which command revealed it. Does R1's `show cdp neighbors` show it?
3. SW1 Fa0/10 connects to a PC, which does not speak CDP. Explain how you know it exists, and write the command that stops CDP on that interface only.
4. Replace CDP with LLDP on R1: write the global command(s) and verify Tx/Rx on Gi0/0 and Gi0/1 with `show lldp interface`. Which interface-level commands control the sending and receiving of LLDP separately?
5. Which item is NOT displayed by `show cdp neighbors`? (A. IP address　B. Neighbor Port ID　C. Device ID　D. Platform)
6. Bonus: What are the default advertisement interval and hold time for LLDP? For CDP?

**Packet Tracer 備註：** PT 的路由器與交換器支援 `show cdp neighbors`、`show cdp neighbors detail`、`no cdp enable`；LLDP 在 Cisco Networking Academy 的 PT 教材中有使用（`lldp run`、`lldp transmit`、`lldp receive`）。PT 的 Platform 與 Capability 欄顯示可能與真機不同，`cdp timer`／`lldp timer` 等計時器指令是否可用請自行確認版本。

## 提示

**L1（方向）**：Local Intrfce 是「我這邊」，Port ID 是「對方那邊」。

**L2（具體）**：IP 與軟體版本要用 `detail` 或 `show cdp entry`；PC 要用 `show interfaces status` 或 MAC address table 發現。

**L3（近乎答案）**：LLDP 全域用 `lldp run`；介面層級的方向用 `lldp transmit`／`lldp receive`（用 `no` 關閉）；CDP 在介面只要 `no cdp enable`。

## AI-ONLY

<!-- AI-ONLY -->
**1. 連線**

- R1:Gi0/0 <-> SW1:Gi0/1
- R1:Gi0/1 <-> R2:Gi0/2
- R2:Gi0/0 <-> SW2:Gi0/1
- SW1:Fa0/10 <-> PC（CDP 看不到，用 `show interfaces status` 發現）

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
R1# show lldp interface gigabitEthernet 0/0
```
依 Cisco 文件，`lldp run` 後支援的介面預設同時收與送；以 `show lldp interface` 確認 `Tx: enabled`、`Rx: enabled`。若顯示 disabled（影片 Lab 的版本／設備即如此示範），再在介面補：
```
R1(config)# interface range gigabitEthernet 0/0 - 1
R1(config-if-range)# lldp transmit
R1(config-if-range)# lldp receive
```
LLDP 的送與收是**兩條分開的介面指令**；CDP 則一個 `cdp enable` 收送一起。注意：如果 R1 還有不該對外說話的介面，要在該介面下 `no lldp transmit` 與 `no lldp receive`。這與影片說法的差異已記錄在 lesson 10，以官方文件與實機輸出為準。

**5.** A（IP 位址；軟體版本也不在其中）。`show cdp neighbors` 顯示 Device ID、Local Intrfce、Holdtme、Capability、Platform、Port ID。

**6.** LLDP：30 秒送一次、hold time 120 秒（reinit 2 秒）；CDP：60 秒、hold time 180 秒。（LLDP 的 30／120 未能在官方頁面逐字驗證，見 lesson 10 來源。）

**常見錯誤**：把 Local Intrfce 當成對方的埠；用 `no cdp run` 想關單一介面；只下 `no lldp receive` 或忘了某個方向，結果只送不收、鄰居表為空；把 LLDP 的交換器代碼 B 誤認為 Router。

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
（欄位排版依 IOS 版本略有不同。）
<!-- /AI-ONLY -->

## 來源

- CDP 輸出格式與 `show cdp neighbors` 欄位：見 lesson 09 的來源（Cisco IOS Configuration Fundamentals、CDP 說明文件）。
- LLDP 指令與預設行為：見 lesson 10 的來源（Cisco IOS Multivendor Network Configuration）。
- Packet Tracer LLDP 使用：https://itexamanswers.net/10-8-1-packet-tracer-configure-cdp-lldp-and-ntp-answers.html （Cisco Networking Academy 教材轉載）
- Platform／Capability 欄位的截斷與 `R B S I` 組合為依經驗還原，以真機輸出為準。
