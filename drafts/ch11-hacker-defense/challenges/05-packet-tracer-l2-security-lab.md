---
id: ch11-c05
title: 在 Packet Tracer 打造 L2 堡壘
type: pt-lab
xp: 40
topics: [port-security, sticky, dhcp-snooping, dai, err-disabled, packet-tracer]
---

# 挑戰 05：在 Packet Tracer 打造 L2 堡壘（Port Security + DHCP Snooping，DAI 為選做）

## 目標

Rooty 指著新進部門的接入交換器：「講再多原理，不如親手把三把鎖一起裝上去。在 Packet Tracer 用一台 2911 當 DHCP 伺服器兼閘道，一台 2960 當接入交換器，同時啟用 **Port Security**、**DHCP Snooping**，並在你的 PT 版本支援時加上 **Dynamic ARP Inspection（DAI）**，最後實測拔換電腦觸發 err-disabled 再救回來。」

English task: *Build a VLAN 10 LAN in Packet Tracer using a 2911 router (DHCP server and gateway), a 2960 switch, and three PCs (PC1, PC2, and Rogue-PC). Configure Port Security (max 1, sticky, shutdown), DHCP Snooping (VLAN 10, uplink trust, untrusted rate limit 10 pps, Option 82 disabled), and Dynamic ARP Inspection (VLAN 10, uplink trust, `validate src-mac dst-mac ip`), verify the binding table and connectivity, and trigger and recover a Port Security violation.*

## 拓樸

設備（Packet Tracer 內建）：
- 1 台 **2911** Router（`R1`）
- 1 台 **2960** Switch（`SW1`）
- 3 台 **PC**（`PC1`、`PC2` 接在 `SW1`；`Rogue-PC` 預備在最後一步拔換 `PC1` 測試違規）

```
                      [R1 (2911)]  DHCP Server + Gateway
                      │ G0/0 (192.168.11.1/24)
                      │
                      │ Gi0/1 (access VLAN 10; DHCP & DAI TRUSTED)
                   [SW1 (2960)]  SVI Vlan10: 192.168.11.2/24
                ┌─────┴─────┐
                │ Fa0/1     │ Fa0/2 (access VLAN 10; Port Security + Untrusted)
                │           │
              [PC1]       [PC2]      ([Rogue-PC] 步驟 6 替換 PC1 用)
             (DHCP)      (DHCP)
```

線材：

| 連線 | 線材 | 原因 |
|---|---|---|
| `R1 G0/0` ↔ `SW1 Gi0/1` | Copper Straight-Through | Router 與 Switch 為不同類設備 |
| `SW1 Fa0/1` ↔ `PC1 FastEthernet0` | Copper Straight-Through | Switch 與 PC 為不同類設備 |
| `SW1 Fa0/2` ↔ `PC2 FastEthernet0` | Copper Straight-Through | Switch 與 PC 為不同類設備 |

IP 規劃（已用 `python3 -I` 與 `ipaddress` 驗算：網段 `192.168.11.0/24`，排除 `.1–.10` 作為靜態保留，其餘 `.11–.254` 共 244 個位址由 `R1` DHCP 動態發放）：

| 設備 | 介面 | IP / Mask | Default Gateway | 備註 |
|---|---|---|---|---|
| `R1` | `GigabitEthernet0/0` | `192.168.11.1 / 255.255.255.0` | — | `no shutdown`，DHCP Pool `LAN10` |
| `SW1` | `Vlan10` | `192.168.11.2 / 255.255.255.0` | `192.168.11.1` | 交換器管理 SVI |
| `PC1` | `FastEthernet0` → `SW1 Fa0/1` | DHCP（`192.168.11.x`） | `192.168.11.1` | 須在啟用 snooping 後重新取得租約 |
| `PC2` | `FastEthernet0` → `SW1 Fa0/2` | DHCP（`192.168.11.x`） | `192.168.11.1` | 同上 |

**Packet Tracer 2960 支援與限制提醒**（依 Cisco NetAcad Packet Tracer 2960 教學實驗摘要整理，尚未在每個 PT 小版本逐一實測，請以你的 PT 版本 `?` 查詢為準）：
- Packet Tracer 的 **2960** 一般可設定 `switchport port-security`（含 `maximum`、`violation`、`mac-address sticky`）與 `ip dhcp snooping`（含 `vlan`、`trust`、`limit rate`）。
- **DAI 風險**：多個社群討論指出，部分 Packet Tracer 版本（例如 7.x）的 2960 **沒有 `ip arp inspection` 指令**（在 `ip ?` 看不到 `arp`），官方未提供支援清單。因此本實驗的 DAI 是**選做步驟**：先在 SW1 輸入 `ip arp ?` 或 `ip arp inspection ?` 確認；若不支援，跳過步驟 5，DAI 改請 AI 以 `cli-sim` 陪練（見挑戰 03）。
- 部分 PT 版本可能不支援 `no ip dhcp snooping information option` 或 `errdisable recovery`；不支援時直接用手動 `shutdown` → `no shutdown` 恢復。以上皆以你的 PT 版本 `?` 查詢為準，我們沒有在實機 PT 逐版本測試。
- **順序很重要**：請在設定好 **DHCP Snooping** 之後，讓 `PC1` 與 `PC2` 透過 DHCP 重新取得 IP（讓 binding table 建立），再啟用 **DAI**（若有支援）；否則 binding table 還是空的，DAI 會擋掉所有 PC 的 ARP！

## 步驟

1. **設定 `R1`（介面與 DHCP Server）**：
   - 設定 `G0/0` IP `192.168.11.1/24` 並 `no shutdown`。
   - 排除 `192.168.11.1–192.168.11.10`，建立 DHCP pool `LAN10`（`network 192.168.11.0 255.255.255.0`、`default-router 192.168.11.1`）。
   驗證：`R1# show ip interface brief`、`R1# show ip dhcp pool`。
2. **設定 `SW1` 基本 VLAN 10**：
   - 建立 `vlan 10`（名稱 `USERS`），將 `Gi0/1`、`Fa0/1`、`Fa0/2` 全設為靜態 `switchport mode access`、`switchport access vlan 10`（不要留在預設 `dynamic auto`）。
   - 設定 `interface vlan 10` IP `192.168.11.2/24`、`no shutdown`、`ip default-gateway 192.168.11.1`。
   驗證：`SW1# show vlan brief`。
3. **在 `SW1` 啟用 DHCP Snooping**：
   - 全域啟用 `ip dhcp snooping`、`ip dhcp snooping vlan 10`、`no ip dhcp snooping information option`（若 PT 支援該指令則務必下，避免 Option 82 導致單一交換器環境拿不到 IP）。
   - 將上行口 `Gi0/1` 設為 `ip dhcp snooping trust`；在 `Fa0/1–2` 設 `ip dhcp snooping limit rate 10`。
   - 切到 `PC1`、`PC2` 的 **Desktop → IP Configuration → DHCP**，讓兩台 PC 取得 `192.168.11.x` 位址。
   驗證：`SW1# show ip dhcp snooping` 與 `SW1# show ip dhcp snooping binding`（必須看到 `PC1` 與 `PC2` 兩筆 binding！）。
4. **在 `SW1` 啟用 Port Security**：
   - 在 `Fa0/1–2` 啟用 `switchport port-security`、`maximum 1`、`violation shutdown`、`mac-address sticky`。
   - 從 `PC1` 與 `PC2` 各 `ping 192.168.11.1` 一次觸發 sticky 學習，再存檔（`write memory`）。
   驗證：`SW1# show port-security`、`SW1# show port-security interface fa0/1`、`SW1# show running-config interface fa0/1`（看到自動寫入的 sticky MAC）。
5. **（選做，僅限 PT 版本支援時）在 `SW1` 啟用 Dynamic ARP Inspection（DAI）**：
   - 全域啟用 `ip arp inspection vlan 10` 與 `ip arp inspection validate src-mac dst-mac ip`（**寫在同一行**！）。
   - 在上行口 `Gi0/1` 設 `ip arp inspection trust`。
   - 再次從 `PC1` `ping 192.168.11.1` 與 `PC2` 的 IP，確認合法 ARP 通過 DAI。
   驗證：`SW1# show ip arp inspection vlan 10`（確認三項 validation 皆 `Enabled` 且 `Forwarded` 增加）。
6. **實測 Port Security 違規與恢復**：
   - 拔掉 `PC1` 連到 `SW1 Fa0/1` 的線，改接 `Rogue-PC` 到 `SW1 Fa0/1`，並從 `Rogue-PC` 送出流量（例如開 DHCP 或 ping `192.168.11.1`）。
   - 觀察 `SW1 Fa0/1` 燈號變紅並進入 `err-disabled`（`Secure-shutdown`）。
   - 先把 `Rogue-PC` 拔掉、接回原本的 `PC1`，再於 `SW1 Fa0/1` 執行 `shutdown` → `no shutdown` 恢復連線，確認 `PC1` 再次 ping 通 `192.168.11.1`。

## 驗收條件

將下列文字輸出貼回對話並核對關鍵行：

1. `SW1# show ip dhcp snooping binding`：列出 2 筆紀錄（`PC1` 與 `PC2` 的 MAC、IP `192.168.11.x`、VLAN `10`、`Fa0/1` 與 `Fa0/2`）。
2. `SW1# show ip dhcp snooping`：顯示 `Switch DHCP snooping is enabled`、VLAN `10`、`Gi0/1` Trusted `yes`、`Fa0/1` 與 `Fa0/2` Trusted `no` 且 Rate limit `10`。
3. `SW1# show port-security interface fa0/1`：顯示 `Port Security : Enabled`、`Violation Mode : Shutdown`、`Maximum MAC Addresses : 1`、`Sticky MAC Addresses : 1`。
4. （選做，僅 PT 支援 DAI 時）`SW1# show ip arp inspection vlan 10`：顯示 `Source Mac Validation : Enabled`、`Destination Mac Validation : Enabled`、`IP Address Validation : Enabled`，VLAN 10 `Active`。
5. 違規實測記錄：接上 `Rogue-PC` 後 `show interfaces status` 顯示 `Fa0/1` 為 `err-disabled`（或 `show port-security interface fa0/1` 為 `Secure-shutdown`、`Security Violation Count : 1`）；換回 `PC1` 並手動恢復後，`PC1> ping 192.168.11.1` 出現 `Reply from`。
6. 觀念簡答（英文或中文皆可）：
   - *Why did we wait until `PC1` and `PC2` obtained DHCP leases under DHCP Snooping before enabling DAI on VLAN 10?*
   - *Why must `ip arp inspection validate src-mac dst-mac ip` be entered as a single command instead of three separate lines?*

English check: *`SW1` shows active Port Security (max 1, sticky, shutdown), DHCP Snooping (VLAN 10, `Gi0/1` trusted, 2 bindings), and DAI (VLAN 10, `Gi0/1` trusted, all three `validate` checks enabled); `Fa0/1` triggers `err-disabled` on `Rogue-PC` and recovers cleanly for `PC1`.*

## 提示

- **L1（方向）**：照順序做——先把 R1 與 VLAN 10 基本連通做好 → 開 DHCP Snooping 並讓 PC 重拿 IP → 開 Port Security → 開 DAI → 最後測違規。
- **L2（具體）**：介面沒下 `switchport mode access` 前不能開 port security；`Gi0/1` 同時要設 `ip dhcp snooping trust` 與 `ip arp inspection trust` 兩條！`PC1` 拿到 IP 後才會有 binding table 給 DAI 用。
- **L3（近乎答案）**：
```
SW1(config)# ip dhcp snooping
SW1(config)# ip dhcp snooping vlan 10
SW1(config)# no ip dhcp snooping information option
SW1(config)# ip arp inspection vlan 10
SW1(config)# ip arp inspection validate ______ ______ ______
SW1(config)# interface gi0/1
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 10
SW1(config-if)# ip dhcp snooping ______
SW1(config-if)# ip arp inspection ______
! Fa0/1-2 設定 access vlan 10、port-security (max 1, sticky, shutdown) 與 dhcp snooping limit rate 10
```

## AI-ONLY

### 標準參考設定

**R1（2911）**
```
enable
configure terminal
hostname R1
ip dhcp excluded-address 192.168.11.1 192.168.11.10
ip dhcp pool LAN10
 network 192.168.11.0 255.255.255.0
 default-router 192.168.11.1
interface gigabitEthernet 0/0
 ip address 192.168.11.1 255.255.255.0
 no shutdown
end
write memory
```

**SW1（2960）**
```
enable
configure terminal
hostname SW1
vlan 10
 name USERS
interface vlan 10
 ip address 192.168.11.2 255.255.255.0
 no shutdown
ip default-gateway 192.168.11.1
ip dhcp snooping
ip dhcp snooping vlan 10
no ip dhcp snooping information option
interface gigabitEthernet 0/1
 switchport mode access
 switchport access vlan 10
 ip dhcp snooping trust
 ip arp inspection trust
interface range fastEthernet 0/1 - 2
 switchport mode access
 switchport access vlan 10
 switchport port-security
 switchport port-security maximum 1
 switchport port-security violation shutdown
 switchport port-security mac-address sticky
 ip dhcp snooping limit rate 10
exit
! 先讓 PC1、PC2 透過 DHCP 取得位址建立 binding table，再啟用下方 DAI：
ip arp inspection vlan 10
ip arp inspection validate src-mac dst-mac ip
end
write memory
```

### 步驟 6 簡答標準答案

1. 因為 **DAI 依賴 DHCP snooping binding table** 驗證 untrusted 介面上的 ARP 訊息（比對 sender MAC 與 sender IP）；如果 PC 在啟用 DHCP snooping 前就拿過 IP（或還沒重拿），binding table 會是空的，開啟 DAI 後所有合法 PC 的 ARP 都會被丟棄而斷線。
2. 因為 `ip arp inspection validate` 每次重新輸入都會**覆蓋**先前的設定；若分三行輸入，最後只會啟用最後一行那一項，因此必須在同一行寫出 `src-mac dst-mac ip`。

### 常見錯誤與診斷方向

- `PC1`/`PC2` 拿不到 IP（出現 `169.254.x.x`）：檢查 `Gi0/1` 是否設了 `ip dhcp snooping trust`，以及是否忘了 `no ip dhcp snooping information option`（或 `R1 G0/0` 沒 `no shutdown`）。
- 啟用 DAI 後 `PC1` 突然 ping 不到 `192.168.11.1`：檢查 `Gi0/1` 是否漏設 `ip arp inspection trust`（R1 是靜態 IP，若 `Gi0/1` untrusted 則 R1 的 ARP reply 會全被丟），或檢查 `show ip dhcp snooping binding` 是否為空。
- 拔掉 `Rogue-PC` 換回 `PC1` 後 `Fa0/1` 仍是紅燈：忘記手動執行 `shutdown` 再 `no shutdown`（`err-disabled` 不會因拔線自動恢復）。

## 來源

- Cisco Packet Tracer 2960 對 Port Security、DHCP Snooping 與 DAI 指令支援整理 — 經 WebSearch 查詢 Cisco NetAcad 與社群教學摘要（https://www.cisco.com/ ；未在實機 PT 環境逐一執行，實際排版與 `errdisable recovery` 支援度依 PT 版本為準）。
- IP 規劃（`192.168.11.0/24`、排除 `.1–.10`、可用動態池 244 位址）已用 `python3 -I` `ipaddress` 模組驗算。
