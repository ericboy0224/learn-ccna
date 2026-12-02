# 第 5 章速查表：VLAN 住宅區

> 考綱重心：2.1 VLAN、2.2 trunk／802.1Q／native VLAN、2.3 CDP／LLDP、inter-VLAN routing（router-on-a-stick、SVI）。DTP／VTP 不在 v1.1 考綱明列範圍，只列背景。

## 核心觀念

- **VLAN = 一個 broadcast domain**，以**介面**為單位設定；不同 VLAN 要互通一定要經過 **Layer 3 設備**。
- 預設 VLAN 1；預設還存在 1002–1005 → 新交換器建 10、20、30 後 `show vlan brief` 有 **8** 個。
- Normal range **1–1005**；extended **1006–4094**；可用 VLAN ID **1–4094**（0、4095 保留）。
- `switchport access vlan N` 對不存在的 VLAN → **自動建立**；建立 SVI **不會**自動建 VLAN。

## 802.1Q tag（4 bytes，插在 Source MAC 與 Type/Length 之間）

| 欄位 | 大小 | 內容 |
|---|---|---|
| TPID | 16 bits | 固定 `0x8100` |
| PCP | 3 bits | CoS 優先權 |
| DEI | 1 bit | 壅塞時可丟棄 |
| **VID** | **12 bits** | **VLAN ID** |

- **native VLAN**：預設 VLAN 1，逐埠設定，**untagged**；兩端必須一致，不一致 → trunk 仍 up 但 frame 進錯 VLAN。
- ISL：Cisco 私有、舊；802.1Q：IEEE 標準。PT／真實 2960 沒有 `switchport trunk encapsulation`。

## 指令清單

| 目的 | 指令 |
|---|---|
| 建 VLAN／命名 | `vlan 10` → `name ENGINEERING` |
| access 埠 | `switchport mode access` → `switchport access vlan 10` |
| trunk 埠 | `switchport mode trunk` |
| 允許清單 | `switchport trunk allowed vlan 10,20,30`（取代）／`add 40`／`remove 20`／`all`／`except` |
| native VLAN | `switchport trunk native vlan 999` |
| ROAS 子介面 | `interface g0/0.10` → `encapsulation dot1Q 10` → `ip address ...`（先 encapsulation） |
| 路由器 native | `encapsulation dot1Q 10 native`，或把 IP 設在實體介面 |
| L3 switch | `ip routing`；`interface vlan 10` + `ip address` + `no shutdown`；實體埠 `no switchport` |
| CDP | `cdp run`（預設開）／`no cdp run`；介面 `no cdp enable` |
| LLDP | `lldp run`；介面 `lldp transmit`／`lldp receive` |

## 驗證指令

| 指令 | 看什麼 |
|---|---|
| `show vlan brief` | VLAN 與 access 埠（**trunk 埠不列**） |
| `show interfaces trunk` | Mode、Encap、Native vlan、allowed、**allowed and active** |
| `show interfaces fa0/1 switchport` | Administrative／Operational Mode、access VLAN |
| `show ip interface brief` | 子介面／SVI 的 IP 與 up/up |
| `show cdp neighbors [detail]` | 鄰居（**detail 才有 IP 與版本**） |
| `show lldp neighbors [detail]` | LLDP 鄰居 |
| `show interfaces status` | `Vlan` 欄：VLAN 號／`trunk`／`routed` |

## 三種 inter-VLAN routing 比較

| 方法 | 優點 | 缺點 |
|---|---|---|
| 每 VLAN 一條實體線 | 簡單 | 吃光埠 |
| Router-on-a-stick | 省埠、一條 trunk | 所有流量擠一條線 |
| L3 switch + SVI | 快、適合大型網路 | 要 L3 交換器、`ip routing` |

## CDP vs LLDP

| | CDP | LLDP |
|---|---|---|
| 標準 | Cisco 私有 | IEEE 802.1AB |
| IOS 預設 | **開** | **關** |
| 間隔／hold | **60 s／180 s** | **30 s／120 s** |
| 介面指令 | `cdp enable`（收送一起） | `lldp transmit`／`lldp receive`（分開） |
| 交換器代碼 | S | **B（Bridge）** |
| 看得到 VTP domain | 可以 | 不行 |

兩者：Layer 2、只認識**直接相連**鄰居、不轉發。`show cdp neighbors` 的 **Local Intrfce = 我這邊，Port ID = 對方那邊**；沒有 IP，要 `detail`。（30／120 與 MAC 位址以官方文件為準。）

## 易混淆

- `allowed vlan 20`（無 add）= **取代**；`add 20` = 加。
- `allowed` 有、`allowed and active` 沒有 → 本機沒建該 VLAN。
- `encapsulation dot1Q` 後面是 **VLAN ID**，不是子介面編號。
- 路由器實體介面預設 shutdown → 子介面全 `administratively down`。
- SVI down/down：VLAN 不存在、VLAN 沒 up 的埠、VLAN shutdown、SVI 沒 `no shutdown`。
- `switchport mode trunk` **不會**停 DTP；要再 `switchport nonegotiate`（背景）。

## 背景：DTP／VTP（非 v1.1 考綱明列）

DTP 結果：auto+auto = access；desirable+auto = trunk；任一端 access = 不 trunk。VTP：revision 大者勝，client 不能建 VLAN，重設 revision 改 domain 或切 transparent。

## 考前 10 秒檢查

1. 數 VLAN：1 + 1002–1005 + 自建（8 個起跳）。
2. trunk 題：Native vlan 兩端一樣？allowed 清單有沒有該 VLAN？**allowed and active** 有沒有？
3. ROAS：實體 `no shutdown`？每個子介面 `encapsulation dot1Q <VLAN-ID>`＋IP？交換器端是 trunk？
4. L3 switch：`ip routing`？SVI 的 VLAN 存在、有 up 埠、`no shutdown`？
5. CDP 輸出：Local = 我，Port ID = 對方；IP 要 `detail`。
6. 選兩個題：兩個都對才算對。
