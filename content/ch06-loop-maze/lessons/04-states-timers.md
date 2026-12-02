---
id: ch06-l04
title: STP 狀態與計時器：為什麼插上 PC 要等 30 秒
days: [21]
videos: [nWpldCc8msY]
exam: [2.5, 2.5.b]
xp: 10
---

## 故事鉤子

小交 Switchy 把 PC 的網路線插進交換器，燈卻是橘色。「壞掉了嗎？」Rooty 看了一眼手錶：「等。STP 在確認你不是另一台交換器。三十秒後再來問我。」

## 比喻

STP 的 port 像**新員工進公司**：

1. **Blocking**：在門口等，只准聽廣播公告（收 BPDU），不准進辦公室。
2. **Listening**：進大廳，聽取公司規定，確認自己沒有造成混亂（15 秒）。
3. **Learning**：在辦公室旁觀，把同事座位表背下來（學 MAC），但還不能辦公（15 秒）。
4. **Forwarding**：正式上班。

為什麼這麼謹慎？因為一個誤接上線的 port 會造成 Layer 2 loop，後果比多等 30 秒嚴重太多。

> 比喻在此為止：新員工入職是為了好記；STP 的 Listening／Learning 是演算法為了確認沒有 loop 而設的等待時間，不是在「審查」設備。

## 正式說明

本課講的是 classic STP（IEEE 802.1D）的五種狀態。CCNA 200-301 的 2.5 條目以 Rapid PVST+ 為主，Rapid 版本把狀態簡化為 discarding／learning／forwarding（L08 會學），但理解這五個狀態與計時器是對照它的基礎。

### 五種 STP 狀態

| 狀態 | 接收 BPDU | 送出 BPDU | 轉送一般資料 | 學 MAC | 備註 |
|---|---|---|---|---|---|
| **Blocking** | 是 | 否 | 否（丟棄） | 否 | non-designated 的穩定狀態 |
| **Listening** | 是 | 是 | 否 | 否 | **過渡**，預設 15 秒（forward delay） |
| **Learning** | 是 | 是 | 否 | **是** | **過渡**，預設 15 秒（forward delay） |
| **Forwarding** | 是 | 是 | **是** | 是 | root／designated 的穩定狀態 |
| **Disabled** | 否 | 否 | 否 | 否 | 介面被管理性關閉（`shutdown`），不參與 STP |

- **穩定狀態只有兩個**：Blocking（non-designated）、Forwarding（root、designated）。
- Listening 與 Learning 是**過渡狀態**，只有將要成為 root／designated 的埠會經過；non-designated 埠維持 Blocking。
- Learning 比 Listening 多的唯一差別：**開始學 MAC**（先把 MAC table 建好，轉成 forwarding 後不用再全部 flood）。
- 這張表的「送出 BPDU」欄依 802.1D 的狀態定義整理；各平台的實作細節以官方文件為準。

### 三個計時器（預設值要背）

| 計時器 | 預設 | 作用 |
|---|---|---|
| **Hello** | **2 秒** | root bridge 每隔多久送一次 Hello BPDU |
| **Forward delay** | **15 秒** | Listening 與 Learning **各自**的長度（不是兩者合計） |
| **Max age** | **20 秒** | 交換器保存一份收到的 BPDU 資訊多久；超過這段時間沒再收到更新，就視為上游失效、重新計算 |

BPDU 的傳遞：收斂後只有 root 產生 BPDU，其他交換器只從自己的 **designated port** 往下游轉送（更新 root path cost、送出者 ID 等欄位）；root port 與 non-designated port 是**收**BPDU 的那端。**root bridge 的計時器設定會寫在 BPDU 裡傳給全網**，其他交換器自己的設定不算數。

### Max age 倒數故事

某個 blocking 埠平常每 2 秒收到一次 BPDU，保存的資訊一直被更新。如果上游鏈路出問題，BPDU 不再到來：

- 期間又收到 BPDU，資訊就更新，什麼事都沒發生。
- 一直收不到，撐到 max age（20 秒）→ 交換器重算 root／root port／designated。
- 如果某個 Blocking 埠因此要變成 root 或 designated：**Blocking → Listening（15 秒）→ Learning（15 秒）→ Forwarding**。

```
Blocking ──(max age 20 秒)──▶ Listening ──15 秒──▶ Learning ──15 秒──▶ Forwarding
總計最多 20 + 15 + 15 = 50 秒才能通
```

注意：這個 **50 秒是「間接失效」的最壞情況**（BPDU 莫名不來了，要靠 max age 才發現）。若是新接上的埠（例如接 PC 或新插上線），沒有 max age 的等待，只需 Listening 15 + Learning 15 = **30 秒**。實機上的實際時間可能與此有出入（有人觀察到不一定完整等滿 20 秒），考試以 20 + 15 + 15 = 50 為準。

反過來，**Forwarding 可以變成 Blocking**，不需要先經過其他過渡狀態（封鎖不會製造 loop）；但 Blocking 不會直接跳到 Forwarding，一定先經過 Listening 與 Learning。

### BPDU 長什麼樣（認識就好）

- 標準 STP（802.1D）的 BPDU 目的 MAC：**0180.c200.0000**（即 01:80:C2:00:00:00，bridge group 位址）。
- Cisco PVST+ 的 per-VLAN BPDU 目的 MAC：**0100.0ccc.cccd**（01:00:0C:CC:CC:CD）；VLAN 1 的 BPDU 是以標準 IEEE 位址送出。（細節以 Cisco 官方文件為準。）
- 重要欄位：Root Identifier（root 的 priority + VLAN + MAC）、Root Path Cost（root 自己送時為 0）、Bridge Identifier（送出者）、Port Identifier、Message Age、Max Age／Hello Time／Forward Delay。
- Port ID 例：`0x8002` → 前面的 `0x8` 是 4-bit port priority 欄位（對應顯示的 priority 128），`002` 是 12-bit 的 2 號埠，顯示成 `128.2`。
- **PVST**（較舊）只支援 ISL 封裝，**PVST+** 支援 802.1Q（dot1q）；現在說 PVST 通常指 PVST+。

### 指令與輸出

```
SW1#show spanning-tree summary
Switch is in pvst mode
Root bridge for: none
...
Name                   Blocks Listens Learns Forwards STP Active
---------------------- ------ ------- ------ ------- ----------
VLAN0001                    1       0      0       3          4
---------------------- ------ ------- ------ ------- ----------
1 vlan                      1       0      0       3          4
```

（上方標題行 `Switch is in pvst mode`、`Root bridge for:` 與下方表格為常見 Catalyst 輸出；中間 `...` 省略了 Extended system ID、PortFast、BPDU Guard、UplinkFast、pathcost method 等設定摘要，其逐字措辭因平台與版本而異，以實機為準。）

最右欄 `STP Active` = 這個 VLAN 有多少介面正在跑 STP；中間四欄加起來就是各狀態的埠數（在這個例子中 1+0+0+3 = 4）。`Listens`／`Learns` 通常是 0，除非剛好有介面正在過渡。

## 考試會怎麼考

1. 狀態表：哪個狀態「學 MAC 但不轉送」→ **Learning**；哪個「收 BPDU 但不學 MAC」→ Blocking／Listening。
2. 計時器數字：2／15／20；Blocking → Forwarding 最久 **50 秒**（20 + 15 + 15）；新接上的埠沒有 PortFast 要等 **30 秒**。
3. **陷阱**：Forward delay 15 秒是「每個狀態」，兩個過渡狀態共 30 秒。
4. **陷阱**：Blocking 的埠**會收** BPDU（否則無法知道上游斷了），但不轉送資料、不學 MAC。
5. 想讓新接上的 PC 更快連線：在接 PC 的埠開 **PortFast**（L06 會教），它讓埠直接進入 forwarding；縮短 hello 或 max age 解決不了這個問題。
6. 考綱 2.5.b 的狀態是 forwarding／blocking；Rapid PVST+ 的 discarding 對應 802.1D 的 disabled／blocking／listening。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| Blocking | 封鎖 | State in which a port receives BPDUs but does not forward frames or learn MAC addresses. |
| Listening | 聆聽 | Transitional state in which the port sends and receives BPDUs but does not learn MAC addresses or forward data. |
| Learning | 學習 | Transitional state in which the port learns MAC addresses but does not forward data. |
| Forwarding | 轉送 | State in which the port sends and receives data frames. |
| Hello / Forward delay / Max age | Hello／轉送延遲／最大壽命 | Default STP timers of 2, 15, and 20 seconds. |
| Convergence | 收斂 | The time it takes for all switches to agree on a loop-free topology after a change. |

## 記憶口訣

「擋、聽、學、轉：Blocking 只聽；Listening、Learning 各 15；Learning 才記 MAC。2／15／20，到通 50。」

## Check-in

**Q1.** A blocking port stops receiving BPDUs because the upstream path failed, and it is about to become the new root port. With default timers, what is the maximum time from the last received BPDU until it forwards data?
A. 15 seconds　B. 30 seconds　C. 50 seconds　D. 20 seconds

**Q2.（Choose two.）** Which two statements about STP port states are true?
A. A port in the learning state populates the MAC address table but does not forward data frames.
B. A port in the blocking state forwards data frames but does not learn MAC addresses.
C. A port in the listening state learns MAC addresses.
D. The default forward delay of 15 seconds is spent in each of the listening and learning states.

**Q3.** A PC is connected to a switch port with default STP settings, and the link is normal. About how long does the port take to start forwarding the PC's traffic?
A. About 2 seconds　B. About 20 seconds　C. About 30 seconds　D. About 50 seconds

<!-- AI-ONLY -->
**Q1 答案：C。** 中文大意：Blocking 埠因上游失效，要變成新的 root port；預設計時器下，從最後收到 BPDU 起最久多久才轉送資料？max age 20 + Listening 15 + Learning 15 = 50 秒。A 只算一個過渡狀態；B 是 15 + 15，漏了 max age；D 只算 max age。
**Q2 答案：A、D。** 中文大意：選兩個關於 STP port state 正確的敘述。A：Learning 會建 MAC table 但不轉送資料。D：forward delay 15 秒是 listening 與 learning 各一次，合計 30 秒。B 把 blocking 說成會轉送，錯；C 的 listening 不學 MAC，錯。
**Q3 答案：C。** 中文大意：PC 接上預設設定的埠，大約多久開始轉送？沒有 PortFast 時，Listening 15 + Learning 15 = 30 秒（不需要等 max age，因為不是間接失效）。A 是 hello；B 是 max age；D 是間接失效的最壞情況。若玩家問怎麼縮短，帶到 PortFast（L06）。
<!-- /AI-ONLY -->

## 來源

- Cisco：Understanding Rapid Spanning Tree Protocol (802.1w)（搜尋摘要：802.1D 五種 port state；Rapid 把 disabled／blocking／listening 併為 discarding）— https://www.cisco.com/c/en/us/support/docs/lan-switching/spanning-tree-protocol/24062-146.html
- NetworkAcademy：STP 狀態與計時器（第三方，交叉參考 2／15／20 與 50 秒）— https://www.networkacademy.io/index.php/ccna/spanning-tree/spanning-tree-states-and-timers
- Cisco Community：「STP 50 seconds」討論（社群，說明 20 秒在實機上不一定完整出現）— https://community.cisco.com/t5/switching/stp-50-seconds/td-p/589644
- BPDU 目的位址（802.1D 為 01-80-C2-00-00-00；PVST+ 非 VLAN 1 為 01-00-0C-CC-CC-CD，VLAN 1 用 IEEE 位址）：Cisco Community 討論與廠商文件摘要 — https://community.cisco.com/t5/switching/pvst-destination-mac-address/td-p/2699940
- ExtremeXOS STP 狀態（第三方：blocking 不轉送、不學 MAC、仍收 BPDU）— https://documentation.extremenetworks.com/ExtremeXOS%20v33.1.1%20User%20Guide/GUID-5FD91CC7-5948-4D23-A6E7-426DE6C6E42D.shtml
- 考綱 2.5.a／2.5.b：CCNA 200-301 Official Cert Guide Vol 1 ch09 — https://www.oreilly.com/library/view/ccna-200-301-official/9780135768464/ch09.xhtml
- 未能逐條查證：hello 2／forward delay 15／max age 20 預設值與 802.1D 狀態表的 Cisco／IEEE 原文（cisco.com、ieee.org 無法直接開啟，僅見於搜尋摘要與第三方）、blocking 是否送 BPDU 的原文、Port ID 欄位位元分配、`show spanning-tree summary` 中間設定摘要逐字。
