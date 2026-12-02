# 第 6 章速查表：迴圈迷宮（STP／Rapid PVST+／EtherChannel）

> 考綱重心：2.5 Rapid PVST+（root port／root bridge、port states、PortFast、root guard／loop guard／BPDU filter／BPDU guard）、2.4 EtherChannel（LACP）。

## 1. 為什麼要 STP
- Ethernet frame **沒有 TTL** → Layer 2 loop 會永遠繞 → **broadcast storm**、**MAC flapping**。
- STP（802.1D）封鎖冗餘埠；blocking 埠**不轉送、不學 MAC，但仍收 BPDU**。

## 2. 選舉與角色（PVST+ 是 per-VLAN）

| 步驟 | 規則（都是**小的贏**） |
|---|---|
| Root bridge | 最小 **Bridge ID** = priority（含 VLAN ID）→ 再比 MAC |
| Root port（非 root 才有，1 個） | 最低 root path cost → **鄰居** Bridge ID → **鄰居** Port ID |
| Designated port（每條線 1 個） | 該端 root path cost → Bridge ID → Port ID |
| 其餘 | Non-designated：**Altn／BLK**（RSTP：Alternate／Backup，discarding） |

- 預設 priority **32768**；只能 **4096 的倍數**（0–61440）；顯示值 = priority + VLAN ID（VLAN 10、24576 → **24586**）。
- Root path cost 在**收到 BPDU 的埠**加上去；root bridge 沒有 root port；root port 的對端一定是 designated。
- Cost（short）：**10M = 100、100M = 19、1G = 4、10G = 2**。Long：2,000,000／200,000／20,000／2,000（`spanning-tree pathcost method long`，預設依平台）。
- Port ID = priority 128 + 編號（`128.n`）；cost 最低 ≠ 跳數最少；hub 不加 cost。

## 3. 狀態與計時器

| 802.1D 狀態 | 收 BPDU | 學 MAC | 轉送資料 | 備註 |
|---|---|---|---|---|
| Blocking | 是 | 否 | 否 | 穩定 |
| Listening | 是 | 否 | 否 | 15 s |
| Learning | 是 | **是** | 否 | 15 s |
| Forwarding | 是 | 是 | 是 | 穩定 |

- Timer 預設：**hello 2／forward delay 15／max age 20**（以 **root** 的值為準，寫在 BPDU 裡）。
- 新接上的埠（無 PortFast）：15 + 15 = **30 s**；間接失效最壞：20 + 15 + 15 = **50 s**。
- RSTP：**Discarding／Learning／Forwarding** 三態；角色 **Root／Designated／Alternate／Backup**；漏 **3 個 hello = 6 s** 判定失聯；所有交換器都送 BPDU；BPDU version STP 0／RSTP 2。

## 4. STP 版本

| 版本 | 標準 | 每 VLAN 一個 instance |
|---|---|---|
| STP 802.1D | IEEE | 否 |
| PVST+ | Cisco | 是 |
| RSTP 802.1w | IEEE | 否 |
| **Rapid PVST+** | Cisco | **是**（考綱版本） |
| MSTP 802.1s | IEEE | 分組（CCNA 只需概念） |

RSTP 內建：**PortFast、UplinkFast、BackboneFast**；**不**內建 Root Guard、BPDU Guard、Loop Guard。

## 5. STP 工具箱

| 功能 | 指令 | 觸發 | 結果／恢復 |
|---|---|---|---|
| PortFast | `spanning-tree portfast`（介面，access）／`portfast default`（全域，**所有 access 埠**）／`portfast trunk`（介面） | — | 跳過 Listening／Learning |
| BPDU Guard | `spanning-tree bpduguard enable`／全域 `portfast bpduguard default`（**所有 PortFast 埠**） | 收到 BPDU | **err-disabled**；`shutdown`／`no shutdown` 或 `errdisable recovery cause bpduguard`（預設關閉，啟用後預設 300 s） |
| BPDU Filter | `spanning-tree bpdufilter enable`（介面）／`portfast bpdufilter default`（全域） | — | 介面版不送也不收 → 等於關 STP，慎用 |
| Root Guard | `spanning-tree guard root`（無全域） | superior BPDU | root-inconsistent，**自動恢復** |
| Loop Guard | `spanning-tree guard loop`／`loopguard default` | BPDU 消失 | loop-inconsistent，**自動恢復**；與 Root Guard 不能同埠 |

## 6. 設定與驗證指令

| 目的 | 指令 |
|---|---|
| 模式 | `spanning-tree mode pvst｜rapid-pvst｜mst`（全域；`show spanning-tree` 的 `protocol ieee`＝PVST+、`rstp`＝Rapid PVST+） |
| Root | `spanning-tree vlan N root primary`（24576）／`root secondary`（28672）／`priority X` |
| 調整 | `spanning-tree vlan N cost X`／`port-priority X` |
| 驗證 | `show spanning-tree [vlan N]`、`show spanning-tree summary`、`show spanning-tree interface X detail`、`show errdisable recovery` |

## 7. 連線類型（Rapid PVST+）
- **Edge** = PortFast（沒有 `link-type edge` 指令）；**Point-to-point** = full-duplex；**Shared** = half-duplex（hub）。`P2p Edge` 可同時成立。
- **Alternate** = superior BPDU 來自**別台**；**Backup** = 來自**同一台**（只在 hub 情境）。

## 8. EtherChannel

| 協定 | 標準 | 模式 |
|---|---|---|
| **LACP** | IEEE 802.3ad → 802.1AX | `active`／`passive` |
| PAgP | Cisco 專有 | `desirable`／`auto` |
| 靜態 | — | `on` |

- **成功配對**：active–active、active–passive、desirable–desirable、desirable–auto、**on–on**（共 7 格）。**失敗**：passive–passive、auto–auto、LACP 對 PAgP、`on` 對其他。
- 成員一致：speed、duplex、switchport mode、native／allowed VLAN。channel-group 編號只在本機有意義。
- 設定：`interface range … ` → `channel-group 1 mode active`；trunk／allowed VLAN 在 `interface port-channel 1`。
- 負載平衡：per-flow 雜湊（`port-channel load-balance src-dst-ip`），不是 per-packet。
- `show etherchannel summary`：**SU** 正常、**SD** 出事；**P** bundled、**I** stand-alone、**s** suspended、**H** hot-standby（LACP）、**D** down；**RU** = Layer 3。
- LACP 最多 16 條成員、8 條 active（以平台文件為準，次要來源）。

## 易混淆
- Root port tiebreaker 比**對面**的 Bridge ID／Port ID，不是自己的。
- `portfast default` → access 埠；`bpduguard default` → **PortFast 埠**。
- BPDU Guard 要手動／recovery；Root Guard、Loop Guard **自動**恢復。
- 15 秒是**每個**過渡狀態；50 = 20 + 15 + 15；30 = 15 + 15。
- `Po1(SU)` 的 S = Layer 2，不是 switch。

## 考前 10 秒檢查
1. BID：priority（+ VLAN）→ MAC，小的贏。 2. cost 表 100／19／4／2。 3. 2／15／20、30、50、6。 4. 兩端 EtherChannel mode 配得起來嗎？ 5. 接 PC 的埠有 PortFast + BPDU Guard 嗎？
