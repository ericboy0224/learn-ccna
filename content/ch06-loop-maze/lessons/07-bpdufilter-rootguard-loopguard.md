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

> 比喻在此為止：耳機、選舉、對講機都只是幫你記觸發條件；真正的行為請以 STP 規則（superior BPDU、BPDU 消失）為準。Root Guard 並不「承認」或「不承認」對方，而是把收到 superior BPDU 的埠擋住；Loop Guard 也不是「對講機」，是計時器到期時不改變埠角色。

## 正式說明

### BPDU Filter：停止送 BPDU

為什麼要？接 PC 的埠每 2 秒還在送 BPDU，雖然很微小，但浪費資源，也洩漏 LAN 的 STP 拓樸資訊給使用者。

| 設定 | 指令 | 行為 |
|---|---|---|
| 介面 | `spanning-tree bpdufilter enable` | **不送 BPDU，收到的 BPDU 也無視**。等於在該埠關掉 STP，可能造成**永久 loop**，慎用 |
| 全域 | `spanning-tree portfast bpdufilter default` | 套用在**所有 PortFast 埠**：該埠不送 BPDU（連線剛啟用時是否先送少量 BPDU，各版本文件寫法不同，以官方文件為準）；但若**收到 BPDU，PortFast 與 filter 都取消**，變回一般 STP port（Cisco 文件） |
| 排除 | `spanning-tree bpdufilter disable` | 介面層級排除 |

**建議：要用就用全域版本**。介面版把 STP 關掉，是製造廣播風暴的捷徑。

與 BPDU Guard 同時啟用：
- Filter 是**全域**啟用 → 收到 BPDU 時 Filter 失效；若同時有 BPDU Guard，教學影片的說法是 Guard 會觸發 → err-disabled（此組合的細節未在官方文件逐字查到，以官方文件為準）。
- Filter 是**介面**啟用 → BPDU 被無視，**Guard 完全沒機會作用**。

### Root Guard：不接受外來 root

情境：服務商（SW1~SW3）要讓 SW1 永遠是 root，客戶端交換器（SW4~SW6）接上來，即使你把 root priority 設成 0，**對方只要同樣 priority 且 MAC 更小就會當選**。

- 在**連到不受控交換器**的埠上設定：`spanning-tree guard root`（只能在介面設，沒有全域版本）。
- 這個埠收到 **superior BPDU**（宣稱更優 root 的 BPDU）時，不會接受，而是進入 **root-inconsistent（broken）**，被封鎖，資料不能過。
- **自動恢復**：Cisco 文件：只要對方不再送 superior BPDU（例如客戶把 SW6 priority 調高），埠就會自動解鎖，之後依一般 STP 流程經過 Listening、Learning 才回到 Forwarding（Rapid PVST+ 下改用握手）。不用在 root guard 那台下指令，也不用 ErrDisable Recovery。實際花多久以官方文件與你的版本為準。
- 該設在哪？服務商**面向客戶的埠**。客戶自己**不要**在連服務商的埠上設，否則連線被切斷就沒意義。

```
SW2(config)#interface g0/2
SW2(config-if)#spanning-tree guard root
（啟用時的提示訊息格式依版本不同，這裡省略。）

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
[SW2] G0/1 ──✗──▶ G0/1 [SW3]   ← SW2 送出的 BPDU 到不了 SW3（單向壞掉）
[SW2] G0/1 ◀────── G0/1 [SW3]   ← SW3 → SW2 方向仍然通，兩端燈號仍是 up
```

沒有 Loop Guard 時：SW3 的 non-designated（blocking）埠收不到 BPDU，max age 倒數完 → 以為沒 loop → 轉成 designated 開始轉送 → **loop**（對方因為 SW3 的 BPDU 較差而無視）。

有 Loop Guard：計時器歸零時**不會**變 designated，而是進入 **loop-inconsistent（broken）**，維持封鎖；鏈路修好、重新收到 BPDU 就**自動恢復**。

注意：Loop Guard 本身不是在「偵測」單向鏈路，而是在 BPDU 消失時**不讓埠轉送**，避免 loop；Cisco 文件說同時啟用 UDLD（UniDirectional Link Detection，單向鏈路偵測，本課不展開）與 Loop Guard 保護最完整。另外 Loop Guard **不能用在 PortFast 埠**（Cisco 文件）。

| 設定 | 指令 |
|---|---|
| 介面 | `spanning-tree guard loop` |
| 全域 | `spanning-tree loopguard default`（套用在符合條件的埠；確切條件以官方文件為準） |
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
- 兩者目的相反，Cisco 文件寫明**不能同時啟用在同一個埠**（例如已啟用 root guard 時不能再啟用 loop guard）。若嘗試設定第二個，是被拒絕還是取代前一個，依平台與版本而異，以你的 IOS 為準（教學影片的說法是「後設定者取代」，未在官方文件逐字查到）。
- 介面指令比全域指令**更具體**，所以介面設定優先於全域預設。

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
2. **陷阱**：Guard 的結果不同：BPDU Guard → **err-disabled**（要手動或 recovery）；Root / Loop Guard → **inconsistent（show 裡顯示 BKN\*）**，**自動恢復**。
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
| root-inconsistent / loop-inconsistent | 根／迴圈不一致 | Blocked states entered by Root Guard or Loop Guard; the port recovers automatically when the condition clears. |

## 記憶口訣

「Guard BPDU 看見就鎖（err）；Root 看見太強就擋（broken）；Loop 看不見就別動（broken）；Filter 封嘴塞耳，慎用。」

## Check-in

**Q1.** Which feature is best for each need? (1) A service provider must prevent a customer switch from becoming the root bridge. (2) A failed fiber strand makes one direction stop carrying BPDUs while the link stays up. (3) You do not want a port that connects to a PC to send BPDUs.
A. (1) Root Guard, (2) Loop Guard, (3) BPDU Filter
B. (1) Loop Guard, (2) Root Guard, (3) BPDU Guard
C. (1) BPDU Guard, (2) BPDU Filter, (3) Root Guard
D. (1) BPDU Filter, (2) BPDU Guard, (3) Loop Guard

**Q2.** Which two features recover automatically, with no administrator command, after the triggering condition clears? (Choose two.)
A. BPDU Guard (default behavior)
B. Root Guard
C. Loop Guard
D. Interface-level BPDU Filter

**Q3.** Which statement about Root Guard and Loop Guard is true?
A. Both are enabled globally with `spanning-tree guard default`.
B. They cannot both be active on the same port.
C. Root Guard should be enabled on root and alternate ports.
D. Loop Guard puts the port into the err-disabled state.

<!-- AI-ONLY -->
**Q1 答案：A。** 中文大意：(1) 服務商不讓客戶交換器當 root、(2) 光纖單向斷線、(3) 不讓接 PC 的埠送 BPDU，各配哪個功能？Root Guard / Loop Guard / BPDU Filter。其餘選項把功能對錯，例如 BPDU Guard 是收到 BPDU 就 err-disabled，不是「不送 BPDU」。
**Q2 答案：B、C。** 中文大意：哪兩個功能在條件解除後自動恢復？Root Guard（不再收到 superior BPDU）與 Loop Guard（重新收到 BPDU）。BPDU Guard 預設需手動 shut/no shut 或啟用 ErrDisable Recovery；介面層級 BPDU Filter 不是會「觸發」的保護功能，沒有恢復的概念。
**Q3 答案：B。** 中文大意：關於 Root Guard 與 Loop Guard 的敘述何者正確？Cisco 文件寫明兩者不能同時在同一個埠啟用。A 沒有這個全域指令（Root Guard 無全域版，Loop Guard 是 `spanning-tree loopguard default`）；C 說反了：Root Guard 設在 designated 埠，Loop Guard 才設在 root/alternate 埠；D 錯：Loop Guard 的結果是 loop-inconsistent，不是 err-disabled。
答錯補救：請玩家畫出「Root Guard 守 designated 埠、Loop Guard 守 root/alternate 埠」。
<!-- /AI-ONLY -->

## 來源

- Cisco, Spanning Tree Protocol Root Guard Enhancement（superior BPDU、root-inconsistent、自動恢復後經 Listening/Learning）— https://www.cisco.com/c/en/us/support/docs/lan-switching/spanning-tree-protocol/10588-74.html
- Cisco, Loop Guard and BPDU Skew Detection（Loop Guard 行為、與 UDLD 搭配）— https://www.cisco.com/c/en/us/support/docs/lan-switching/spanning-tree-protocol/10596-84.html
- Cisco, Spanning Tree PortFast BPDU Guard Enhancement（`bpdufilter`：介面版與全域版差異；全域版收到 BPDU 失去 PortFast 與 filter）— https://www.cisco.com/c/en/us/support/docs/lan-switching/spanning-tree-protocol/10586-65.html
- Cisco, Troubleshoot STP Root Inconsistency（ROOTGUARD_BLOCK 訊息）— https://www.cisco.com/c/en/us/support/docs/lan-switching/per-vlan-spanning-tree-plus-pvst-/225591-troubleshoot-stp-root-inconsistency-due.html
- Root guard 與 loop guard 互斥、Loop Guard 不可用於 PortFast：Cisco Catalyst 設定指南鏡像 — https://www.manualslib.com/manual/357704/Cisco-4500m.html?page=221
- 考綱 2.5.d：CCNA 200-301 Official Cert Guide 章節 — https://www.oreilly.com/library/view/ccna-200-301-official/9780138229856/ch10.xhtml
- 未能逐條查證：全域 BPDU Filter 連線剛啟用時送出的 BPDU 數量、全域 filter 與 BPDU Guard 並用的細節、`guard root`／`guard loop` 互相覆蓋或拒絕的行為、各 syslog／`show` 輸出的逐字格式、`loopguard default` 的適用條件。
