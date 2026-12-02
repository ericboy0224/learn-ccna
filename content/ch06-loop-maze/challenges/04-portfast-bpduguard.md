---
id: ch06-c04
type: troubleshoot
xp: 30
topics: [portfast, bpdu-guard, err-disabled, errdisable-recovery, portfast-default, portfast-trunk, access-layer]
---

# 挑戰 4：Bob 的小交換器（PortFast and BPDU Guard Troubleshooting）

## 任務

會計部的 Bob 又帶了一台家用小交換器，插在牆上的網路孔。五分鐘後，Rooty 收到三張工單：

1. 「Bob 那一排的網路孔全死了。」
2. 「新來的實習生一插上線，要等很久才拿得到 IP，大家都以為網路壞了。」
3. 「機房那台虛擬化伺服器重開機後，網路要等半分鐘才通，但其他 PC 都很快。」

Rooty：「三張工單、一台接入層交換器 SW-ACC。你只能看證據，說出原因與修法。修之前，先把根本原因處理掉。」

*Task: Read the evidence from SW-ACC, identify the cause of each ticket, and give the commands that fix it without disabling the protection that you want to keep.*

## 拓樸

```
 [Bob 的小交換器] ─── Fa0/5 ┐
 [新 PC]          ─── Fa0/6 ┤
 [Hypervisor]     ─── Fa0/20┤ SW-ACC ─── Gi0/1 ─── [SW-DIST]（root bridge）
 [一般 PC]        ─── Fa0/7–19, 21–24 ┘
```

SW-ACC 目前的設定摘錄（證據 0）：

```
SW-ACC# show running-config
...
spanning-tree mode pvst
!
interface FastEthernet0/5
 description Bob
 switchport access vlan 10
 switchport mode access
 spanning-tree portfast
 spanning-tree bpduguard enable
!
interface FastEthernet0/6
 description new-pc
 switchport access vlan 10
 switchport mode access
!
interface FastEthernet0/20
 description Hypervisor
 switchport mode trunk
```

（沒有全域的 `spanning-tree portfast default`。）

## 驗收條件

玩家要交出：

1. **每張工單的原因**（用 `show`／log 證據說明，關鍵術語用英文）。
2. **每張工單的修正指令**（global 與 interface 層級分清楚）。
3. 說明 **BPDU Guard 為什麼不能只靠「重開埠」解決**，以及 ErrDisable Recovery 的預設行為。
4. 修好之後要用哪些指令驗證（`show interfaces status`、`show spanning-tree interface ... detail` 等）。

### 證據

**工單 1（Bob 那一排）**

```
%SPANTREE-2-BLOCK_BPDUGUARD: Received BPDU on port Fa0/5 with BPDU Guard enabled. Disabling port.
%PM-4-ERR_DISABLE: bpduguard error detected on Fa0/5, putting Fa0/5 in err-disable state
%LINK-3-UPDOWN: Interface FastEthernet0/5, changed state to down
%LINEPROTO-5-UPDOWN: Line protocol on Interface FastEthernet0/5, changed state to down

SW-ACC# show interfaces fa0/5
FastEthernet0/5 is down, line protocol is down (err-disabled)

SW-ACC# show interfaces status
Port      Name               Status       Vlan       Duplex  Speed Type
Fa0/5     Bob                err-disabled 10         auto    auto  10/100BaseTX
Fa0/6     new-pc             connected    10         a-full  a-100 10/100BaseTX
```

**工單 2（新 PC，剛插上線）**

```
SW-ACC# show spanning-tree interface fa0/6
Vlan             Role Sts Cost      Prio.Nbr Type
---------------- ---- --- --------- -------- --------------------------------
VLAN0010         Desg LRN 19        128.6    P2p
```

（再等一會兒，`Sts` 會變成 `FWD`。）

**工單 3（Hypervisor）**

```
SW-ACC# show interfaces fa0/20 switchport | include Administrative Mode|Operational Mode
Administrative Mode: trunk
Operational Mode: trunk

SW-ACC# show spanning-tree interface fa0/20 detail | include portfast|Portfast|PortFast
（沒有輸出）
```

（以上 log 與 `show` 輸出是依 lesson 06 的常見 IOS 輸出整理的示意；欄位排版以實機為準。）

English check: *Fa0/5 is err-disabled because it received a BPDU; Fa0/6 is slow because PortFast is not enabled; Fa0/20 is a trunk port, so `spanning-tree portfast default` would not have affected it.*

## 提示

**L1（方向）**：工單 1 的 log 最上面那一行說了誰觸發、誰被關。工單 2 與 3 的共同點是「等了一段固定的時間」，那段時間是哪兩個狀態？

**L2（具體）**：BPDU Guard 看的是「有沒有收到 BPDU」，不是看對方是不是 PC。重開埠之前，先確認 Bob 的交換器還在不在。證據 0 裡，哪些介面有 PortFast？`spanning-tree portfast` 與 `spanning-tree portfast trunk` 的**適用範圍**一樣嗎？

**L3（近乎答案）**：
```
（工單 1）先把 Bob 的交換器拔掉，再
SW-ACC(config)# interface fa0/5
SW-ACC(config-if)# shutdown
SW-ACC(config-if)# no shutdown
（工單 2）在 Fa0/6 上，打開 ______
（工單 3）Fa0/20 是 trunk，要用 ______ 這個介面指令
```

## AI-ONLY

<!-- AI-ONLY -->
**診斷與修法**

| 工單 | 原因 | 修法 |
|---|---|---|
| 1 | Bob 的交換器送出 BPDU，Fa0/5 因介面層級的 `spanning-tree bpduguard enable`（證據 0）進入 **err-disabled**。log 裡的 `BLOCK_BPDUGUARD` 與 `bpduguard error detected` 是關鍵。 | **先拔掉 Bob 的交換器**（根本原因）。再 `shutdown` → `no shutdown`。若要自動恢復：`errdisable recovery cause bpduguard`，間隔預設 **300 秒**，可用 `errdisable recovery interval 60` 縮短；ErrDisable Recovery **預設關閉** |
| 2 | Fa0/6 沒有 PortFast，新接上的埠要經過 Listening（15 秒）+ Learning（15 秒）= **30 秒**才 Forwarding；證據中 `LRN` 就是 Learning | `interface fa0/6` → `spanning-tree portfast`（可再加 `spanning-tree bpduguard enable`；或用全域 `spanning-tree portfast default` 讓所有 access 埠一起生效，再用 `spanning-tree portfast bpduguard default` 讓所有 PortFast 埠有保護） |
| 3 | Fa0/20 是 **trunk**，沒有 PortFast，重開機後要經過 Listening + Learning（約 30 秒）；全域 `spanning-tree portfast default` 即使有開也**只對 access 埠生效**，trunk 要用介面指令 `spanning-tree portfast trunk` | `interface fa0/20` → `spanning-tree portfast trunk`（只用在連**終端／伺服器**的 trunk，不要用在接交換器的 trunk） |

**延伸提問**（選用）：若要一次保護所有 PortFast 埠，可加全域 `spanning-tree portfast bpduguard default`；它的範圍是**所有已啟用 PortFast 的埠**，不是所有 access 埠（lesson 06 的陷阱）。

**修好後的驗證**

```
SW-ACC# show spanning-tree interface fa0/6 detail
 Port 6 (FastEthernet0/6) of VLAN0010 is designated forwarding
   ...
   The port is in the portfast mode
   Link type is point-to-point by default
   ...
SW-ACC# show interfaces status
Fa0/5     Bob                connected    10         a-full  a-100 10/100BaseTX
```

（`portfast` 那行的字樣依 IOS 版本，新版可能寫 `portfast edge mode`。）

**ErrDisable Recovery 的行為**（時間軸已用腳本驗算）：若 Bob 的交換器**沒有拔掉**，且設了 `errdisable recovery interval 60`，埠會在 60 秒後被放回，收到 BPDU 後再度 err-disabled，之後約每 60 秒重複一次（60、120、180……）。只靠重開埠或自動恢復，**沒有解決根本原因**。預設間隔 300 秒（lesson 06：Cisco 文件說各 cause 的自動恢復預設關閉，啟用後預設 300 秒）。

**常見錯誤**

| 玩家的說法 | 問題 |
|---|---|
| 「把 Fa0/5 的 BPDU Guard 關掉就好」 | 治標不治本，使用者設備又能改變 STP 拓樸（Bob 的交換器若 priority 更小，會搶 root） |
| 「工單 2 要縮短 hello 或 max age」 | 這兩個 timer 與新埠的 30 秒無關；解法是 PortFast |
| 「工單 3 加 `spanning-tree portfast default` 就好」 | 只對 access 埠有效，Fa0/20 是 trunk |
| 對 trunk 用 `spanning-tree portfast`（沒有 trunk 關鍵字） | 介面指令只在 access 模式生效（lesson 06 的啟用警告：「will only have effect when the interface is in a non-trunking mode」） |
| 把 PortFast 開在連到另一台交換器的埠 | 可能造成暫時的 bridging loop；要用 BPDU Guard 保護 |

**評分**：三張工單都找出原因與修法給 30 XP；缺一張扣 10 XP，並只指出「哪一張工單的證據讀錯」。
<!-- /AI-ONLY -->
