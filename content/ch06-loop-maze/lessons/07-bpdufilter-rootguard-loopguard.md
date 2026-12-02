---
id: ch06-l07
title: BPDU Filter、Root Guard、Loop Guard：工具箱的其餘三把
days: [21]
videos: [jfC_AeJnuhY, 2XE_PgkvSic, uJ5_Klha0ig]
exam: [2.5, 2.5.d]
xp: 10
---

## 故事鉤子

封包城跟隔壁的「遠端科技園區」用 Metro Ethernet 連線。園區的交換器一接上來，居然宣稱「我才是 root」，整個市政網路的最佳路徑被改成繞遠路。另一邊，一條光纖有一邊悄悄壞了，兩端燈還亮著，卻有一個備援埠誤以為「沒有 loop 了」，自己跳出來轉送。Rooty：「工具箱還有三把：Filter、Root Guard、Loop Guard。」

## 比喻

- **BPDU Filter**：把耳機塞住、嘴也貼起來——**不送也不聽** BPDU（用錯就是關掉 STP）。
- **Root Guard**：**「市長選舉外人不得干涉」**。外來的交換器宣稱自己是 root？我不承認，並把那個埠封起來，直到對方不再亂宣稱。
- **Loop Guard**：**「對講機突然沒聲音，不代表可以亂走」**。備援埠突然收不到 BPDU，可能是單向斷線，不是沒 loop，所以保持封鎖。

> 比喻在此為止：耳機、選舉、對講機都只是幫你記觸發條件；真正的行為請以 STP 規則（superior BPDU、BPDU 消失）為準。

## 正式說明

### BPDU Filter：停止送 BPDU

為什麼要？接 PC 的埠每 2 秒還在送 BPDU，雖然很微小，但浪費資源，也洩漏 LAN 的 STP 拓樸資訊給使用者。

| 設定 | 指令 | 行為 |
|---|---|---|
| 介面 | `spanning-tree bpdufilter enable` | **不送 BPDU，收到的 BPDU 也無視**。等於在該埠關掉 STP，可能造成**永久 loop**，慎用 |
| 全域 | `spanning-tree portfast bpdufilter default` | 套用在**所有 PortFast 埠**：不送 BPDU；但若**收到 BPDU，PortFast 與 filter 都取消**，變回一般 STP port |
| 排除 | `spanning-tree bpdufilter disable` | 介面層級排除 |

**建議：要用就用全域版本**。介面版把 STP 關掉，是製造廣播風暴的捷徑。

與 BPDU Guard 同時啟用：
- Filter 是**全域**啟用 → 收到 BPDU 時 Filter 失效，**Guard 觸發 → err-disabled**。
- Filter 是**介面**啟用 → BPDU 被無視，**Guard 完全沒機會作用**。

### Root Guard：不接受外來 root

情境：服務商（SW1~SW3）要讓 SW1 永遠是 root，客戶端交換器（SW4~SW6）接上來，即使你把 root priority 設成 0，**對方只要同樣 priority 且 MAC 更小就會當選**。

- 在**連到不受控交換器**的埠上設定：`spanning-tree guard root`（只能在介面設，沒有全域版本）。
- 這個埠收到 **superior BPDU**（宣稱更優 root 的 BPDU）時，不會接受，而是進入 **root-inconsistent（broken）**，被封鎖，資料不能過。
- **自動恢復**：只要對方不再送 superior BPDU（例如客戶把 SW6 priority 調高），約 **max age 20 秒**後自動解鎖，不用在 root guard 那台下指令，也不用 ErrDisable Recovery。
- 該設在哪？服務商**面向客戶的埠**。客戶自己**不要**在連服務商的埠上設，否則連線被切斷就沒意義。

```
SW2(config)#interface g0/2
SW2(config-if)#spanning-tree guard root
%Root guard enabled on port GigabitEthernet0/2.

%SPANTREE-2-ROOTGUARD_BLOCK: Root guard blocking port GigabitEthernet0/2 on VLAN0001.

SW2#show spanning-tree
...
Interface        Role Sts Cost      Prio.Nbr Type
---------------- ---- --- --------- -------- --------------------------------
Gi0/0            Root FWD 4         128.1    P2p
Gi0/2            Desg BKN*4         128.3    P2p *ROOT_Inc

%SPANTREE-2-ROOTGUARD_UNBLOCK: Root guard unblocking port GigabitEthernet0/2 on VLAN0001.
```

`BKN` = Broken，`*ROOT_Inc` = Root Inconsistent（原因）。

### Loop Guard：BPDU 突然沒了，不准轉送

先認識 **unidirectional link（單向鏈路）**：資料只能一個方向通。常見於**光纖**（兩條光纖各管一個方向，其中一條出事，但兩端沒偵測到，介面仍是 up/up）。

```
          BPDU ──▶ 
[SW2] G0/1 ═══════ G0/1 [SW3]     ← SW2 到 SW3 方向斷了，但 SW3 以為鏈路正常
```

沒有 Loop Guard 時：SW3 的 non-designated（blocking）埠收不到 BPDU，max age 倒數完 → 以為沒 loop → 轉成 designated 開始轉送 → **loop**（對方因為 SW3 的 BPDU 較差而無視）。

有 Loop Guard：計時器歸零時**不會**變 designated，而是進入 **loop-inconsistent（broken）**，維持封鎖；鏈路修好、重新收到 BPDU 就**自動恢復**。

| 設定 | 指令 |
|---|---|
| 介面 | `spanning-tree guard loop` |
| 全域 | `spanning-tree loopguard default`（全部符合條件的埠） |
| 排除 | `spanning-tree guard none`（介面層級） |

應設在**預期會收到 BPDU 的埠**：root port 與 non-designated port（不是 designated port）。

```
%SPANTREE-2-LOOPGUARD_BLOCK: Loop guard blocking port GigabitEthernet0/1 on VLAN0001.

SW3#show spanning-tree
Interface        Role Sts Cost      Prio.Nbr Type
---------------- ---- --- --------- -------- --------------------------------
Gi0/0            Root FWD 4         128.1    P2p
Gi0/1            Altn BKN*4         128.2    P2p *LOOP_Inc

SW3#show spanning-tree interface g0/1 detail
 ...
   Loop guard is enabled on the port
```

### Root Guard 與 Loop Guard 互斥

- Root Guard：防止 **designated** 埠被變成 root port。
- Loop Guard：防止 **root / non-designated** 埠被變成 designated。
- 兩者目的相反，**同一個埠只能有一個**。後設定的會**取代**前面的（`guard root` 取代 `guard loop`，反之亦然）；介面指令比全域指令**更具體**，所以介面指令優先於全域預設。

### 工具箱總比較

| 功能 | 保護什麼 | 觸發條件 | 結果 | 恢復 | 全域指令 |
|---|---|---|---|---|---|
| PortFast | 讓終端快速上線 | — | 直接 forwarding | — | `portfast default`（access port） |
| BPDU Guard | 終端埠被接了交換器 | 收到 BPDU | **err-disabled** | 手動 shut/no shut 或 ErrDisable Recovery | `portfast bpduguard default`（PortFast 埠） |
| BPDU Filter | 不對終端送 BPDU | — | 介面版：不送也不收；全域版：收到 BPDU 即取消 | — | `portfast bpdufilter default` |
| Root Guard | root 位置不被外人搶 | 收到 superior BPDU | **root-inconsistent（broken）** | **自動** | 無 |
| Loop Guard | 單向鏈路造成 loop | 預期收的 BPDU 沒了 | **loop-inconsistent（broken）** | **自動** | `loopguard default` |

## 考試會怎麼考

1. 一句話配對：「防使用者接交換器」= BPDU Guard；「防外人搶 root」= Root Guard；「防單向鏈路造成 loop」= Loop Guard；「停止對終端送 BPDU」= BPDU Filter。
2. **陷阱**：Guard 的結果不同：BPDU Guard → **err-disabled**（要手動或 recovery）；Root / Loop Guard → **broken**（inconsistent，**自動恢復**）。
3. **陷阱**：介面版 BPDU Filter 等於關掉 STP，可能製造**永久 loop**；全域版較安全。
4. **陷阱**：Root Guard 沒有全域指令；Root Guard 與 Loop Guard 互斥。
5. Root guard 設在**面對你不控制的交換器的 designated 埠**；Loop guard 設在**預期收 BPDU 的 root / alternate 埠**。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| BPDU Filter | BPDU 過濾器 | Feature that prevents a port from sending (and, on interface level, receiving) BPDUs. |
| Root Guard | 根保護 | Feature that blocks a port that receives a superior BPDU so it cannot become a root port. |
| Loop Guard | 迴圈保護 | Feature that prevents a non-designated or root port from becoming designated when BPDUs stop arriving. |
| Unidirectional link | 單向鏈路 | A link on which traffic flows in only one direction. |
| root-inconsistent / loop-inconsistent | 根／迴圈不一致 | Blocked states entered by Root Guard or Loop Guard; recover automatically. |

## 記憶口訣

「Guard BPDU 看見就鎖（err）；Root 看見太強就擋（broken）；Loop 看不見就別動（broken）；Filter 封嘴塞耳，慎用。」

## Check-in

**Q1.** 配對：(1) 服務商不想讓客戶交換器變 root　(2) 光纖單向斷線可能造成 loop　(3) 不想對接 PC 的埠送 BPDU　對應 A. Loop Guard　B. BPDU Filter　C. Root Guard。

**Q2.（選兩個）** 下列哪兩個功能被觸發後，埠**不需要**管理員下指令就會自動恢復？
A. BPDU Guard　B. Root Guard　C. Loop Guard　D. 介面層級的 BPDU Filter

**Q3.** 一個埠先設定 `spanning-tree guard loop`，後來又設定 `spanning-tree guard root`。這個埠現在是哪個 Guard 生效？

<!-- AI-ONLY -->
**Q1 答案**：(1) C Root Guard；(2) A Loop Guard；(3) B BPDU Filter。
**Q2 答案**：B、C。Root Guard 與 Loop Guard 的 broken（inconsistent）狀態在不再收到 superior BPDU / 重新收到 BPDU 時自動恢復。BPDU Guard 的 err-disabled 預設需手動 shut/no shut 或啟用 ErrDisable Recovery。
**Q3 答案**：Root Guard。兩者互斥，後設定者取代前者，Loop Guard 被停用。
<!-- /AI-ONLY -->
