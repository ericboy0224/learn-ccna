---
id: ch12-l15
title: 蓋一座無線機房：交換器設定、WLC 的 Port 與 Interface
days: [58]
videos: [r9o6GFI87go, Il8ev78fcqw]
exam: [2.7, 2.8, 2.9]
xp: 10
---

# 蓋一座無線機房：交換器與 WLC 基礎

## 故事鉤子

叮！封包城新分公司的 AP 一箱箱拆封。Rooty 把拓樸圖丟給你：「一台交換器、一台 WLC、兩台 AP。交換器怎麼設、WLC 的『port』跟『interface』又差在哪？答錯我就叫你背一整夜 CAPWAP。」

## 比喻

叮！WLC 的 **port（連接埠）** 像大樓的**實體大門與電梯口**（插線的地方）；**interface（介面）** 像大樓裡的**虛擬櫃台**（每個櫃台負責一個部門 VLAN）。在 WLC 世界裡，這兩個詞**不能再混著用**。

## 正式說明

### 拓樸（對應 Day 58 講課）

```
              ┌──────┐   LAG（Gi1/2...）
 [AP1]──┐     │      ├══════════ [WLC1]
 [AP2]──┼─────┤ SW1  │   trunk（VLAN 10/100/200）
 [PC1]──┘     └──────┘
   access ports (VLAN 10)
```

| VLAN | 名稱 | 子網 | 用途 |
|---|---|---|---|
| 10 | management | 192.168.1.0/24 | 管理 WLC、交換器、AP（不綁 SSID） |
| 100 | internal | 10.0.0.0/24 | 綁 SSID `internal` |
| 200 | guest | 10.1.0.0/24 | 綁 SSID `guest` |

- SW1 為每個 VLAN 設 SVI（.1，當預設閘道）；WLC 在各 VLAN 用 .100（或 .10）。
- **AP 接 access port（VLAN 10）**；**只有 WLC 接 trunk**（因為 split-MAC：所有 client 流量都經 CAPWAP 隧道送到 WLC，由 WLC 對應 VLAN）。
- **AP 的電**：靠交換器的 **PoE** 供電，只用一條網路線。
- WLC 與交換器之間可用 **LAG**（等同 EtherChannel，在 WLC 世界叫 LAG）增加頻寬與備援。**WLC 只支援 static LAG，不支援 PAgP/LACP**，所以交換器端要用 `channel-group 1 mode on`。

### 交換器設定

```
SW1(config)# vlan 10
SW1(config-vlan)# name management
SW1(config-vlan)# vlan 100
SW1(config-vlan)# name internal
SW1(config-vlan)# vlan 200
SW1(config-vlan)# name guest
SW1(config-vlan)# exit

! AP 與管理 PC：access port VLAN 10
SW1(config)# interface range fastEthernet 0/6 - 8
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# switchport access vlan 10
SW1(config-if-range)# exit

! 連 WLC 的靜態 LAG
SW1(config)# interface range fastEthernet 0/1 - 2
SW1(config-if-range)# channel-group 1 mode on
SW1(config-if-range)# exit
SW1(config)# interface port-channel 1
SW1(config-if)# switchport trunk encapsulation dot1q
SW1(config-if)# switchport mode trunk
SW1(config-if)# switchport trunk allowed vlan 10,100,200
SW1(config-if)# exit

! SVI 當各子網預設閘道
SW1(config)# interface vlan 10
SW1(config-if)# ip address 192.168.1.1 255.255.255.0
SW1(config-if)# interface vlan 100
SW1(config-if)# ip address 10.0.0.1 255.255.255.0
SW1(config-if)# interface vlan 200
SW1(config-if)# ip address 10.1.0.1 255.255.255.0
SW1(config-if)# exit

! 交換器當 DHCP 與 NTP server
SW1(config)# ip dhcp pool MGMT
SW1(dhcp-config)# network 192.168.1.0 255.255.255.0
SW1(dhcp-config)# default-router 192.168.1.1
SW1(dhcp-config)# option 43 ip 192.168.1.100
SW1(dhcp-config)# exit
SW1(config)# ip dhcp pool INTERNAL
SW1(dhcp-config)# network 10.0.0.0 255.255.255.0
SW1(dhcp-config)# default-router 10.0.0.1
SW1(dhcp-config)# ip dhcp pool GUEST
SW1(dhcp-config)# network 10.1.0.0 255.255.255.0
SW1(dhcp-config)# default-router 10.1.0.1
SW1(dhcp-config)# exit
SW1(config)# ip dhcp excluded-address 192.168.1.1 192.168.1.100
SW1(config)# ntp master
```

> **DHCP option 43**：告訴 AP 「你的 WLC 的 IP 是 192.168.1.100」。AP 和 WLC 在同一個 VLAN 時不用，因為 AP 會**廣播 CAPWAP discovery**，WLC 聽得到；但 WLC 在別的子網、聽不到廣播時就需要 option 43。**考試記：DHCP option 43。**
> 若 `switchport trunk encapsulation dot1q` 在你的交換器型號出現 `Invalid input`，代表該機型只支援 802.1Q，直接略過那一行即可。

### 管理 GUI 與初始設定

- WLC 的 **GUI 只能透過網路（HTTP/HTTPS）**存取，**console 不能開 GUI**。第一次要用 console 跑 **setup wizard** 設定：hostname、帳密、是否 LAG、**management interface**（IP、遮罩、gateway、VLAN ID、DHCP server）、virtual gateway IP、multicast IP、mobility group、第一個 WLAN 的 SSID、RADIUS、**country code**、是否開 802.11 b/a/g 與 auto RF、NTP。
- 實務小插曲：AP 型號字尾（例如 E＝歐洲、A＝北美）代表 **regulatory domain**；WLC 設定的國家 code 若與 AP 的不相容，AP 就無法加入 WLC。
- 瀏覽器連 `https://<WLC 管理 IP>`，憑證警告是因為自簽憑證，在自己的內網可忽略。

### WLC 的 Port（實體）vs Interface（邏輯）

**Port（實體連接埠）：**

| Port | 用途 |
|---|---|
| **Service port** | 專用**帶外（out-of-band）管理**，只支援一個 VLAN，要接交換器的 access port；也用於開機、系統復原 |
| **Distribution system port** | 一般資料流量進出 WLC，通常接交換器 **trunk**；多條可組 **LAG** |
| **Console port** | RJ45 或 USB |
| **Redundancy port** | 兩台 WLC 互連組成 **HA（高可用）** pair（一台 active、一台 standby） |

**Interface（邏輯介面，像交換器的 SVI）：**

| Interface | 用途 |
|---|---|
| **Management interface** | 管理流量：SSH/Telnet、HTTP/HTTPS GUI、RADIUS、syslog、SNMP…；**與 AP 的 CAPWAP 隧道也在這裡** |
| **Redundancy management interface** | 管理 standby WLC |
| **Virtual interface** | 與 client 溝通時使用（轉送 DHCP、web 認證…） |
| **Service port interface** | 綁定 service port，帶外管理 |
| **Dynamic interface** | **把 WLAN 對應到 VLAN**（例：`internal` → VLAN 100） |

## 考試會怎麼考

1. **哪種 port 能用來與另一台 WLC 組 HA？** Redundancy port。
2. **WLC 用哪種 interface 把 WLAN 對應到 VLAN？** Dynamic interface。
3. **WLC 的 LAG 用哪種模式？** `channel-group … mode on`（靜態，不支援 PAgP/LACP）。
4. **哪種 port 可組 LAG 傳資料？** Distribution system port。
5. **陷阱**：**port ≠ interface**。AP 接 access port；DHCP option 43 是告訴 AP 它的 WLC 在哪。

## 記憶口訣

- WLC port 四種：**S-D-C-R**（Service、Distribution、Console、Redundancy）。
- WLC interface：**M-V-D**（Management、Virtual、Dynamic），加上 service-port 與 redundancy 兩個配角。

## Check-in

1. 交換器要和 WLC 組 EtherChannel，該用 `mode active`、`mode desirable` 還是 `mode on`？
2. AP 與 WLC 在不同子網，AP 怎麼知道 WLC 的 IP？
3. 想讓 SSID `guest` 的流量走 VLAN 200，WLC 上要建什麼？

<!-- AI-ONLY -->
1. `mode on`（WLC 只支援靜態 LAG）。
2. DHCP option 43（由 DHCP server 告知 WLC 的 IP）。
3. 一個 dynamic interface（VLAN ID 200，含 IP、遮罩、gateway、DHCP server），再把 `guest` WLAN 綁到這個 interface。
<!-- /AI-ONLY -->
