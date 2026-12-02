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

> 比喻在此為止：刷卡門與保全只是幫你記用途；PortFast 並不「驗證身分」，它只是跳過等待，是否危險要靠 BPDU Guard 把關。BPDU Guard 也不是看「對方是不是交換器」，而是看「有沒有收到 BPDU」。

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
- 較新的 IOS 有 **edge** 關鍵字（`spanning-tree portfast edge`，RSTP 稱 PortFast 埠為 edge port）。Cisco 4500 的文件寫明：從 IOS 15.2(4)E／IOS XE 3.8.0E 起，輸入 `spanning-tree portfast [trunk]` 會自動存成 `spanning-tree portfast edge [trunk]`。其他平台是否自動轉寫，以你的 `show running-config` 為準。Packet Tracer 是否支援 `edge` 關鍵字未查證，不確定就用不帶 edge 的寫法。
- PortFast 另有 `network` 模式（Bridge Assurance 用），**CCNA 不考**。
- PortFast 的埠**仍然會送 BPDU**。Cisco 文件指出：以全域 `portfast default` 啟用的埠，收到 BPDU 時會失去 PortFast 的運作狀態、變回一般 STP 埠；PortFast 埠正常情況下不該收到 BPDU，收到就代表接線可能有問題（所以才需要 BPDU Guard）。介面層級設定在各版本的細節以官方文件為準。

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

Bob 的交換器一接上來就會送 BPDU，它會參加 STP 的選舉。若 Bob 的交換器 Bridge ID 比你的 root 還小（例如 priority 4096），它就會**搶走 root bridge 位置**，全網的 root port 轉向 Bob，原本的最佳路徑可能被封鎖。就算不惡意，也不能讓使用者的設備改變 STP 拓樸。（故事為舉例，非真實事件。）

### BPDU Guard

- 在**預期只接終端**的埠上啟用。**收到任何 BPDU → 立刻進入 `err-disabled`**（介面被關掉，等同 shutdown，不能收發資料）。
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
2. 自動：**ErrDisable Recovery**。Cisco 文件：各 cause 的自動恢復**預設都是關閉**；啟用後預設間隔為 **300 秒**（可用 `errdisable recovery interval` 改）。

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

（`show errdisable recovery` 的 reason 清單很長，上面只列重點，欄位排版依版本略有不同；Timer 狀態要在 `errdisable recovery cause bpduguard` 之後才會顯示 Enabled。）

### 驗證

```
SW1#show spanning-tree interface g0/1 detail
 Port 1 (GigabitEthernet0/1) of VLAN0001 is designated forwarding
   Port path cost 4, Port priority 128, Port Identifier 128.1.
   ...
   The port is in the portfast mode
   Link type is point-to-point by default
   Bpdu guard is enabled
   BPDU: sent 77, received 0
```

PC 接的 PortFast 埠：`sent` 一直增加，`received` 是 **0**（PC 不跑 STP）。（`The port is in the portfast ... mode` 那行的字樣依 IOS 版本不同，新版可能寫 `portfast edge mode`。）

## 考試會怎麼考

1. PortFast 的目的：**跳過 Listening 與 Learning**，終端立即 forwarding。
2. **陷阱**：`spanning-tree portfast default` 只對 **access port** 生效；trunk 要用介面指令 `spanning-tree portfast trunk`。
3. **陷阱**：`spanning-tree portfast bpduguard default` 啟用在**所有 PortFast 埠**，不是所有 access port。
4. BPDU Guard 觸發後介面狀態是 **err-disabled**；重啟要 `shutdown` / `no shutdown` 或 ErrDisable Recovery（預設關閉；啟用後預設 300 秒）。
5. 「怎麼防止使用者接交換器造成 loop」→ **BPDU Guard**（不是 PortFast、不是 root guard）。
6. PortFast 不能接交換器，否則可能造成暫時的 bridging loop。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| PortFast (edge port) | 快速埠（邊緣埠） | A feature that moves an access port directly to the forwarding state, skipping listening and learning. |
| BPDU Guard | BPDU 守衛 | Feature that places a port into err-disabled state when it receives a BPDU. |
| err-disabled | 錯誤停用 | Port state in which the switch has disabled the interface because of a violation. |
| ErrDisable Recovery | 錯誤停用自動恢復 | Feature that automatically re-enables err-disabled ports after a timer; disabled by default, and the default interval is 300 seconds. |
| spanning-tree portfast default | 全域 PortFast | Enables PortFast on all access ports. |

## 記憶口訣

「PortFast 跳安檢，只給終端走；Guard 收 BPDU 就鎖門，err-disabled 要先拔人再 shut/no shut。」

## Check-in

**Q1.** You enter `spanning-tree portfast default` in global configuration mode. On which ports is PortFast enabled?
A. All access ports
B. All ports, including trunks
C. All trunk ports only
D. Only ports with `bpduguard enable`

**Q2.** You enter `spanning-tree portfast bpduguard default` in global configuration mode. On which ports is BPDU Guard enabled?
A. All access ports
B. All ports that have PortFast enabled
C. All trunk ports
D. All ports that have received a BPDU

**Q3.** An access port err-disabled because of BPDU Guard. The unauthorized switch is still connected. You enter `shutdown` and then `no shutdown` on the port. What happens?
A. The port returns to forwarding and stays there.
B. The port comes up, receives a BPDU again, and is err-disabled again.
C. The port becomes a trunk.
D. The port stays administratively down until the next reload.

<!-- AI-ONLY -->
**Q1 答案：A。** 中文大意：全域 `portfast default` 會讓哪些埠啟用 PortFast？所有 access port；trunk 要用介面指令 `spanning-tree portfast trunk`。B、C 把 trunk 算進去；D 把 BPDU Guard 混進來。若玩家選 B，提示「trunk 通常接什麼設備？」
**Q2 答案：B。** 中文大意：全域 `portfast bpduguard default` 啟用在哪些埠？所有已啟用 PortFast 的埠，不是所有 access port（陷阱：和 Q1 範圍不同）。D 不存在這種機制。
**Q3 答案：B。** 中文大意：交換器還插著時重啟埠會怎樣？埠恢復 up，對方又送 BPDU，BPDU Guard 再觸發一次 err-disabled。要先拔掉對方，再 `shutdown`/`no shutdown`，或啟用 ErrDisable Recovery（先處理根本原因）。A 忽略根因；C、D 與 BPDU Guard 無關。
答錯補救：請玩家重述「PortFast 範圍 = access port；BPDU Guard default 範圍 = PortFast 埠」。
<!-- /AI-ONLY -->

## 來源

- Cisco, Spanning Tree PortFast BPDU Guard Enhancement（PortFast／BPDU Guard 行為、警告訊息、全域 default 範圍）— https://www.cisco.com/c/en/us/support/docs/lan-switching/spanning-tree-protocol/10586-65.html
- Cisco, Errdisable Port State Recovery on Cisco IOS Platforms（預設關閉、`errdisable recovery cause`、`show errdisable recovery`）— https://www.cisco.com/c/en/us/support/docs/lan-switching/spanning-tree-protocol/69980-errdisable-recovery.html
- Cisco Catalyst 4500 Configuration Guide（IOS 15.2(4)E 起 `portfast` 自動存成 `portfast edge`）— https://manualslib.com/manual/1282700/Cisco-Catalyst-4500-Series.html?page=777
- 預設間隔 300 秒：Cisco Community 與 Catalyst 4500 參考頁（非逐字官方頁）— https://community.cisco.com/t5/networking-documents/recovering-from-errdisabled-port-due-to-misconfiguration/ta-p/3122272
- 考綱 2.5.c（PortFast）、2.5.d（BPDU Guard 等）：CCNA 200-301 Official Cert Guide 章節 — https://www.oreilly.com/library/view/ccna-200-301-official/9780138229856/ch10.xhtml
- 未能逐條查證：介面層級 PortFast 收到 BPDU 的確切行為、`show spanning-tree interface detail` 與 `show errdisable recovery` 的逐字排版、PT 是否支援 `portfast edge`。
