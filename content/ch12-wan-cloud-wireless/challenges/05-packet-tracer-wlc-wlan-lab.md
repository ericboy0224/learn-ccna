---
id: ch12-c05
type: pt-lab
xp: 40
topics: [wlc, wlan-gui, wpa2-psk, dynamic-interface, capwap, vlan, trunk, dhcp, packet-tracer]
---

# 挑戰 05：在 Packet Tracer 架設 WLC + WPA2-PSK 無線網路（PT Lab）

## 目標

Rooty 把一台 2504 無線控制器跟一顆輕量型 AP 放在你桌上：「CCNA 考綱 5.10 要你親手用 GUI 建出 WPA2-PSK 的 WLAN。別只看文字截圖——在 Packet Tracer 從零把路由器、交換器、WLC 與 AP 串起來，建好 Dynamic Interface，讓無線筆電連上 `Corp-WiFi` 並拿到 VLAN 20 的 IP。」

English task: *Build a split-MAC wireless network in Packet Tracer using a 2911 router (Router-on-a-Stick and DHCP server), a 2960 switch, a WLC-2504, a lightweight AP (`LAP-PT`), an admin PC, and a wireless laptop. Configure VLAN 10 (management) and VLAN 20 (wireless data), create a dynamic interface and a WPA2-PSK WLAN (`Corp-WiFi`) in the WLC GUI, and verify that the laptop receives a VLAN 20 IP and pings the gateway.*

## 拓樸

設備（Packet Tracer 內建）：
- 1 台 **2911** Router（`R1`）
- 1 台 **2960** Switch（`SW1`）
- 1 台 **WLC-2504**（`WLC1`，位於 `Wireless Devices`）
- 1 台 **LAP-PT**（`AP1`，Lightweight AP，位於 `Wireless Devices`；記得先插上電源變壓器開機）
- 1 台 **PC**（`PC-Admin`，用於開啟瀏覽器操作 WLC GUI）
- 1 台 **Laptop**（`Laptop1`，需先關機拔掉有線網卡、換裝無線網卡 `WPC300N`，再重新開機）

```
                    [R1 (2911)]  Router-on-a-Stick + DHCP Server
                    │ G0/0 (trunk: VLAN 10 & VLAN 20)
                    │
                    │ Fa0/1 (trunk)
                 [SW1 (2960)]
      ┌─────────────┼─────────────┐
      │ Fa0/2       │ Fa0/3       │ Fa0/4
    (trunk,       (access       (access
   native V10)     VLAN 10)      VLAN 10)
      │             │             │
  [WLC1 (2504)] [AP1 (LAP-PT)] [PC-Admin]
   Port 1        (CAPWAP)       192.168.10.20/24
   192.168.10.10     ~
                     ~  SSID: Corp-WiFi (WPA2-PSK, VLAN 20)
                 [Laptop1]
                  DHCP (192.168.20.x/24)
```

線材：

| 連線 | 線材 | 原因 |
|---|---|---|
| `R1 G0/0` ↔ `SW1 Fa0/1` | Copper Straight-Through | Router 與 Switch 為不同類設備 |
| `SW1 Fa0/2` ↔ `WLC1 GigabitEthernet1` | Copper Straight-Through | Switch 與 WLC 介面連接 |
| `SW1 Fa0/3` ↔ `AP1 GigabitEthernet0` | Copper Straight-Through | Switch 與 AP 為不同類設備 |
| `SW1 Fa0/4` ↔ `PC-Admin FastEthernet0` | Copper Straight-Through | Switch 與 PC 為不同類設備 |

IP 規劃（已用 `python3 -I` 與 `ipaddress` 驗算：`192.168.10.0/24` 為 VLAN 10 管理網段、`192.168.20.0/24` 為 VLAN 20 無線資料網段，所有靜態位址無重複且皆落在排除區間內）：

| 設備 | 介面 / VLAN | IP / Mask | Default Gateway | 備註 |
|---|---|---|---|---|
| `R1` | `G0/0.10`（VLAN 10） | `192.168.10.1 / 255.255.255.0` | — | 管理 VLAN 閘道 + DHCP Pool `MGMT` |
| `R1` | `G0/0.20`（VLAN 20） | `192.168.20.1 / 255.255.255.0` | — | 無線資料 VLAN 閘道 + DHCP Pool `WLAN20` |
| `SW1` | `Vlan10`（SVI） | `192.168.10.2 / 255.255.255.0` | `192.168.10.1` | 交換器管理介面 |
| `WLC1` | `Management`（VLAN 10） | `192.168.10.10 / 255.255.255.0` | `192.168.10.1` | GUI 網址 `https://192.168.10.10` |
| `WLC1` | Dynamic `Corp-VLAN20`（VLAN 20） | `192.168.20.10 / 255.255.255.0` | `192.168.20.1` | DHCP Server `192.168.20.1`、Port `1` |
| `PC-Admin` | `FastEthernet0`（VLAN 10） | `192.168.10.20 / 255.255.255.0` | `192.168.10.1` | 用瀏覽器連 WLC GUI |
| `AP1` | `GigabitEthernet0`（VLAN 10） | DHCP（`192.168.10.x`） | `192.168.10.1` | 同子網自動廣播探索 WLC |
| `Laptop1` | `WPC300N`（SSID `Corp-WiFi`） | DHCP（`192.168.20.x`） | `192.168.20.1` | WPA2-PSK 密碼 `PacketCity2026` |

**Packet Tracer 限制與提醒**（依 Cisco NetAcad WLC-2504 Packet Tracer 練習整理，未在每個 PT 小版本逐一實測，請以你的 PT 版本介面為準）：
- `LAP-PT` 放上畫布時預設**未插電**，請點開裝置 `Physical` 分頁把電源變壓器拖到電源孔，否則不會開機。
- `WLC1` 的 Management Interface 若設為 VLAN ID `0`（untagged），對應的交換器 `Fa0/2` 須設 `switchport trunk native vlan 10`；若在 WLC Management 介面明確填 VLAN ID `10`，則交換器維持預設 native VLAN 1（不需 native 10），兩邊必須一致。本實驗採用 **WLC Management VLAN = `0`（untagged）搭配 SW1 `Fa0/2` `native vlan 10`**，為 PT 最穩定的做法。
- Packet Tracer 的 WLC-2504 模擬器不支援 WPA3，使用 **WPA+WPA2 → WPA2 Policy → AES + PSK**。
- 若你沒有安裝 Packet Tracer，可告知 AI 改以 `cli-sim` + GUI 步驟問答進行（XP 減半）。

## 步驟

1. **設定 `R1`（Router-on-a-Stick 與 DHCP Server）**：
   - 在 `R1` 建立子介面 `G0/0.10`（VLAN 10、`192.168.10.1/24`）與 `G0/0.20`（VLAN 20、`192.168.20.1/24`），記得對主介面 `G0/0` 下 `no shutdown`。
   - 排除靜態位址（`192.168.10.1–192.168.10.30`、`192.168.20.1–192.168.20.30`），建立兩個 DHCP pool：`MGMT`（給 `AP1` 用）與 `WLAN20`（給無線 client 用）。
   驗證：`R1# show ip interface brief` 與 `R1# show ip dhcp pool`。
2. **設定 `SW1`（VLAN、Trunk 與 Access Port）**：
   - 建立 VLAN 10（`MGMT`）與 VLAN 20（`WLAN20`），設定 `Vlan10` SVI（`192.168.10.2/24`）與 `ip default-gateway 192.168.10.1`。
   - `Fa0/1`（接 `R1`）：trunk，允許 VLAN 10,20。
   - `Fa0/2`（接 `WLC1`）：trunk，`native vlan 10`，允許 VLAN 10,20。
   - `Fa0/3`（接 `AP1`）與 `Fa0/4`（接 `PC-Admin`）：access port，VLAN 10。
   驗證：`SW1# show vlan brief` 與 `SW1# show interfaces trunk`。
3. **初始化 `WLC1` 並確認 `AP1` 註冊**：
   - 在 `WLC1` Config 分頁（或首次登入精靈）設定 Management IP `192.168.10.10 / 255.255.255.0`，Gateway `192.168.10.1`。
   - 確認 `PC-Admin` 能 `ping 192.168.10.1` 與 `ping 192.168.10.10`，打開 `PC-Admin` Web Browser 連到 `https://192.168.10.10` 完成管理員帳密建立並登入。
   - 確認 `AP1` 已插電取得 `192.168.10.x` 位址，並在 WLC GUI **Wireless → All APs** 看到 `AP1` 已註冊。
4. **在 WLC GUI 建立 Dynamic Interface（VLAN 20）**：
   - 路徑：**Controller → Interfaces → New**。
   - 名稱 `Corp-VLAN20`、VLAN ID `20`、Port Number `1`、IP `192.168.20.10 / 255.255.255.0`、Gateway `192.168.20.1`、Primary DHCP Server `192.168.20.1`。
5. **在 WLC GUI 建立 WPA2-PSK WLAN（`Corp-WiFi`）**：
   - 路徑：**WLANs → Create New → Go**。
   - Profile Name `Corp-WiFi`、SSID `Corp-WiFi`、ID `1`。
   - **General**：勾選 **Enabled**，將 **Interface/Interface Group** 從 `management` 改為 `Corp-VLAN20`。
   - **Security → Layer 2**：選擇 **WPA+WPA2**、勾選 **WPA2 Policy**（Cipher **AES**）、Auth Key Mgmt 改勾 **PSK**（ASCII）、輸入 `PacketCity2026`。
   - **QoS**：保持預設 `Silver (best effort)`（或依題目要求確認）。
6. **無線筆電連線驗證**：
   - 讓 `Laptop1` 換裝 `WPC300N` 無線網卡，開啟 **Desktop → PC Wireless → Connect** 連上 `Corp-WiFi`，輸入 `PacketCity2026`。
   - 確認 `Laptop1` 透過 DHCP 取得 `192.168.20.x` IP，並 `ping 192.168.20.1` 與 `ping 192.168.10.20` 成功。

## 驗收條件

將以下文字輸出貼回對話並核對關鍵行：

1. `R1# show ip interface brief`：`GigabitEthernet0/0.10` 為 `192.168.10.1`、`GigabitEthernet0/0.20` 為 `192.168.20.1`，皆為 `up / up`。
2. `SW1# show interfaces trunk`：`Fa0/1`（Native VLAN 1）與 `Fa0/2`（Native VLAN 10）皆為 trunk 且允許 VLAN `10,20`。
3. `SW1# show vlan brief`：`Fa0/3` 與 `Fa0/4` 位於 VLAN `10`。
4. `R1# show ip dhcp binding`：出現 `192.168.10.x`（分配給 `AP1`）與 `192.168.20.x`（分配給 `Laptop1`）兩筆紀錄。
5. `Laptop1> ipconfig` 與 `Laptop1> ping 192.168.20.1`、`Laptop1> ping 192.168.10.20`：取得 `192.168.20.x` IP 且 ping 成功出現 `Reply from`。
6. 觀念簡答（英文或中文皆可）：
   - *Why is `AP1` connected to a switch access port in VLAN 10 while `WLC1` requires a trunk port?*
   - *If `Laptop1` connects to `Corp-WiFi` successfully but receives a `192.168.10.x` IP address instead of `192.168.20.x`, which WLC GUI setting was forgotten?*

English check: *`R1` ROAS subinterfaces are `up/up`, `SW1` trunks allow VLANs 10 and 20 with `Fa0/2` native VLAN 10, `AP1` registers to `WLC1`, and `Laptop1` associates via WPA2-PSK, obtains a `192.168.20.x` DHCP lease, and pings `192.168.20.1` and `192.168.10.20`.*

## 提示

- **L1（方向）**：先驗證有線網路（`R1`、`SW1`、`PC-Admin`、`WLC1` 在 VLAN 10 全通）與 `AP1` 插電註冊，再進 WLC GUI 建 Dynamic Interface 與 WLAN。
- **L2（具體）**：`R1` 子介面別忘記 `encapsulation dot1Q 10` / `20` 以及主介面 `G0/0` 的 `no shutdown`；`WLC1` 建好 WLAN 後最容易忘的三件事：**勾 Enabled**、**把 Interface 從 management 改成 Corp-VLAN20**、**Auth Key Mgmt 從 802.1X 改勾 PSK**。
- **L3（近乎答案）**：
```
R1(config)# interface g0/0
R1(config-if)# no shutdown
R1(config)# interface g0/0.10
R1(config-subif)# encapsulation dot1Q ______
R1(config-subif)# ip address 192.168.10.1 255.255.255.0
! 依樣畫葫蘆建 g0/0.20 與兩個 ip dhcp pool
SW1(config)# interface fa0/2
SW1(config-if)# switchport mode trunk
SW1(config-if)# switchport trunk native vlan ______
SW1(config-if)# switchport trunk allowed vlan 10,20
```

## AI-ONLY

### 標準參考設定

**R1（2911）**
```
enable
configure terminal
hostname R1
ip dhcp excluded-address 192.168.10.1 192.168.10.30
ip dhcp excluded-address 192.168.20.1 192.168.20.30
ip dhcp pool MGMT
 network 192.168.10.0 255.255.255.0
 default-router 192.168.10.1
ip dhcp pool WLAN20
 network 192.168.20.0 255.255.255.0
 default-router 192.168.20.1
interface gigabitEthernet 0/0
 no shutdown
interface gigabitEthernet 0/0.10
 encapsulation dot1Q 10
 ip address 192.168.10.1 255.255.255.0
interface gigabitEthernet 0/0.20
 encapsulation dot1Q 20
 ip address 192.168.20.1 255.255.255.0
end
write memory
```

**SW1（2960）**
```
enable
configure terminal
hostname SW1
vlan 10
 name MGMT
vlan 20
 name WLAN20
interface vlan 10
 ip address 192.168.10.2 255.255.255.0
 no shutdown
ip default-gateway 192.168.10.1
interface fastEthernet 0/1
 switchport mode trunk
 switchport trunk allowed vlan 10,20
interface fastEthernet 0/2
 switchport mode trunk
 switchport trunk native vlan 10
 switchport trunk allowed vlan 10,20
interface range fastEthernet 0/3 - 4
 switchport mode access
 switchport access vlan 10
end
write memory
```

### 預期輸出（示意，以實機／PT 為準）

```
R1# show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     unassigned      YES unset  up                    up
GigabitEthernet0/0.10  192.168.10.1    YES manual up                    up
GigabitEthernet0/0.20  192.168.20.1    YES manual up                    up
```

```
SW1# show interfaces trunk
Port        Mode         Encapsulation  Status        Native vlan
Fa0/1       on           802.1q         trunking      1
Fa0/2       on           802.1q         trunking      10

Port        Vlans allowed on trunk
Fa0/1       10,20
Fa0/2       10,20
```

### 步驟 6 簡答標準答案

1. 在 split-MAC 架構中，`AP1` 與 `WLC1` 之間建立 CAPWAP 隧道，所有無線 client 流量皆封裝在 CAPWAP 中送往 `WLC1`，因此 `AP1` 只需管理 VLAN（VLAN 10）的 access port 即可；`WLC1` 負責將不同 SSID 對應到不同有線 VLAN（VLAN 10 與 VLAN 20），所以 `WLC1` 必須接 trunk port。
2. 在 WLC GUI 的 **WLANs → Edit 'Corp-WiFi' → General** 分頁中，忘記將 **Interface/Interface Group** 從預設的 `management` 改成 VLAN 20 的 dynamic interface（`Corp-VLAN20`）。

### 常見錯誤與診斷方向

- `AP1` 沒註冊到 `WLC1`：先檢查 `AP1` 有沒有插上電源變壓器；其次檢查 `AP1` 是否拿到 `192.168.10.x` IP（`R1# show ip dhcp binding`）；再檢查 `SW1 Fa0/2` 的 `native vlan 10` 是否與 WLC Management Interface VLAN ID（0）一致。
- `Laptop1` 看不到 `Corp-WiFi`：WLAN General 頁忘記勾選 **Status: Enabled**，或 `AP1` 尚未完成 CAPWAP 註冊。
- `Laptop1` 連得上卻拿到 `169.254.x.x`（APIPA）：檢查 WLC Dynamic Interface `Corp-VLAN20` 的 VLAN ID 是否為 `20`、Primary DHCP Server 是否填 `192.168.20.1`，以及 `SW1` 兩條 trunk 是否都放行 VLAN 20。
- `Laptop1` 拿到 `192.168.10.x`：WLAN General 頁的 Interface 仍停在 `management`。

## 來源

- Cisco NetAcad Packet Tracer WLC-2504 + LAP-PT + 2960 + 2911 WPA2-PSK 實驗流程 — 經 WebSearch 查詢 Cisco Community 與 NetAcad 教學摘要（https://www.cisco.com/ ；未在實機 PT 環境逐一執行，實際介面按鈕依 PT 版本為準）。
- IP 規劃（`192.168.10.0/24`、`192.168.20.0/24`）已用 `python3 -I` `ipaddress` 模組驗算。
