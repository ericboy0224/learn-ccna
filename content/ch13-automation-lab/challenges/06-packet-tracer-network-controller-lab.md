---
id: ch13-c06
type: pt-lab
xp: 40
topics: [network-controller, sdn, management-plane, ssh, snmp, rest-api, json, packet-tracer]
---

## 目標

Rooty 指著螢幕上剛裝好的網路控制器：「封包城的實驗區有一台路由器跟一台交換器。別只停在紙上談兵——在 Packet Tracer 把它們的 management plane 準備好，讓 **Network Controller** 透過南向管理協定自動探索它們，再從管理主機開啟控制器介面驗證全網拓樸與北向 REST API 回傳的設備資料。」

English task: *Build a small campus lab in Packet Tracer with a 2911 router, a 2960 switch, a Network Controller, and an admin PC. Configure management IP reachability, SSH, and SNMP on the network devices, discover them from the Network Controller, and verify the discovered inventory via the controller GUI / REST API output.*

## 拓樸

設備（Packet Tracer 8.x 內建）：
- 1 台 **2911** Router（`R1`）
- 1 台 **2960** Switch（`SW1`）
- 1 台 **Network Controller**（位於 Packet Tracer 裝置面板的 `End Devices` 類別）
- 1 台 **PC**（`PC-Admin`）

```
                [R1 (2911)]
                │ G0/0 (192.168.13.1/24)
                │  (Loopback0: 10.13.0.1/32)
                │
                │ Fa0/1
            [SW1 (2960)]  SVI Vlan1: 192.168.13.2/24
            │ Fa0/2             │ Fa0/3
            │                   │
   [Network Controller]     [PC-Admin]
    192.168.13.10/24        192.168.13.20/24
```

線材：

| 連線 | 線材 | 原因 |
|---|---|---|
| `R1 G0/0` ↔ `SW1 Fa0/1` | Copper Straight-Through | Router 與 Switch 屬不同類設備 |
| `SW1 Fa0/2` ↔ `Network Controller` 的網路介面（介面名稱依 PT 版本顯示為準） | Copper Straight-Through | 終端控制器與 Switch 屬不同類設備 |
| `SW1 Fa0/3` ↔ `PC-Admin FastEthernet0` | Copper Straight-Through | PC 與 Switch 屬不同類設備 |

IP 規劃（已用 `python3 -I` 與 `ipaddress` 驗算：管理網段 `192.168.13.0/24`，所有位址均為合法主機位址且無重複；`R1 Loopback0` 使用 `10.13.0.1/32` 作為自動化盤點辨識介面）：

| 設備 | 介面 | IP / Mask | Default Gateway | 備註 |
|---|---|---|---|---|
| `R1` | `GigabitEthernet0/0` | `192.168.13.1 / 255.255.255.0` | — | `no shutdown` |
| `R1` | `Loopback0` | `10.13.0.1 / 255.255.255.255` | — | 用於驗證控制器讀回介面清單 |
| `SW1` | `Vlan1` | `192.168.13.2 / 255.255.255.0` | `192.168.13.1` | `no shutdown`，加 `ip default-gateway` |
| `Network Controller` | 網路介面（名稱依 PT 版本） | `192.168.13.10 / 255.255.255.0` | `192.168.13.1` | 控制器管理介面 |
| `PC-Admin` | `FastEthernet0` | `192.168.13.20 / 255.255.255.0` | `192.168.13.1` | 瀏覽器連線控制器 GUI |

管理平面憑證規劃（供控制器南向探索使用）：
- `R1` 與 `SW1` 的 hostname 分別為 `R1`、`SW1`，網域名稱 `packetcity.local`。
- 本機帳號 `admin`、權限 15、密碼 `CiscoLab13`；`enable secret CiscoLab13`；VTY 0–4 啟用 `login local` 與 `transport input ssh`（RSA 金鑰 1024 bit）。
- SNMPv2c 唯讀社群字串（RO community）：`ccnaRO`（確保 `cdp run` 為啟用狀態）。

**Packet Tracer 版本與限制提醒**（本實驗依 Cisco NetAcad Packet Tracer 8.x Network Controller 文件整理，尚未在每個 PT 小版本逐一實測，請以你的 PT 版本介面為準）：
- **Network Controller** 裝置需 **Packet Tracer 8.0 以上**版本才內建。若你的版本沒有此裝置或沒有安裝 PT，可直接告知 AI 改用 `cli-sim` 與模擬 REST 呼叫模式進行（XP 減半）。
- Packet Tracer 的 Network Controller 模擬 Cisco DNA Center / Catalyst Center 的基本工作流程（Credential → Discovery → Inventory → Northbound REST API），但 API 端點（例如 `POST /api/v1/ticket` 與 `GET /api/v1/network-device`）與真實 Catalyst Center（`/dna/system/api/v1/auth/token`、`/dna/intent/api/v1/network-device`）略有差異，屬 PT 教學模擬設計。
- 要從 PT 外部（curl／Postman）呼叫 REST API，需先在 PT Preferences 與控制器 Config 分頁啟用外部存取；PT 內建瀏覽器則不需要。控制器的 GUI 登入帳密、Config 分頁欄位與 PT 8.0 是否可直接設 IP，各版本不同（曾有社群回報 8.0 控制器缺少 Config 分頁），本實驗未能逐項驗證，請以裝置 Config 頁與 PT 內建說明為準。

## 步驟

1. **建立拓樸與管理網路連線**：依上表放妥設備與直通線，設定 `R1`（`G0/0`、`Loopback0`）、`SW1`（`Vlan1`、`ip default-gateway`）、`Network Controller` 與 `PC-Admin` 的 IP／遮罩／閘道。
   驗證：在 `PC-Admin` Command Prompt 依序 `ping 192.168.13.1`、`ping 192.168.13.2`、`ping 192.168.13.10`，確認全通。
2. **設定管理平面（SSH 與 SNMP）**：在 `R1` 與 `SW1` 上設定 hostname、`ip domain-name`、RSA 金鑰、本機帳密、`enable secret`、VTY 啟用 SSH，以及 SNMPv2c RO community `ccnaRO`，確認 CDP 啟用。
   驗證：在 `R1` 與 `SW1` 執行 `show ip interface brief`、`show ip ssh`、`show cdp neighbors`；並從 `PC-Admin` 測試 `ssh -l admin 192.168.13.1` 與 `ssh -l admin 192.168.13.2`。
3. **初始化 Network Controller**：從 `PC-Admin` 的 Web Browser 開啟 `http://192.168.13.10`（或依控制器 Config 分頁提示的 URL），依控制器 Config 頁／PT 說明提示的帳號登入（預設帳密依版本而異，本文不預設）。
   驗證：成功進入控制器儀表板（Dashboard）。
4. **設定憑證與執行設備探索（Discovery）**：在控制器介面中新增 CLI（SSH）與 SNMP 憑證（對應步驟 2 的帳密與 `ccnaRO`），建立 Discovery 任務，以 `192.168.13.1`（或 `192.168.13.0/24`）為起點探索 `R1` 與 `SW1`。
   驗證：到控制器 **Inventory / Topology** 頁面，確認 `R1` 與 `SW1` 皆被探索且狀態為 Managed / Reachable。
5. **檢視北向 REST API（NBI）與 JSON 輸出**：打開控制器內建的 API Docs（或在啟用外部存取後於 PT 外部用 `curl`／Postman 呼叫）：
   - 先用 `POST` 呼叫認證端點（PT 8.x 常見為 `/api/v1/ticket`）取得驗證 token；
   - 再用 `GET` 搭配 `X-Auth-Token` header 呼叫 `/api/v1/network-device`，觀察回傳的 **JSON** 設備清單。
   驗證：在 JSON 輸出中找出 `R1` 與 `SW1` 的 `hostname` 與管理 IP。

## 驗收條件

把下列文字輸出貼回對話，並確認關鍵行：

1. `R1# show ip interface brief`：`GigabitEthernet0/0` 為 `192.168.13.1` 且 `up / up`；`Loopback0` 為 `10.13.0.1` 且 `up / up`。
2. `SW1# show ip interface brief`：`Vlan1` 為 `192.168.13.2` 且 `up / up`；`Fa0/1`、`Fa0/2`、`Fa0/3` 為 `up / up`。
3. `R1# show ip ssh` 與 `SW1# show ip ssh`：顯示 `SSH Enabled`（版本 1.99 或 2.0）。
4. `PC-Admin> ping 192.168.13.10` 與 `PC-Admin> ping 192.168.13.1`：皆出現 `Reply from`（至少 3 次成功）。
5. 控制器探索結果（貼上 API 回傳的 JSON 片段，或記錄控制器 Inventory 頁面顯示的 2 台設備資訊）：同時包含 `R1`（`192.168.13.1`）與 `SW1`（`192.168.13.2`）。
6. 觀念簡答（英文或中文皆可）：
   - *In this lab, are SSH and SNMP between the Network Controller and R1/SW1 operating as a southbound interface (SBI) or a northbound interface (NBI)?*
   - *When you send `GET /api/v1/network-device` with `X-Auth-Token`, which interface (SBI or NBI) and which HTTP CRUD operation are you using?*

English check: *R1 (`192.168.13.1`, `Lo0 10.13.0.1`) and SW1 (`192.168.13.2`) must be `up/up` with SSH enabled, reachable from `PC-Admin`, and successfully discovered by the Network Controller, with SBI vs NBI correctly explained.*

## 提示

- **L1（方向）**：先確保所有設備在 `192.168.13.0/24` 彼此 ping 得通，再設定 SSH 與 SNMP，最後才去控制器做 Discovery。控制器連不到設備時，90% 是管理 IP、SSH 或 SNMP community 打錯。
- **L2（具體）**：`SW1` 別忘了在 `interface vlan 1` 下 `no shutdown` 並設定 `ip default-gateway 192.168.13.1`。SSH 必須有 `hostname`（不能是預設 `Router`/`Switch`）、`ip domain-name`、`crypto key generate rsa`、`username ... secret ...`、以及 `line vty 0 4` 內的 `login local` 與 `transport input ssh`。SNMP 指令為 `snmp-server community ccnaRO RO`。
- **L3（近乎答案）**：
```
R1(config)# hostname R1
R1(config)# ip domain-name packetcity.local
R1(config)# crypto key generate rsa
! 輸入 1024
R1(config)# username admin privilege 15 secret CiscoLab13
R1(config)# enable secret CiscoLab13
R1(config)# snmp-server community ______ RO
R1(config)# line vty 0 4
R1(config-line)# login ______
R1(config-line)# transport input ______
! SW1 做相同的 SSH/SNMP 設定，並配置 interface vlan 1 與 ip default-gateway
```

## AI-ONLY

### 標準參考設定

**R1（2911）**
```
enable
configure terminal
hostname R1
ip domain-name packetcity.local
username admin privilege 15 secret CiscoLab13
enable secret CiscoLab13
crypto key generate rsa modulus 1024
ip ssh version 2
snmp-server community ccnaRO RO
cdp run
interface gigabitEthernet 0/0
 ip address 192.168.13.1 255.255.255.0
 no shutdown
interface loopback 0
 ip address 10.13.0.1 255.255.255.255
line vty 0 4
 login local
 transport input ssh
end
write memory
```

**SW1（2960）**
```
enable
configure terminal
hostname SW1
ip domain-name packetcity.local
username admin privilege 15 secret CiscoLab13
enable secret CiscoLab13
crypto key generate rsa modulus 1024
ip ssh version 2
snmp-server community ccnaRO RO
cdp run
interface vlan 1
 ip address 192.168.13.2 255.255.255.0
 no shutdown
ip default-gateway 192.168.13.1
line vty 0 4
 login local
 transport input ssh
end
write memory
```

### 預期輸出（示意，以實機／PT 輸出為準）

```
R1# show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     192.168.13.1    YES manual up                    up
GigabitEthernet0/1     unassigned      YES unset  administratively down down
GigabitEthernet0/2     unassigned      YES unset  administratively down down
Loopback0              10.13.0.1       YES manual up                    up
Vlan1                  unassigned      YES unset  administratively down down
```

```
R1# show ip ssh
SSH Enabled - version 2.0
Authentication timeout: 120 secs; Authentication retries: 3
```

PT Network Controller `GET /api/v1/network-device` JSON 簡化示意（確切欄位名依 PT 版本而異）：
```json
{
  "response": [
    {
      "hostname": "R1",
      "managementIpAddress": "192.168.13.1",
      "family": "Routers"
    },
    {
      "hostname": "SW1",
      "managementIpAddress": "192.168.13.2",
      "family": "Switches and Hubs"
    }
  ]
}
```

### 步驟 6 簡答標準答案

1. Network Controller 與 `R1`/`SW1` 之間使用的 SSH、SNMP（與 CDP）屬於 **Southbound Interface（SBI）**，因為它們是控制器用來探索與管理底層網路設備的介面。
2. 送出 `GET /api/v1/network-device` 附帶 `X-Auth-Token` 使用的是 **Northbound Interface（NBI，REST API）**，對應 CRUD 的 **Read** 操作。

### 常見錯誤與診斷方向

- `R1 G0/0` 或 `SW1 Vlan1` 顯示 `administratively down`：忘記下 `no shutdown`。
- `crypto key generate rsa` 被拒絕：hostname 仍是預設 `Router`/`Switch` 或未設 `ip domain-name`。
- `PC-Admin` ping 得通但控制器 Discovery 找不到設備：檢查 SNMP community 大小寫（`ccnaRO`）、SSH 帳密或 `enable secret` 是否與控制器 Global Credentials 一致；若只找到 `R1` 沒找到 `SW1`，檢查 CDP 是否啟用或 Discovery 範圍是否涵蓋 `192.168.13.2`。
- 若玩家無 Packet Tracer 8.x：可改由 AI 扮演 `R1`/`SW1` 與模擬 REST API 端點完成等效流程（XP 減半為 20 XP）。

## 來源

- Cisco Packet Tracer 8.x Network Controller（設備探索與北向 REST API `/api/v1/ticket`、`/api/v1/network-device`、`X-Auth-Token`）— 經 WebSearch 查詢 Cisco Learning Network 與 NetAcad Packet Tracer 8.x 教學活動摘要（https://www.cisco.com/ ；確切畫面按鈕與 JSON 欄位名稱依 PT 版本而異，本 lab 未在實機 PT 環境逐一執行）。
- PT 說明頁（Configuring Network Controllers；Northbound API 的 Tickets API `POST /api/v1/ticket`）— https://tutorials.ptnetacad.net/help/default/config_NetworkControllers.htm （經 WebSearch 摘要確認，原頁未能開啟）
- IP 規劃（`192.168.13.0/24` 與 `10.13.0.1/32`）已用 `python3 -I` `ipaddress` 模組驗算。
