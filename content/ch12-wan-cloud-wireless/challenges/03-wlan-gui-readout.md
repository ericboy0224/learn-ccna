---
id: ch12-c03
type: scenario
xp: 30
topics: [wlc, wlan-gui, wpa2-psk, dynamic-interface, qos, lag]
---

# 挑戰 03：這張 WLAN 設定表哪裡不對？（WLC GUI 欄位判讀）

## 任務

Rooty 把兩張 WLC 的畫面「文字版截圖」推到你面前：「考試只會給你截圖，要你看出哪個欄位不對。新分公司的訪客 Wi-Fi `guest` 設好了，但手機連得上 SSID、拿到的卻是管理網段的 IP，而且有人說密碼存不起來。找出所有問題，並說出該改成什麼。」

English task: *Audit the AireOS WLC GUI configuration (Interfaces, WLAN General, Security Layer 2, QoS) and the switch LAG configuration against the requirements table. Identify all seven misconfigurations, provide the corrected values/commands, and explain why the AP uses an access port while the WLC uses a trunk.*

另外，交換器端也有一個疑點：WLC 與 SW1 之間的 LAG 一直起不來。

## 拓樸

```
 [AP1]──[AP2]──┐ access VLAN 10
               ├── [SW1] ══ LAG (Fa0/1, Fa0/2) ══ [WLC1]
 [Phone] ~~ SSID guest ~~ [AP]
```

需求規格（要達成的目標）：

| 項目 | 需求 |
|---|---|
| SSID / Profile | `guest`，WLC 內部識別名稱也叫 `guest` |
| VLAN / 子網 | VLAN 200，10.1.0.0/24，閘道 10.1.0.1，DHCP server 10.1.0.1 |
| 安全 | WPA2-PSK，AES（CCMP），PSK 為 ASCII |
| QoS | 訪客流量屬於最低優先（background） |
| 狀態 | 必須啟用 |

現況畫面（文字版）：

```
Controller > Interfaces > guest
  Interface Name : guest
  VLAN Identifier: 100
  IP Address     : 10.1.0.10
  Netmask        : 255.255.255.0
  Gateway        : 10.1.0.1
  DHCP server    : 10.1.0.1
  Port Number    : 1

WLANs > Edit 'guest'
  [General]
    Profile Name : guest          SSID : guest        ID : 2
    Status       : [ ] Enabled
    Interface/Interface Group(G) : management
  [Security > Layer 2]
    Layer 2 Security : WPA+WPA2
    WPA Policy       : [ ]       WPA2 Policy : [x]   WPA2 Encryption : [x] AES  [ ] TKIP
    Auth Key Mgmt    : [x] 802.1X   [ ] PSK
    PSK Format       : ASCII      Key: guest1
  [QoS]
    Quality of Service (QoS) : Platinum (voice)
```

SW1 與 WLC 的 LAG 設定：

```
SW1(config)# interface range fastEthernet 0/1 - 2
SW1(config-if-range)# channel-group 1 mode active
```

## 驗收條件

1. 指出 Interfaces 頁的 1 處錯誤，並說出正確值。
2. 指出 WLAN 的 General 頁 2 處錯誤，並說出正確值。
3. 指出 Security 頁的 2 處錯誤（含一個「存檔時會報錯」的欄位），並說出正確值。
4. 指出 QoS 的 1 處錯誤，並說出正確等級。
5. 指出 SW1 的 LAG 設定錯在哪，並寫出正確指令，說明原因。
6. 回答：為什麼 AP 接 access port，只有 WLC 接 trunk？

English check: *All 7 errors (VLAN ID 200, Status Enabled, Interface `guest`, Auth Key Mgmt PSK, ASCII PSK 8–63 chars, QoS Bronze, and switch LAG `channel-group 1 mode on`) are identified and corrected, and split-MAC CAPWAP trunking is explained.*

## 提示

- **L1**：照需求表一列一列對。Interfaces 頁、General 頁、Security 頁、QoS 頁，各自哪個欄位和需求不一樣？
- **L2**：WLAN 一建好，預設 Interface 是什麼？PSK 的最短長度是多少？Auth Key Mgmt 兩個勾選，哪個才是 PSK？WLC 的 LAG 支援哪些協商協定？
- **L3**：看 VLAN Identifier、Status、Interface、Auth Key Mgmt、PSK 長度、QoS 等級、`channel-group` 的 mode 這七個地方。

## AI-ONLY

### 標準答案

| # | 位置 | 現況 | 應改為 | 原因 |
|---|---|---|---|---|
| 1 | Interfaces > guest | VLAN Identifier 100 | **200** | guest 要走 VLAN 200（VLAN 100 是 internal） |
| 2 | WLAN > General | Status 未勾 | **Enabled** | 沒啟用，SSID 不會對外廣播（最容易忘） |
| 3 | WLAN > General | Interface = management | **guest**（對應 VLAN 200 的 dynamic interface） | 預設是 management，client 才會拿到管理網段 IP |
| 4 | Security > Auth Key Mgmt | 802.1X | **PSK**（取消 802.1X） | 需求是 WPA2-PSK；802.1X 需要 RADIUS，這裡沒有 |
| 5 | Security > PSK | `guest1`（6 字元） | **8–63 個 ASCII 字元**（或 64 個 Hex 字元），例如 `guest-wifi-2024` | ASCII PSK 必須為 8–63 字元，小於 8 字元存檔會報錯 |
| 6 | QoS | Platinum | **Bronze**（background） | Platinum 是語音；訪客流量用最低優先 Bronze（預設是 Silver） |
| 7 | SW1 LAG | `mode active` | **`channel-group 1 mode on`** | 傳統 Cisco AireOS WLC 只支援 static LAG，不支援 PAgP / LACP，不能用 `active` / `desirable`（註：新版 Catalyst 9800 IOS-XE 才支援 LACP） |

SW1 正確設定：

```
SW1(config)# interface range fastEthernet 0/1 - 2
SW1(config-if-range)# channel-group 1 mode on
SW1(config-if-range)# exit
SW1(config)# interface port-channel 1
SW1(config-if)# switchport mode trunk
SW1(config-if)# switchport trunk allowed vlan 10,100,200
```

（若機型需要，先加 `switchport trunk encapsulation dot1q`；機型只支援 802.1Q 時會顯示 `Invalid input`，略過即可。）

驗證 LAG（預期輸出，節錄）：

```
SW1# show etherchannel summary
Group  Port-channel  Protocol    Ports
------+-------------+-----------+-----------------------------------------------
1      Po1(SU)           -       Fa0/1(P)    Fa0/2(P)
```

`Po1(SU)`：S = Layer 2、U = in use；成員 `(P)` = bundled in port-channel。Protocol 欄位為 `-` 代表靜態（沒有跑 PAgP / LACP）。

### 驗收 6 的標準說法

這是 split-MAC 架構：AP 與 WLC 之間用 CAPWAP 隧道，所有 client 流量都包在隧道裡送到 WLC，再由 WLC 依 WLAN 的 interface 對應 VLAN。對交換器而言，AP 只是帶一個管理 IP 的終端（access port，例如 VLAN 10 + PoE），所以不需要 trunk；WLC 要同時通往 VLAN 10/100/200，所以接 trunk。

### 常見錯誤

| 錯誤 | 說明 |
|---|---|
| 只把 VLAN ID 改成 200，沒把 WLAN 的 Interface 從 management 改過來 | client 仍拿到管理網段 IP；兩個設定要同時正確 |
| 認為 `mode desirable` 也行 | WLC 只支援 static LAG，兩邊都不能協商 |
| 把 QoS 理解成 Gold | Gold 是 video；訪客用 Bronze；Platinum 是 voice；預設是 Silver |
| 以為 Profile Name 必須等於 SSID | 兩者不必相同（Profile Name 最多 32 字元，WLC 內部識別用），本題只是剛好都叫 guest |
| 用 CPU ACL 擋訪客 | CPU ACL 只管送到 WLC 本身的流量，不影響穿越 WLC 的使用者流量 |

## 來源

- Cisco AireOS WLC GUI（WLAN、QoS 四級、PSK 8–63 ASCII／64 Hex、AireOS static LAG `mode on`）— https://www.cisco.com/ （經 WebSearch 摘要確認）
- `show etherchannel summary` 的 `Po1(SU)` / `(P)` 寫法對照 Cisco：Troubleshoot EtherChannels on Catalyst 9000 Series Switches — https://www.cisco.com/c/en/us/support/docs/switches/catalyst-9300-series-switches/220367-troubleshoot-etherchannels-on-catalyst-9.html （經 WebSearch 摘要確認）
- CCNA 200-301 v1.1 考綱 2.7、2.9、5.10 — https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）。
<!-- /AI-ONLY -->
