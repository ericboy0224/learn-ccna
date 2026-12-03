---
id: ch10-c03
type: cli-sim
xp: 30
topics: [NAT, static-nat, dynamic-nat, pat, overload, troubleshooting]
---

# 挑戰 03：IP 發不出去：Static + Dynamic + PAT 整合戰

╔═ 第 10 章 · IP 服務中心 ═╗

## 任務

**English task:** Configure NAT inside/outside interfaces on R1, static NAT for the internal Web server (`192.168.10.10` ↔ `203.0.113.3`), dynamic NAT with an address pool for Managers (`192.168.20.0/24`), and interface-based PAT (`overload`) for Staff (`192.168.30.0/24`), then resolve a pool exhaustion incident when a third manager comes online.

Rooty 把一張便條紙拍在你桌上：

> 「ISP 只給了我們一小塊公開位址 `203.0.113.0/28`。三組人要用：
> 1. **Web 伺服器**要讓外面的人連得進來，所以要『固定門牌』。
> 2. **經理群**（兩位，用 `192.168.20.0/24`）每人要有自己的公開 IP 出去，位址我預留了兩個。
> 3. **一般員工**（`192.168.30.0/24`）全部擠一個 IP 就好，用路由器外網介面那個。
>
> 設好以後，我會叫第三位經理上線，看看你的設計撐不撐得住。」

你的工具：路由器 **R1**（你扮演它的 console）。AI 當 Rooty 兼所有 PC 與 ISP。

## 拓樸

```
 [WEB 192.168.10.10]───(SERVERS 192.168.10.0/24)── Gi0/1 ─┐
 [MGR-PC1 .21 / MGR-PC2 .22 / MGR-PC3 .23]                │
        (MANAGERS 192.168.20.0/24)──────────────── Gi0/2 ─┤  R1  ── Gi0/0 ──[ISP]──[INET-SRV]
 [STF-PC1 .31 / STF-PC2 .32]                               │ 203.0.113.2/28  .1     198.51.100.80
        (STAFF 192.168.30.0/24)─────────────────── Gi0/3 ─┘
```

**R1 初始設定（已完成，玩家只看得到，不必重設）：**

| 介面 | IP | 說明 |
|---|---|---|
| Gi0/0 | 203.0.113.2/28 | 接 ISP（`203.0.113.1`），公開側 |
| Gi0/1 | 192.168.10.1/24 | 伺服器網段 |
| Gi0/2 | 192.168.20.1/24 | 經理網段 |
| Gi0/3 | 192.168.30.1/24 | 員工網段 |

- 已設 `ip route 0.0.0.0 0.0.0.0 203.0.113.1`，所有介面都 `no shutdown`。
- **完全沒有 NAT 設定**；`show ip nat translations` 是空的。
- 公開位址規劃（`203.0.113.0/28`，可用 `.1`–`.14`）：`.1` ISP、`.2` R1 外網介面、**`.3` 給 Web（static）**、**`.4`–`.5` 給經理（pool）**，其餘保留。

## 驗收條件

**English check:** Verify inside/outside interfaces, active translations, and pool exhaustion recovery using `show ip nat statistics`, `show ip nat translations`, `show access-lists`, and end-to-end `ping` tests.

用 show 指令證明，不要口頭宣稱：

1. **方向正確**：`show ip nat statistics` 顯示 `Outside interfaces: GigabitEthernet0/0`，`Inside interfaces:` 包含 Gi0/1、Gi0/2、Gi0/3。
2. **Static NAT**：`show ip nat translations` 有 `--- 203.0.113.3  192.168.10.10`；INET-SRV 能 ping 通 `203.0.113.3`。
3. **Dynamic NAT**：MGR-PC1、MGR-PC2 ping `198.51.100.80` 成功，translations 表中看到它們分別對應到 `203.0.113.4`、`203.0.113.5`。
4. **PAT**：STF-PC1、STF-PC2 ping `198.51.100.80` 成功，兩者 inside global 都是 `203.0.113.2`（port 不同）。
5. **事故處理**：MGR-PC3 上線後同樣能出去（解決 pool 用光），而且 MGR-PC1、PC2 不受影響。

## 提示

**L1（方向）**
- 想想 NAT 路由器怎麼知道「哪邊是內、哪邊是外」？每個介面都要被標記嗎？
- 動態 NAT 的 ACL 是用來「過濾」還是用來「點名」？它要不要套到介面？
- MGR-PC3 上不了網時，想想 pool 有幾個位址、同時有幾位經理。

**L2（指令）**
- 方向標記：`ip nat inside`、`ip nat outside`（在介面模式下）。
- ACL 要用 **wildcard mask**；pool 指令是 `ip nat pool 名稱 起 訖 netmask/prefix-length`。
- 綁定指令：`ip nat inside source static ...`、`... list <ACL> pool <名稱>`、`... list <ACL> interface <介面> overload`。
- 檢查：`show ip nat translations`、`show ip nat statistics`、`show access-lists`、`show run | include nat`。

**L3（近乎答案）**
- Static：`ip nat inside source static 192.168.10.10 203.0.113.3`
- Dynamic：先 `access-list 20 permit 192.168.20.0 0.0.0.255` 與 `ip nat pool EXEC-POOL 203.0.113.4 203.0.113.5 prefix-length 28`，再把兩者綁起來（最後一步自己想）。
- PAT：`ip nat inside source list 30 interface g0/0 ...`（少一個關鍵字，想想是哪個）。
- 事故：pool 只有 2 個位址卻有 3 位經理：兩種解法，自己選一個。

## AI-ONLY

<!-- AI-ONLY -->

### 流程（AI 當 console 與所有主機）

1. 玩家一進來，顯示 `R1>`。要遵守模式切換（`enable` → `configure terminal`）。
2. 玩家可分階段做：先 static、再 dynamic、再 PAT；每階段玩家說「測試」時，AI 模擬主機動作並呈現結果。
3. 三階段都通過後，Rooty 說：「第三位經理上線了。」（MGR-PC3 `ping 198.51.100.80`），進入事故階段。
4. 事故階段通過後 Rooty 才給 **「還行。」**。

### 標準答案（完整參考設定）

```
R1(config)# interface g0/0
R1(config-if)# ip nat outside
R1(config-if)# interface g0/1
R1(config-if)# ip nat inside
R1(config-if)# interface g0/2
R1(config-if)# ip nat inside
R1(config-if)# interface g0/3
R1(config-if)# ip nat inside
R1(config-if)# exit
R1(config)# ip nat inside source static 192.168.10.10 203.0.113.3
R1(config)# access-list 20 permit 192.168.20.0 0.0.0.255
R1(config)# ip nat pool EXEC-POOL 203.0.113.4 203.0.113.5 prefix-length 28
R1(config)# ip nat inside source list 20 pool EXEC-POOL
R1(config)# access-list 30 permit 192.168.30.0 0.0.0.255
R1(config)# ip nat inside source list 30 interface GigabitEthernet0/0 overload
```

**事故（pool 用光）的兩種合格修法：**

- **修法 A（簡單）**：`ip nat inside source list 20 pool EXEC-POOL overload`（把經理也改成 PAT；若經理 PC 仍有使用中的翻譯，IOS 會提示 `Dynamic mapping in use`，要先 `clear ip nat translation *` 再改）。
- **修法 B（擴充 pool）**：先 `no ip nat inside source list 20 pool EXEC-POOL`，`clear ip nat translation *`，`no ip nat pool EXEC-POOL`，再 `ip nat pool EXEC-POOL 203.0.113.4 203.0.113.9 prefix-length 28`，最後重新綁定。新 pool **不可**包含 `.2`（R1）、`.3`（static）、`.1`（ISP）、`.0`、`.15`。
- 在 pool 仍被綁定、仍有對應時直接重新定義 pool，真實 IOS 會拒絕（提示 pool 正在使用，需先移除綁定）。AI 照此回應即可，不要編造精確字串，簡短回「pool 正在使用，不能重新定義」之類的訊息（精確字串依 IOS 版本，未驗證）。

### 各階段輸出（AI 呈現用）

**Static NAT 完成後，INET-SRV `ping 203.0.113.3`：** 成功（5/5）。`show ip nat translations`：

```
R1# show ip nat translations
Pro Inside global      Inside local       Outside local      Outside global
--- 203.0.113.3        192.168.10.10      ---                ---
icmp 203.0.113.3:1     192.168.10.10:1    198.51.100.80:1    198.51.100.80:1
```

**全部完成並測試後（兩位經理、兩位員工都出去過）：**

```
R1# show ip nat translations
Pro Inside global      Inside local       Outside local      Outside global
--- 203.0.113.3        192.168.10.10      ---                ---
--- 203.0.113.4        192.168.20.21      ---                ---
icmp 203.0.113.4:1     192.168.20.21:1    198.51.100.80:1    198.51.100.80:1
--- 203.0.113.5        192.168.20.22      ---                ---
icmp 203.0.113.5:1     192.168.20.22:1    198.51.100.80:1    198.51.100.80:1
icmp 203.0.113.2:1     192.168.30.31:1    198.51.100.80:1    198.51.100.80:1
icmp 203.0.113.2:1024  192.168.30.32:1    198.51.100.80:1    198.51.100.80:1

R1# show ip nat statistics
Total active translations: 8 (1 static, 7 dynamic; 5 extended)
Outside interfaces:
  GigabitEthernet0/0
Inside interfaces:
  GigabitEthernet0/1, GigabitEthernet0/2, GigabitEthernet0/3
Dynamic mappings:
-- Inside Source
[Id: 1] access-list 20 pool EXEC-POOL refcount 4
 pool EXEC-POOL: netmask 255.255.255.240
        start 203.0.113.4 end 203.0.113.5
        type generic, total addresses 2, allocated 2 (100%), misses 0
[Id: 2] access-list 30 interface GigabitEthernet0/0 refcount 2
```

（統計數字僅示意：AI 只要在同一場挑戰中前後一致即可；驗收看「哪些條目、哪些介面」，不看總數。）

`show access-lists`（ACL 計數會隨命中增加，數字隨意但要一致）：

```
Standard IP access list 20
    10 permit 192.168.20.0, wildcard bits 0.0.0.255 (6 matches)
Standard IP access list 30
    10 permit 192.168.30.0, wildcard bits 0.0.0.255 (10 matches)
```

**事故（修法前），MGR-PC3 `ping 198.51.100.80`：** 全部逾時（`.....`，Success rate 0 percent）。`show ip nat statistics` 的 pool 行變成：

```
 pool EXEC-POOL: netmask 255.255.255.240
        start 203.0.113.4 end 203.0.113.5
        type generic, total addresses 2, allocated 2 (100%), misses 3
```

`misses` 增加，表示有人拿不到位址（封包被丟棄）。MGR-PC1、PC2 仍然能通，PC3 不通：這就是 **pool exhaustion**。

**修法 A 之後：** PC3 通；translations 出現例如 `icmp 203.0.113.4:1024  192.168.20.23:1 ...`（overload 靠 port 區分，簡單 `---` 條目不再出現）。

### 常見錯誤與對應現象（玩家犯這些錯時，AI 要如實呈現）

| 玩家的錯誤 | 現象 / 錯誤輸出 |
|---|---|
| 漏了某介面的 `ip nat inside`（如 Gi0/3） | 該網段主機 ping 逾時；`show ip nat statistics` 的 Inside interfaces 少一個；translations 沒有該網段條目 |
| 方向設反（Gi0/0 `inside`、Gi0/1 `outside`） | 全部 ping 逾時；statistics 的 Outside/Inside 清單剛好顛倒；INET-SRV 也連不到 `203.0.113.3` |
| ACL 用 subnet mask：`access-list 20 permit 192.168.20.0 255.255.255.0` | IOS 接受（當成 wildcard），但 wildcard `255.255.255.0`（前 24 bit 全為 1、後 8 bit 全為 0）代表**忽略前三個位元組、只強制最後一個位元組必須為 `.0`**，因此像 `.21`/`.22`/`.23` 等主機位址完全無法比對到。ACL 命中 0 次、經理不通；`show access-lists` 顯示 `wildcard bits 255.255.255.0 (0 matches)` |
| ACL 打錯網段（如 `192.168.3.0 0.0.0.255`） | `show access-lists 30` 命中 0 次，員工不通，translations 沒有條目 |
| 員工 PAT 漏了 `overload` | IOS 接受，視為一對一動態翻譯，只有 `203.0.113.2` 一個位址：STF-PC1 通、STF-PC2 逾時（`misses` 增加） |
| pool 起訖不在同一個 `prefix-length` 子網內 | 指令被拒絕，錯誤訊息類似 `% Start and end addresses on different subnets`（精確字串依 IOS 版本，未驗證） |
| pool 包含 `203.0.113.2` 或 `.3` | IOS 不會替玩家檢查，但會與 R1 自己的 IP、static 對應衝突；AI 請讓經理 PC 偶發失敗，並在 Rooty 的 L2 提示指出「pool 與已被占用的位址重疊」 |
| 只打 `ip nat inside source list 20`（沒寫 pool/interface） | `% Incomplete command.` |
| 把 ACL 套到介面（`ip access-group 20 in`） | 不報錯，但 Rooty 要問：「你是要過濾，還是要點名？」（標準 ACL 套在入口，其他來源 IP 被擋，會造成別的主機不通；按真實 ACL 行為模擬：未列在 permit 的來源被 implicit deny） |
| 沒按 `exit` 就在介面模式直接打全域指令 | 真實 IOS 許多全域指令可在子模式下直接執行；`access-list` 與 `ip nat ...` 皆可，AI 接受 |

### 排錯變體（玩家重玩或要求「排錯模式」時使用）

R1 開機時已有一份「前任值班員」留下的設定，內含以下故障（玩家要用 show 指令找出並修復）：

1. **F1**：Gi0/3 沒有 `ip nat inside`。
2. **F2**：`access-list 30 permit 192.168.3.0 0.0.0.255`（網段打錯，漏了一個 0）。
3. **F3**：員工 PAT 寫成 `ip nat inside source list 30 interface GigabitEthernet0/0`（漏 `overload`）。
4. **F4**：經理 pool 只有 `203.0.113.4`–`203.0.113.5`，三位經理上線時第三位失敗（pool exhaustion）。
5. **F5（進階）**：Static NAT 打成 `ip nat inside source static 192.168.10.100 203.0.113.3`（IP 差一位，`.100` 不是 WEB）。INET-SRV ping `203.0.113.3` 逾時，translations 沒有 `192.168.10.10` 的條目。

AI 不要主動揭露，玩家 ping、show 時再如實呈現故障現象。全部修好才過關。

### 評分

- 一次過（無提示、錯誤不超過 2 次）：+30 XP。
- 用 L3：XP 減半，並把 `NAT` 或 `pool-exhaustion` 加進 `weak_topics`。
- 對得好的地方要具體稱讚，例如：「你知道 ACL 在 NAT 只是點名不是過濾，還行。」

<!-- /AI-ONLY -->
