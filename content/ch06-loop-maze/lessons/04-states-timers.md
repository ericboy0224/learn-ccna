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

> 比喻在此為止：新員工入職是為了好記；STP 的 Listening／Learning 是演算法確認沒有 loop 的等待時間，不是在「審查」設備。

## 正式說明

### 五種 STP 狀態

| 狀態 | 收發 BPDU | 收發一般資料 | 學 MAC | 備註 |
|---|---|---|---|---|
| **Blocking** | 只**收**，不轉送 BPDU | 否（丟棄） | 否 | non-designated 的穩定狀態 |
| **Listening** | 收＋送 | 否 | 否 | **過渡**，預設 15 秒（forward delay） |
| **Learning** | 收＋送 | 否 | **是** | **過渡**，預設 15 秒（forward delay） |
| **Forwarding** | 收＋送 | **是** | 是 | root / designated 的穩定狀態 |
| **Disabled** | 無 | 無 | 無 | 介面被 `shutdown`，不參與 STP |

- **穩定狀態只有兩個**：Blocking（non-designated）、Forwarding（root、designated）。
- Listening 與 Learning 是**過渡狀態**，只有 root / designated 的埠會經過；non-designated 不會進 Listening。
- Learning 比 Listening 多的唯一差別：**開始學 MAC**（先把 MAC table 建好，轉成 forwarding 後不用再全部 flood）。

### 三個計時器（預設值要背）

| 計時器 | 預設 | 作用 |
|---|---|---|
| **Hello** | **2 秒** | root bridge 每隔多久送一次 Hello BPDU |
| **Forward delay** | **15 秒** | Listening 與 Learning **各自**的長度（不是兩者合計） |
| **Max age** | **20 秒** | 一個埠多久收不到 BPDU，才判定拓樸出事、重新計算 |

BPDU 的傳遞：收斂後只有 root 產生 BPDU，其他交換器只從自己的 **designated port** 往下游轉送（更新 root cost、送出者 ID 等欄位）；root port 與 non-designated port 是**收**BPDU 的那端。root bridge 的計時器設定會**套用到全網**，其他交換器自己的設定不算數。

### Max age 倒數故事

某個 blocking 埠平常每 2 秒收到一次 BPDU，max age 計時器就被重置成 20。如果上游鏈路斷了，BPDU 不來了：

- 計時器一路倒數；如果期間又收到 BPDU，就重置，什麼事都沒發生。
- 倒數到 0 → 交換器重算 root / root port / designated。
- 如果某個 Blocking 埠因此要變成 root 或 designated：**Blocking → Listening（15 秒）→ Learning（15 秒）→ Forwarding**。

```
Blocking ──(max age 20 秒)──▶ Listening ──15 秒──▶ Learning ──15 秒──▶ Forwarding
總計最多 20 + 15 + 15 = 50 秒才能通
```

反過來，**Forwarding 可以直接變 Blocking**（封鎖不可能造成 loop），但 Blocking 絕不能直接跳 Forwarding。

### BPDU 長什麼樣（認識就好）

- Cisco PVST+ 的 BPDU 目的 MAC：**0100.0ccc.cccd**
- 標準 STP（802.1D）的 BPDU 目的 MAC：**0180.c200.0000**
- 重要欄位：Root Identifier（root 的 priority + VLAN + MAC）、Root Path Cost（root 自己送時為 0）、Bridge Identifier（送出者）、Port Identifier、Message Age、Max Age / Hello / Forward Delay。
- Port ID 例：`0x8002` → 前兩位 `0x80` = **128** = port priority，後面 `02` = 2 號埠（所以顯示成 `128.2`）。
- **PVST** 只支援 ISL 封裝，**PVST+** 支援 dot1q；現在說 PVST 通常指 PVST+。

### 指令與輸出

```
SW1#show spanning-tree summary
Switch is in pvst mode
Root bridge for: none
Extended system ID           is enabled
Portfast Default             is disabled
Portfast Edge BPDU Guard Default  is disabled
Portfast Edge BPDU Filter Default is disabled
Loopguard Default            is disabled
EtherChannel misconfig guard is enabled
UplinkFast                   is disabled
BackboneFast                 is disabled
Configured Pathcost method used is short

Name                   Blocks Listens Learns Forwards STP Active
---------------------- ------ ------- ------ ------- ----------
VLAN0001                    1       0      0       3          4
---------------------- ------ ------- ------ ------- ----------
1 vlan                      1       0      0       3          4
```

最右欄 `STP Active` = 這個 VLAN 有多少介面正在跑 STP；中間四欄加起來就是各狀態的埠數。`Listens` / `Learns` 通常是 0，除非剛好有介面正在過渡。

## 考試會怎麼考

1. 狀態表：哪個狀態「學 MAC 但不轉送」→ **Learning**；哪個「收 BPDU 不學 MAC」→ Blocking / Listening。
2. 計時器數字：2 / 15 / 20；Blocking→Forwarding 最久 **50 秒**（20 + 15 + 15）；一個新 PC 接上沒有 PortFast 要等 **30 秒**。
3. **陷阱**：Forward delay 15 秒是「每個狀態」，兩個過渡狀態共 30 秒。
4. **陷阱**：Blocking 的埠**會收** BPDU（否則無法知道上游斷了），但**不轉送** BPDU、不學 MAC。
5. 想讓新接上的 PC 更快連線：開 **PortFast**，或縮短 forward delay（但官方建議保留預設）；縮短 hello 或 max age 解決不了這個問題。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| Blocking | 封鎖 | State in which a port receives BPDUs but does not forward frames or learn MACs. |
| Listening | 聆聽 | Transitional state in which the port sends and receives BPDUs but does not learn MACs or forward data. |
| Learning | 學習 | Transitional state in which the port learns MAC addresses but does not forward data. |
| Forwarding | 轉送 | State in which the port sends and receives data frames. |
| Hello / Forward delay / Max age | Hello／轉送延遲／最大壽命 | Default STP timers of 2, 15, and 20 seconds. |
| Convergence | 收斂 | The time it takes for all switches to agree on a loop-free topology after a change. |

## 記憶口訣

「擋、聽、學、轉：Blocking 聽不說；Listening、Learning 各 15；Learning 才記 MAC。2 / 15 / 20，到通 50。」

## Check-in

**Q1.** 一個 Blocking 的埠因為上游斷線被選為新的 root port。預設計時器下，從上游最後一個 BPDU 算起，最久要多少秒才開始轉送資料？

**Q2.（選兩個）** 你接上 PC 後約 30 秒都連不上網。哪兩個做法可以讓它更快連線（每個都是完整解法）？
A. 在該埠啟用 PortFast　B. 縮短 hello timer　C. 縮短 forward delay timer　D. 縮短 max age timer

**Q3.** 哪個 STP 狀態「會學習 MAC，但不轉送一般資料」？

<!-- AI-ONLY -->
**Q1 答案**：50 秒（max age 20 + Listening 15 + Learning 15）。
**Q2 答案**：A、C。PortFast 直接跳過 Listening/Learning；forward delay 縮短讓兩狀態變短。B（hello）只是 BPDU 發送頻率，D（max age）只影響「多久判定上游失效」，與新接上的埠無關。
**Q3 答案**：Learning。
<!-- /AI-ONLY -->
