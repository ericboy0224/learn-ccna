---
id: ch06-c01
type: calc
xp: 30
topics: [stp, root-bridge, bridge-id, bridge-priority, extended-system-id, root-primary, per-vlan]
---

# 挑戰 1：市長選舉（Root Bridge Election）

## 任務

封包城三角形機房的三台交換器同時開機，每一台都宣稱自己是市長。Rooty 把幾張「選票」丟到桌上：每張列出各交換器的 priority 設定與 MAC 位址。

「沒有投票，」Rooty 說，「只有比大小。算出誰是 Root Bridge、它在 `show spanning-tree` 上會顯示什麼 priority。算錯，整個城市的路障就擺錯邊。」

*Task: For each scenario, determine which switch is elected root bridge, what priority value `show spanning-tree vlan N` displays for it, and (when asked) which switch becomes root if the current root fails.*

## 拓樸

沒有設備，純計算。每題是一張「選票」：同一個 VLAN 裡的 3～4 台交換器，各自有一個 priority 設定（沒寫就是預設 32768）與一個 MAC 位址。每回合抽 5 題，答對 4 題以上過關。

## 驗收條件

- 玩家每題要給出：(1) **root bridge 是哪一台**；(2) 該台在 `show spanning-tree` 上顯示的 **Priority**（= 設定值 + VLAN ID）；(3) 題目要求時，**root 掛掉後的新 root**。
- 玩家要說出判斷依據：先比 **bridge priority（含 extended system ID）**，平手才比 **MAC address**，**小的贏**；MAC 要用十六進位逐位比。
- 回合通過：5 題至少 4 題全對。玩家可要求「無限題庫」，難度逐步提高（見產生規則）。

English check: *The lowest bridge priority wins; if priorities tie, the lowest MAC address wins. The displayed priority is the configured value plus the VLAN ID.*

## 題目產生規則（給主持人）

1. 選一個 VLAN ID（難度 1 用 VLAN 1；難度 2 用 10／20／30；難度 3 用 99、100 等較大的編號）。
2. 選 3 台（難度 3 為 4 台）交換器。每台的 priority 從 `{4096, 8192, 24576, 28672, 32768}` 抽（32768 的機率加倍，因為那是預設）。priority 必須是 **4096 的倍數**（0–61440）；想考陷阱時，可讓一台「輸入 30000 被 IOS 拒絕」，它就還是 32768。
3. MAC 位址隨機，格式 `xxxx.xxxx.xxxx`。難度 2 以上，至少讓兩台的 priority 相同，使答案要靠 MAC 決定；難度 3 讓兩個 MAC 只差在最後幾位，並含 A–F 字母（例如 `...E3.FFFF` 與 `...E4.0000`）。
4. 答案：顯示 priority = 設定值 + VLAN ID；root = (priority + VLAN, MAC) 排序的第一名；runner-up = 第二名。
5. 出題前一定用小程式驗算（把 MAC 轉成整數比較）；不要憑「看起來比較小」。若要考 `root primary`，只在**其他交換器都是預設 priority**時使用（此時 macro 會設成 24576）；「已有更低 priority 時 macro 如何再往下調」的細節，lesson 05 標註以官方文件為準，不要出成必考題。

## 提示

**L1（方向）**：BID 由兩段組成，先比哪一段？比的時候是小的贏還是大的贏？

**L2（具體）**：先把每台的「設定 priority + VLAN ID」算出來（這就是 `show` 上看到的數字），挑出最小的；如果有並列，再比 MAC。MAC 要從左邊第一位開始，逐位用十六進位比（0–9 小於 A–F）。

**L3（近乎答案）**：把候選交換器的 MAC 對齊寫成兩列，找出**第一個不同的位置**，那一位較小的就是 root。例如題 1 的前面兩段 `00A0.C5` 都相同，要比的是下一位：`E3` 與 `E4`。

## AI-ONLY

<!-- AI-ONLY -->
以下範例題的 Bridge ID 比較與顯示 priority 全部已用 `python3 -I` 腳本驗算（把 MAC 轉成整數比較，priority 加 VLAN ID）；驗算腳本未放入專案。

### 題 1：十六進位陷阱（VLAN 1，全部預設）

| Switch | Priority 設定 | MAC |
|---|---|---|
| SW1 | 預設 32768 | 00A0.C5E4.0001 |
| SW2 | 預設 32768 | 00A0.C5E3.FFFF |
| SW3 | 預設 32768 | 00A0.C5E4.0000 |

**答案**：Root = **SW2**，顯示 Priority **32769**；SW2 的 MAC 在第三段 `E3` < `E4`，後面的 `FFFF` 再大也沒用（左邊先分出勝負）。runner-up = SW3（`E4.0000` < `E4.0001`）。

### 題 2：priority 比 MAC 優先（VLAN 10）

| Switch | 設定 | MAC |
|---|---|---|
| SW1 | 預設 | 0019.E8A1.0001 |
| SW2 | `spanning-tree vlan 10 priority 24576` | 0019.E8A1.00F0 |
| SW3 | `spanning-tree vlan 10 priority 28672` | 0019.E8A1.0002 |

**答案**：Root = **SW2**，顯示 Priority **24586**（24576 + 10）。SW1 顯示 32778、SW3 顯示 28682。SW1 的 MAC 最小，但 priority 先比，輸。runner-up = SW3（28682）。

### 題 3：每個 VLAN 各自選（SW1／SW2 執行了 root primary／secondary）

SW1：`spanning-tree vlan 20 root primary`；SW2：`spanning-tree vlan 20 root secondary`；SW3 沒有任何設定。MAC：SW1 0050.56AA.0300、SW2 0050.56AA.0200、SW3 0050.56AA.0100。（macro 在其他交換器皆為預設時分別設成 24576 與 28672。）

| 問題 | 答案 |
|---|---|
| (a) VLAN 20 的 root 與顯示 priority | **SW1，24596**（24576 + 20）。SW2 顯示 28692、SW3 顯示 32788 |
| (b) SW1 掛掉後 VLAN 20 的 root | **SW2**（28692）— 這就是 secondary 的用途 |
| (c) VLAN 30（沒人設定）的 root | **SW3**，顯示 32798（32768 + 30）。全預設，MAC 最小的 0050.56AA.0100 勝 |

重點：PVST+ 是 per-VLAN，VLAN 20 的設定不影響 VLAN 30。

### 題 4：被拒絕的 priority（VLAN 1）

三台 MAC 分別是 SW1 0C12.3456.0001、SW2 0C12.3456.0002、SW3 0C12.3456.0003。工程師在 SW3 輸入 `spanning-tree vlan 1 priority 30000`（以為這樣 SW3 會變 root）。

**答案**：30000 不是 4096 的倍數（30000 ÷ 4096 ≈ 7.32），IOS 拒絕（`% Bridge Priority must be in increments of 4096.`，排版以實機為準），SW3 仍是預設 32768。三台 priority 都是 32769，比 MAC：Root = **SW1**。

### 題 5：兩個 VLAN 做負載平衡

MAC：SW1 0000.0C11.1111、SW2 0000.0C22.2222、SW3 0000.0C33.3333。SW1：`vlan 10 root primary`、`vlan 20 root secondary`；SW2：`vlan 20 root primary`、`vlan 10 root secondary`；SW3 預設。

| VLAN | SW1 顯示 | SW2 顯示 | SW3 顯示 | Root |
|---|---|---|---|---|
| 10 | 24586 | 28682 | 32778 | **SW1** |
| 20 | 28692 | 24596 | 32788 | **SW2** |

### 題 6：root 關機之後（VLAN 1，priority 平手）

| Switch | 設定 | MAC |
|---|---|---|
| SW1 | `priority 4096` | 00D0.9712.AAAA |
| SW2 | `priority 8192` | 00D0.9712.0BBB |
| SW3 | `priority 8192` | 00D0.9712.0BBA |
| SW4 | 預設 | 0000.0000.0001 |

**答案**：關機前 Root = **SW1**（4097）。SW1 關機後，SW2、SW3 都是 8193，比 MAC：`0BBA` < `0BBB` → 新 Root = **SW3**。SW4 的 MAC 最小，但 priority 32769 最大，不會當選。

### 常見錯誤

| 玩家的錯誤 | 錯在哪裡 | 引導 |
|---|---|---|
| 只看 MAC，忽略 priority（題 2） | 先比 priority | 「BID 的第一段是什麼？」 |
| 顯示值寫 24576 而不是 24586（題 2） | 忘了加 VLAN ID（extended system ID） | 「`sys-id-ext` 是什麼？」 |
| 認為大的贏 | 選舉是**小的贏** | 回到比喻：抽籤選班長，數字小的贏 |
| 題 1 認為 SW1 或 SW3 的 MAC「看起來比較小」，或因為 `FFFF` 很大就說 SW2 輸 | 要從左邊第一個不同的位置比，左邊一旦分出勝負就結束，右邊的 `FFFF` 不重要 | 把三個 MAC 對齊寫成三列 |
| 題 4 認為 30000 生效 | priority 必須是 4096 的倍數 | 「合法值有哪些？」 |
| 題 3(c) 認為 VLAN 30 也是 SW1 | per-VLAN | 「PVST+ 是幾個 instance？」 |

**評分**：5 題至少 4 題全對過關，給 30 XP；全對時 Rooty 只會說一句「還行。」。答錯先問「你是怎麼想的？」，第二次仍錯才說明，並記入 `weak_topics`（`root-election`）。
<!-- /AI-ONLY -->
