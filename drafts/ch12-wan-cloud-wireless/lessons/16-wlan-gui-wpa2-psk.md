---
id: ch12-l16
title: 用 GUI 建立 WLAN：WPA2-PSK、QoS 與 CPU ACL
days: [58]
videos: [r9o6GFI87go, Il8ev78fcqw]
exam: [2.9, 5.10]
xp: 10
---

# 用 GUI 建立 WLAN：WPA2-PSK 實戰

## 故事鉤子

叮！Rooty 說：「CCNA 考試要你用**滑鼠**設定無線網路，不是用指令。你得知道每個選項藏在哪個頁籤，考試只會給你截圖。」

## 比喻

叮！建立 WLAN 像**填一張新店開業申請表**：①先取名字（Profile name / SSID）②指定店面要用哪棟大樓的哪一層（Interface → VLAN）③設定保全方式（Security）④決定店裡的優先服務等級（QoS）⑤最後**記得打開營業中的招牌（Enabled）**。

## 正式說明

### 步驟一：先建 Dynamic Interface

路徑：**Controller → Interfaces → New**。

| 欄位 | internal | guest |
|---|---|---|
| Interface Name | internal | guest |
| VLAN ID | 100 | 200 |
| IP address / mask | 10.0.0.10 / 255.255.255.0 | 10.1.0.10 / 255.255.255.0 |
| Gateway | 10.0.0.1 | 10.1.0.1 |
| DHCP server | 10.0.0.1 | 10.1.0.1 |
| Port Number | 實際連接的 port（例：1） | 同左 |

### 步驟二：建立 WLAN

路徑：**WLANs → Create New → Go**。

1. **Type**：WLAN（一般 WLAN；還有 Guest LAN 類型）。
2. **Profile Name**（最多 32 字元，WLC 內部識別用；通常與 SSID 相同，但不必相同）、**SSID**、**ID**（WLAN 的唯一編號）。
3. Apply 之後到 **General** 頁籤：
   - **Status → Enabled**（最容易忘！）
   - **Interface/Interface Group** 選 `internal`（預設是 management，**要改掉**）。

### 步驟三：Security 頁籤（WPA2-PSK，CCNA 要會）

- **Layer 2 Security**：選 **WPA+WPA2**。
- **WPA2 Policy** 勾選，加密選 **AES**（= CCMP）。
- **Auth Key Mgmt**：取消 802.1X，改勾 **PSK**。
- PSK 格式可選 **ASCII** 或 **Hex**；ASCII 密碼至少 **8 個字元**，不足會報錯。
- 這台示範的 WLC 不支援 WPA3；Layer 2 還有 WEP、802.1X 等選項。

### 其他頁籤（認識即可）

| 頁籤 | 內容 |
|---|---|
| **Layer 3** | **Web Policy**：**Authentication**（輸入帳密）、**Passthrough**（按同意即可）、conditional/splash web redirect（還需搭配 802.1X） |
| **AAA Servers** | 設定 RADIUS；只用 PSK 就不必設 |
| **QoS** | 預設 **Silver（best effort）**。**Platinum**：語音；**Gold**：視訊；**Silver**：一般；**Bronze**：背景流量（最低） |
| **Advanced** | 最大 client 數（0 = 不限）、FlexConnect 等 |

### 其他 WLC 功能

- **Monitor → Clients**：看已連線 client 的 IP、AP、SSID。
- **Wireless**：已加入的 AP 清單；點進 AP 可改 **AP Mode**（Local、FlexConnect、Monitor、Rogue Detector…）。
- **Management**：看到 SNMP、Syslog、HTTP/HTTPS、Telnet/SSH 的啟用狀態。**Telnet 不安全，保持關閉**；**Management via Wireless** 預設關閉，開啟後無線 client 也能管 WLC。
- **Security → Access Control Lists**：建立 ACL（序號、來源/目的 IP、協定、DSCP、方向…）；**CPU ACLs** 把 ACL 套用到「**進出 WLC CPU 的流量**」（限制誰能 SSH/HTTP/SNMP 到 WLC），**不影響穿越 WLC 的使用者流量**。
- **Monitor → Statistics → AP Join**：AP 加入失敗時的除錯畫面（含 last unsuccessful attempt 原因）。

### 驗證：Client 連線

Client 端設定：SSID = `internal`、驗證 = **WPA2-PSK**、輸入 passphrase。成功後會從對應 VLAN 的 DHCP pool 取得 IP（真機如此；Packet Tracer 的模擬有時會誤拿到管理 VLAN 的 IP，屬於模擬器限制）。

```
  [Phone] ~~SSID internal~~ [AP] ══CAPWAP══ [WLC: internal dynamic interface]
                                                      │ VLAN 100
                                                    [SW1 SVI 10.0.0.1]
```

## 考試會怎麼考

1. **建立 WLAN 時最先填什麼？** Profile name（一開始的畫面依序是 Type → Profile Name → SSID → ID，最先動手的是 Profile Name）。
2. **視訊用哪個 QoS 等級？** Gold（語音 Platinum、一般 Silver、背景 Bronze）。
3. **Web authentication 是哪一層的安全設定？** Layer 3。
4. **WPA2-PSK 在 GUI 要做什麼？** Layer 2 選 WPA+WPA2、勾 WPA2 + AES、Auth Key 勾 PSK 並輸入密碼（至少 8 字元）。
5. **陷阱**：建好 WLAN 沒啟用（Status）、沒有改掉預設的 management interface，都會導致 client 連不上或進錯 VLAN；CPU ACL 只管送到 WLC 的流量。

## 記憶口訣

- QoS 四級：**「白金語音、黃金視訊、白銀一般、青銅背景」**（Platinum voice、Gold video、Silver best-effort、Bronze background）。
- GUI 三問：**開了嗎？(Enabled) 綁對 interface 嗎？(Dynamic) 密碼 ≥ 8 嗎？(PSK)**

## Check-in

1. 要把視訊會議流量的優先權調高，WLAN 的 QoS 要選哪一級？
2. WLAN 建好了、client 也連得上，卻拿到管理網段的 IP，最可能漏做什麼？
3. CPU ACL 會不會影響員工透過 WLC 上網的流量？

<!-- AI-ONLY -->
1. Gold。
2. 沒有把 WLAN 的 Interface 從 management 改到對應的 dynamic interface（internal/guest）。（若是 Packet Tracer，也可能是模擬器限制。）
3. 不會。CPU ACL 只限制「送給 WLC 本身」的管理流量（SSH、HTTP、SNMP 等）。
<!-- /AI-ONLY -->
