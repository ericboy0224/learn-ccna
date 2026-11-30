---
id: ch06-l06
title: PortFast 與 BPDU Guard：給 PC 的快速通道與門口保全
days: [21]
videos: [zqzppl4LOwk, jfC_AeJnuhY]
exam: [2.5, 2.5.c, 2.5.d]
xp: 10
---

## 故事鉤子

會計部的 Bob 嫌牆上的網路孔不夠用，從家裡帶了一台舊交換器接上去。五分鐘後，整個辦公室的最佳路徑都被改走遠路。Rooty 把 Bob 的名字寫在小本本上：「STP 工具箱，今天要學兩把螺絲起子：一把讓 PC 快速上線，一把把 Bob 關在門外。」

## 比喻

- **PortFast** = 員工專用的**快速通道刷卡門**：我確定你是員工（終端設備），不用走完 30 秒的安檢流程（Listening、Learning），刷了就進。
- **BPDU Guard** = 門口的**保全**：這扇門只准員工走。有人帶了一台「交換器」（會送 BPDU）想從這扇門進來？保全立刻鎖門（`err-disabled`），誰來都不給進。

> 比喻在此為止：刷卡門與保全只是幫你記用途；PortFast 並不「驗證身分」，它只是跳過等待，是否危險要靠 BPDU Guard 把關。

## 正式說明

### PortFast：跳過 30 秒

- 問題：PC 接上 port 後，port 雖然 up/up，但要先經過 Listening（15 秒）+ Learning（15 秒），**30 秒內丟掉所有資料**。使用者只會說「網路壞了」。
- 而 PC 根本不會形成 loop，這 30 秒是浪費。
- **PortFast**：port 一啟用就**直接進 Forwarding**，跳過 Listening / Learning。
- **只能用在連到終端（PC、伺服器、印表機）或路由器的埠**。接到交換器 → 可能造成暫時的 Layer 2 loop。

兩種設定法：

| 指令 | 位置 | 範圍 |
|---|---|---|
| `spanning-tree portfast` | 介面 | 只有這個埠，且只在 **access 模式**生效 |
| `spanning-tree portfast default` | 全域 | **所有 access port**（trunk 不含） |
| `spanning-tree portfast disable` | 介面 | 把某個埠排除（全域開啟之後用） |
| `spanning-tree portfast trunk` | 介面 | 在 **trunk** 埠啟用（例如連路由器的 router-on-a-stick、連虛擬化伺服器）；只能逐埠設定 |

小細節：
- 較新的 IOS 會自動加上 **edge** 關鍵字：你輸入 `spanning-tree portfast`，running-config 會變成 `spanning-tree portfast edge`；trunk 版會變 `edge trunk`；default 版會變 `edge default`。兩種寫法效果一樣。（`portfast disable` 例外，不加 edge。）Packet Tracer 較舊，可能不支援 `edge`。
- PortFast 另有 `network` 模式（Bridge Assurance 用），**CCNA 不考**。
- PortFast 的埠**仍然會送 BPDU**；如果它收到 BPDU，會退回成普通 STP port（失去 PortFast）。

啟用時的警告（別怕，那是設計）：

```
SW1(config)#interface g0/1
SW1(config-if)#spanning-tree portfast
%Warning: portfast should only be enabled on ports connected to a single
 host. Connecting hubs, concentrators, switches, bridges, etc... to this
 interface  when portfast is enabled, can cause temporary bridging loops.
 Use with CAUTION

%Portfast has been configured on GigabitEthernet0/1 but will only
 have effect when the interface is in a non-trunking mode.
```

### Bob 事件：為什麼需要 BPDU Guard

PortFast 埠收到 Bob 交換器的 BPDU 後，會乖乖當一般 STP port；若 Bob 的交換器 priority 比你的 root 還低（例如 4096），它就會**搶走 root bridge 位置**，全網的 root port 轉向 Bob，原本的最佳路徑被封鎖。就算不惡意，也不能讓使用者的設備改變 STP 拓樸。

### BPDU Guard

- 在**預期只接終端**的埠上啟用。**收到任何 BPDU → 立刻進入 `err-disabled`**（等於被關掉，不能收發資料與 BPDU）。
- 兩種設定：

| 指令 | 位置 | 範圍 |
|---|---|---|
| `spanning-tree bpduguard enable` | 介面 | 只有這個埠 |
| `spanning-tree portfast bpduguard default` | 全域 | **所有已啟用 PortFast 的埠**（不是所有 access port） |
| `spanning-tree bpduguard disable` | 介面 | 排除某個埠 |

注意兩者範圍不同：`portfast default` → **所有 access port**；`bpduguard default` → **所有 PortFast 埠**。

違規時的訊息（真實交換器）：

```
%SPANTREE-2-BLOCK_BPDUGUARD: Received BPDU on port Gi0/1 with BPDU Guard enabled. Disabling port.
%PM-4-ERR_DISABLE: bpduguard error detected on Gi0/1, putting Gi0/1 in err-disable state
%LINK-3-UPDOWN: Interface GigabitEthernet0/1, changed state to down
%LINEPROTO-5-UPDOWN: Line protocol on Interface GigabitEthernet0/1, changed state to down
```

```
SW3#show interfaces g0/1
GigabitEthernet0/1 is down, line protocol is down (err-disabled)
```

### 把 err-disabled 的埠救回來

**先解決根本原因**（把 Bob 的交換器拔掉），否則一救回來又被關。兩種方法：

1. 手動：`shutdown` → `no shutdown`
2. 自動：**ErrDisable Recovery**（預設**關閉**，間隔 **300 秒**）

```
SW3(config)#errdisable recovery cause bpduguard
SW3(config)#errdisable recovery interval 60

SW3#show errdisable recovery
ErrDisable Reason            Timer Status
-----------------            --------------
arp-inspection               Disabled
bpduguard                    Enabled
...
Timer interval: 60 seconds

Interfaces that will be enabled at the next timeout:

Interface       Errdisable reason       Time left(sec)
---------       -----------------       --------------
    Gi0/1       bpduguard                           56
```

（`show errdisable recovery` 的 reason 清單很長，上面只列重點。）

### 驗證

```
SW1#show spanning-tree interface g0/1 detail
 Port 1 (GigabitEthernet0/1) of VLAN0001 is designated forwarding
   Port path cost 4, Port priority 128, Port Identifier 128.1.
   ...
   The port is in the portfast edge mode
   Link type is point-to-point by default
   Bpdu guard is enabled
   BPDU: sent 77, received 0
```

PC 接的 PortFast 埠：`sent` 一直增加，`received` 是 **0**（PC 不跑 STP）。

## 考試會怎麼考

1. PortFast 的目的：**跳過 Listening 與 Learning**，終端立即 forwarding。
2. **陷阱**：`spanning-tree portfast default` 只對 **access port** 生效；trunk 要用介面指令 `spanning-tree portfast trunk`。
3. **陷阱**：`spanning-tree portfast bpduguard default` 啟用在**所有 PortFast 埠**，不是所有 access port。
4. BPDU Guard 觸發後介面狀態是 **err-disabled**；重啟要 `shutdown` / `no shutdown` 或 ErrDisable Recovery（預設關閉、300 秒）。
5. 「怎麼防止使用者接交換器造成 loop」→ **BPDU Guard**（不是 PortFast、不是 root guard）。
6. PortFast 不能接交換器，否則可能造成暫時的 bridging loop。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| PortFast (edge port) | 快速埠（邊緣埠） | A feature that moves an access port directly to the forwarding state, skipping listening and learning. |
| BPDU Guard | BPDU 守衛 | Feature that places a port into err-disabled state when it receives a BPDU. |
| err-disabled | 錯誤停用 | Port state in which the switch has disabled the interface because of a violation. |
| ErrDisable Recovery | 錯誤停用自動恢復 | Feature that re-enables err-disabled ports after a timer; disabled by default, 300 seconds. |
| spanning-tree portfast default | 全域 PortFast | Enables PortFast on all access ports. |

## 記憶口訣

「PortFast 跳安檢，只給終端走；Guard 收 BPDU 就鎖門，err-disabled 要先拔人再 shut/no shut。」

## Check-in

**Q1.** 在全域設定 `spanning-tree portfast default` 後，哪些埠會啟用 PortFast？

**Q2.** 你下了 `spanning-tree portfast bpduguard default`，BPDU Guard 會啟用在哪些埠？

**Q3.** SW3 G0/1 因為 Bob 的交換器被 err-disabled。你在 Bob 的交換器還插著的情況下，對 G0/1 做 `shutdown` 再 `no shutdown`，會發生什麼事？

<!-- AI-ONLY -->
**Q1 答案**：所有 **access port**（trunk 不會）。若玩家說「所有埠」，提示「想想 trunk 通常接什麼」。
**Q2 答案**：所有「已啟用 PortFast」的埠（而不是所有 access port）。
**Q3 答案**：埠先恢復 up，但 Bob 的交換器很快又送來 BPDU，BPDU Guard 再次觸發，介面又被 err-disabled。要先把交換器拔掉，再重啟埠（或用 ErrDisable Recovery）。
<!-- /AI-ONLY -->
