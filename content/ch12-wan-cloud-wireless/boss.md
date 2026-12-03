---
id: ch12-boss
title: Boss 戰：Hex 的城際入侵
xp: 150
stages: 4
pass: 全部 4 關通過
---

```
╔═ 第 12 章 · 城際與雲端 · BOSS ═╗
          Hex 的城際入侵
╚════════════════════════════════╝
```

## 劇情

封包城的新分公司今天正式開幕——結果上午九點警報全響：總部與分公司間的隧道斷了、業務部 VLAN 10 跨樓層慢如蝸牛、資料中心機櫃規劃圖被竄改，而且大廳出現了一台自稱 `Corp-WiFi` 的假 AP！

Rooty 把四份報告摔在桌上：「Hex 挑在我們擴張最忙的一天動手。四關全過，把城際網路、雲端機房跟無線基地台全部奪回來。」Switchy 握拳：「叮！這次我們從有線、WAN、雲端一路守到空氣裡！」

**題目與選項為英文（模擬考試）；你的解說可以用中文或英文。**

---

## 關卡 1：Campus & Data Center Architecture Audit

Hex tampered with the campus distribution layer and submitted a bogus data center wiring proposal.

```
  Two-Tier Campus (VLAN 10):
      [D1]═════════[D2]       (L2 trunk between D1 and D2)
        \           /
         \         /          A1 uplink to D2 is Altn/BLK
          [  A1  ]
             │
            PC1 (10.0.10.50, GW 10.0.10.1)
```

Evidence from D1 and D2:
```
D1# show spanning-tree vlan 10 | include root
             This bridge is the root

D2# show standby brief
Interface   Grp  Pri P State   Active          Standby         Virtual IP
Vl10        10   110 P Active  local           10.0.10.2       10.0.10.1
```

**1-1.** Why are VLAN 10 users taking a suboptimal path, and what exact configuration on **D1** (keeping D1 as STP root) aligns HSRP Active with the STP Root Bridge? (D1 currently has default HSRP priority 100 on `interface vlan 10`.)

**1-2.** Hex also proposed connecting Leaf-1 directly to Leaf-2 in the new **spine-leaf** data center to "speed up east-west traffic," and suggested running STP in the **three-tier core layer**. Identify what is wrong with both proposals.

**驗收條件**
- 正確說明次佳路徑（PC1 → A1 → D1 → D2）並寫出 D1 的 HSRP 指令（`priority > 110` 且**必須包含 `preempt`**）。
- 正確指出 spine-leaf（leaf 不可互連，只連所有 spine）與 three-tier core（全 Layer 3，絕不跑 STP）的原則。

**提示**
- L1：STP 與 HSRP 是分開選舉的；spine-leaf 與 three-tier core 各有一條不可破壞的鐵則。
- L2：D2 的 HSRP priority 是 110 且已是 Active，D1 只把 priority 調高還不夠，少了某個關鍵字就搶不回來。
- L3：在 D1 的 `interface vlan 10` 下 `standby 10 priority 120` 與 `standby 10 preempt`。

---

## 關卡 2：WAN Tunnel, VRF & Cloud Rescue

The branch router `R-Branch` cannot establish its GRE tunnel to `R-HQ` (`200.0.0.2`), and the ISP edge router `SPR1` threw an error when adding a second customer.

```
R-Branch# show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0/0   100.0.0.2       YES manual up                    up
Tunnel0                192.168.1.1     YES manual up                    down
```

**2-1.** `R-Branch` has `tunnel source g0/0/0` and `tunnel destination 200.0.0.2`, and the ISP next-hop is `100.0.0.1`. What is the most likely reason `Tunnel0` is `up/down`, and why does the company combine **GRE over IPsec** instead of using GRE alone or IPsec alone?

**2-2.** Choose the correct answer for each cloud / virtualization scenario:
- (a) Running two customers that both use `192.168.1.0/30` on the same physical ISP router without address conflict requires **___** (VLAN / VRF / HSRP).
- (b) Deploying custom company code onto a provider-managed runtime platform without managing the underlying OS or servers is **___** (IaaS / PaaS / SaaS).
- (c) Running isolated apps that share the host OS kernel and start in milliseconds uses **___** (Type 1 VMs / Containers / Type 2 hypervisors).

**驗收條件**
- 指出 `Tunnel0` `up/down` 的最可能原因（缺到達 `200.0.0.2` 的路由，需補 `ip route 0.0.0.0 0.0.0.0 100.0.0.1`），並說明 GRE（支援 multicast/OSPF 但不加密）+ IPsec（加密但傳統僅 unicast）的互補原因。
- (a) `VRF`、(b) `PaaS`、(c) `Containers` 全對。

**提示**
- L1：Tunnel line protocol 起不來，先看路由表能不能到達對端 WAN IP。
- L2：OSPF 用 multicast；GRE 不加密；重疊 IP 在 Layer 3 靠獨立路由表解決。
- L3：2-2 依序對應「切路由器路由表」、「只管自己程式的雲模型」、「共用 Host OS 核心」。

---

## 關卡 3：Defend the Airwaves (RF, CAPWAP & Wireless Security)

Hex deployed a rogue AP in the lobby, and the wireless survey on the 2nd floor shows three adjacent 2.4 GHz APs set to channels **1, 4, and 6**.

**3-1.** Using the classic 22 MHz (DSSS) exam model (`center = 2407 + 5n` MHz, width ±11 MHz), do channels **1 and 4** overlap? By how many MHz? Which three channels should the three adjacent 2.4 GHz APs use instead?

**3-2.** Answer these three wireless architecture & security questions:
- (a) Which two UDP ports do CAPWAP **control** and **data** tunnels use, and which one is encrypted by default?
- (b) Which 802.1X EAP method requires digital certificates on **both** the RADIUS server and every client, versus the method that only requires a certificate on the RADIUS server?
- (c) Which WPA3 feature replaces the legacy WPA2-Personal PSK handshake to defeat offline dictionary attacks and provide forward secrecy, and is PMF optional or mandatory in WPA3?

**驗收條件**
- 算出 channel 1（中心 2412 MHz）與 channel 4（中心 2427 MHz）中心差 15 MHz，重疊 **7 MHz**；指出應改用 **1、6、11**。
- (a) UDP 5246（Control，預設 DTLS 加密）／UDP 5247（Data，預設不加密）；(b) `EAP-TLS` vs `PEAP`；(c) `SAE`、`mandatory`。

**提示**
- L1：重疊寬度公式 = `22 - 5 × |a - b|`；CAPWAP 記口訣「二四六控制、二四七資料」。
- L2：雙向憑證是 EAP-TLS，單邊伺服器憑證是 PEAP；WPA3 Personal 的關鍵字是三個字母。
- L3：`|1 - 4| = 3`，`22 - 15 = 7 MHz`；WPA3 強制啟用 PMF。

---

## 關卡 4：WLC GUI & Switch LAG Final Lockdown

Hex secretly sabotaged the AireOS WLC-2504 WLAN settings and the switch LAG before leaving. Audit the configuration below:

```
WLANs > Edit 'Corp-WiFi' (Target: VLAN 20, WPA2-PSK AES, Voice QoS, Enabled)
  [General]
    Status                       : [ ] Enabled
    Interface/Interface Group    : management
  [Security > Layer 2]
    Layer 2 Security             : WPA+WPA2
    WPA2 Policy                  : [x]    WPA2 Encryption : [x] AES
    Auth Key Mgmt                : [x] 802.1X   [ ] PSK
    PSK Format                   : ASCII  Key: Corp123
  [QoS]
    Quality of Service (QoS)     : Bronze (background)

SW1 (connected to AireOS WLC-2504 distribution system ports):
  interface range fa0/1 - 2
   channel-group 1 mode active
```

**4-1.** Identify **all 6 misconfigurations** (5 in the WLC GUI + 1 on SW1) and provide the exact fix for each.

**4-2.** An engineer asks whether adding a **CPU ACL** on the WLC will block guest users from accessing the corporate file server through the WLC. Answer Yes or No and explain why.

**驗收條件**
- 全部 6 處錯誤與修正值皆正確（`Status: Enabled`、Interface 改為 VLAN 20 的 dynamic interface、`Auth Key Mgmt` 改勾 `PSK`、ASCII PSK 改為 8–63 字元、QoS 改為 `Platinum (voice)`、SW1 LAG 改為 `channel-group 1 mode on`）。
- 正確回答 **No**：CPU ACL 只過濾進出 WLC 本身 CPU 的管理流量，不影響穿越 WLC 的使用者資料流量。

**提示**
- L1：逐欄對照目標需求（VLAN 20、WPA2-PSK、Voice QoS、Enabled），再檢查 AireOS WLC 的 LAG 模式限制。
- L2：ASCII PSK 最短 8 字元；Voice 對應哪種金屬等級？AireOS 支援 LACP 嗎？
- L3：Status、Interface、Auth Key Mgmt、PSK 長度（`Corp123` 只有 7 字元）、QoS（`Platinum`）、SW1 `mode on`。

---

## 通關

```
★ BOSS DEFEATED ★   Hex 的城際入侵
```

Rooty 點點頭：「還行。從交換器、WAN 隧道、雲端到 Wi-Fi，總算守住了。」Switchy 擦汗：「叮！下一站是自動化實驗室——聽說那邊有一百台設備等著我們！」

---

## AI-ONLY

### 關卡 1 答案

中文大意：解釋 VLAN 10 流量繞路原因並寫出讓 D1 成為 HSRP Active 的指令；指出 Hex 對 spine-leaf 與 three-tier core 提案的錯誤。

- 1-1：D1 是 VLAN 10 的 STP Root，A1 通往 D2 的上行線被 STP 封鎖；但 D2 是 HSRP Active，因此 PC1 的封包被迫走 `PC1 → A1 → D1 → (D1↔D2 trunk) → D2 → Internet`，多繞一跳且消耗互連線頻寬。修正指令（在 D1 上，使 priority 高於 110 並啟用 `preempt` 搶回 Active）：
```
D1(config)# interface vlan 10
D1(config-if)# standby 10 priority 120
D1(config-if)# standby 10 preempt
```
- 1-2：
  - Spine-leaf 鐵則：每台 leaf 連到每台 spine，**leaf 不連 leaf**、spine 不連 spine，伺服器只接 leaf；Hex 把 Leaf-1 與 Leaf-2 直連違反架構原則。
  - Three-tier Core 層：目標為純粹高速轉發，**全部為 Layer 3 連線，絕不跑 STP**，也應避免 QoS marking 等耗 CPU 功能。

### 關卡 2 答案

中文大意：診斷 GRE Tunnel0 `up/down` 的原因、解釋 GRE over IPsec 必要原因，並選出 VRF／PaaS／Containers。

- 2-1：`Tunnel0` 為 `up/down` 最常見原因是 `R-Branch` 路由表沒有到達 `tunnel destination`（`200.0.0.2`）的路由（應補上如 `ip route 0.0.0.0 0.0.0.0 100.0.0.1`，且對端也須有回程路由）。純 GRE 支援 multicast（可跑 OSPF）但**完全不加密**；傳統純 IPsec 有加密但**只支援 unicast**，無法傳送 OSPF multicast；兩者結合 **GRE over IPsec** 才能兼顧動態路由與加密安全。
- 2-2：(a) **VRF**（提供獨立 Layer 3 路由表以允許重疊 IP）；(b) **PaaS**（Platform as a Service，客戶只管程式與資料，免管 OS 與伺服器）；(c) **Containers**（共用 Host OS 核心，啟動毫秒級）。

### 關卡 3 答案

中文大意：計算 2.4 GHz channel 1 與 4 的重疊寬度與建議頻道；回答 CAPWAP 埠與加密、EAP-TLS vs PEAP、WPA3 SAE 與 PMF。

- 3-1（已用 `python3 -I` 驗算）：
  - Channel 1 中心 = `2407 + 5×1 = 2412 MHz`（2401–2423 MHz）；Channel 4 中心 = `2407 + 5×4 = 2427 MHz`（2416–2438 MHz）。
  - 兩者中心相距 `5 × |1 − 4| = 15 MHz < 22 MHz`，**有重疊**，重疊寬度 = `22 − 15 = 7 MHz`（2416–2423 MHz）。
  - 三台相鄰 2.4 GHz AP 應改用北美不重疊組合：**1、6、11**。
- 3-2：
  - (a) CAPWAP **Control = UDP 5246（預設 DTLS 加密）**；**Data = UDP 5247（預設不加密，可選 DTLS）**。
  - (b) 雙邊（伺服器 + 每台 client）都需憑證：**EAP-TLS**；僅伺服器需憑證（client 在 TLS 隧道內以帳密如 MS-CHAPv2 驗證）：**PEAP**。
  - (c) **SAE**（Simultaneous Authentication of Equals）；PMF 在 WPA3 為 **mandatory（強制）**（WPA2 才為 optional）。

### 關卡 4 答案

中文大意：找出 AireOS WLC GUI 與交換器 LAG 的全部 6 處設定錯誤並修正，並說明 CPU ACL 是否會擋使用者穿越流量。

- 4-1（全部 6 處）：
  1. `General > Status`：未勾選 → 改為 **Enabled**。
  2. `General > Interface`：停在 `management` → 改為對應 VLAN 20 的 **dynamic interface**。
  3. `Security > Auth Key Mgmt`：勾到 `802.1X` → 取消 802.1X，改勾 **PSK**。
  4. `Security > PSK Key`：`Corp123` 只有 7 個字元 → ASCII PSK 必須為 **8–63 個字元**（或 64 字元 Hex），需換成至少 8 字元的強密碼。
  5. `QoS`：設成 `Bronze (background)` → 語音（Voice）應選 **Platinum (voice)**（Gold 視訊、Silver 一般、Bronze 背景）。
  6. `SW1 LAG`：設成 `mode active`（LACP）→ 傳統 Cisco AireOS WLC 只支援 static LAG，必須改為 **`channel-group 1 mode on`**（新版 Catalyst 9800 IOS-XE 才支援 LACP）。
- 4-2：**No**。WLC 的 **CPU ACL** 只控制「送到或來自 WLC 自身 CPU」的管理平面流量（如 SSH、HTTPS、SNMP），**不會**過濾穿越 WLC 轉送的一般無線使用者資料流量。

### 通關評分

- 4 關全過且未用 L3 → 150 XP；用了 L3 → XP 減半，並將對應主題加入 `weak_topics`。
- 常見弱點標記：STP×HSRP `preempt`、GRE over IPsec 原因、2.4 GHz 頻道重疊計算、CAPWAP 5246/5247、EAP-TLS vs PEAP、AireOS static LAG 與 WLC GUI 預設欄位陷阱。
