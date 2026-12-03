---
id: ch12-l10
title: SSID、BSS、ESS：Wi-Fi 的社區編制與 AP 模式
days: [55]
videos: [zuYiktLqNYQ]
exam: [1.1, 1.11]
xp: 10
---

# SSID、BSS、ESS：Wi-Fi 的社區編制

## 故事鉤子

叮！封包城辦公室一共有 10 台 AP（Access Point，無線存取點），員工抱怨：「我走到走廊就斷線！」Rooty 說：「是你沒設好 **ESS（Extended Service Set，擴充服務集）**，還是 **BSA（Basic Service Area，基本服務區域）** 重疊不夠？先搞清楚這些縮寫再說。」

## 比喻

叮！**SSID** 是社區名稱（「幸福社區」），好懂但可重複；**BSSID** 是每棟大樓的身分證字號（AP radio 的 MAC address），在同一個網路裡不可重複。**BSS** = 一棟大樓與住戶；**ESS** = 同名社區裡好幾棟大樓靠有線走廊相連，你從一棟走到另一棟不必重新辦手續（roaming，漫遊）。

> **比喻在此為止**：真實世界裡 SSID 不要求唯一（兩個不相干的網路也可以取同名，只是不建議）；BSSID 不是誰發的號碼，而是 radio 本身的 MAC address；「有線走廊」在 802.11 裡叫 DS（Distribution System），是上游的有線網路，不是比喻中的一條走廊而已。

## 正式說明

### Service Set（服務集）

同一個**服務集（service set）**內的設備共用同一個 **SSID（Service Set ID，服務集識別碼）**：人類可讀的網路名稱，不要求唯一（但最好唯一）。

| 類型 | 說明 |
|---|---|
| **獨立基本服務集（IBSS，Independent Basic Service Set，又叫 ad hoc）** | 不需要 AP，設備之間**直接**連線；只適合少量設備、短暫用途（例：兩台筆電臨時互傳檔案） |
| **基本服務集（BSS，Basic Service Set，屬於 infrastructure）** | 客戶端透過 **AP** 連線，**客戶之間不直接通訊**，即使彼此在範圍內也要經 AP |
| **擴充服務集（ESS，Extended Service Set，infrastructure）** | 多個 BSS 以**有線網路**相連，共用**同一個 SSID**、各有**不同 BSSID**、使用**不重疊的通道** |
| **網狀基本服務集（MBSS，Mesh Basic Service Set）** | AP 無法拉網路線時用；AP 有**兩個 radio**：一個服務客戶端，一個建立**回傳網路（backhaul）**彼此轉送 |

重要名詞：

- **BSSID（Basic Service Set ID）**：AP 無線電的 **MAC address**，唯一識別一個 BSS。
- **基本服務區域（BSA，Basic Service Area）**：AP 訊號可用的**實體範圍**。BSS 是「一群設備」，BSA 是「一塊區域」。
- **客戶端／工作站（client／station，STA）**：向 BSS 要求 **associate（關聯）** 的無線設備。
- **漫遊（roaming）**：在 ESS 裡從一個 AP 移到另一個 AP 時不必重新連線。相鄰 BSA 要有適度重疊（Cisco Networking Academy 教材寫約 **10–15%**；實務設計指南常建議 15–20%，語音場景更高，以官方設計指南為準），否則移動時會斷線。
- **MBSS**：連到有線網路的 AP 叫 **RAP（Root Access Point，根 AP）**，其他叫 **MAP（Mesh Access Point，網狀 AP）**；有類似動態路由協定的機制決定在 mesh 內走哪條路。

### 無線與有線的橋接：DS 與 VLAN（Virtual LAN）

- 802.11 把上游有線網路稱為**分配系統（DS，Distribution System）**。
- 每個 **SSID（WLAN）對應有線網路的一個 VLAN**。例：「Corp Wi-Fi」→ VLAN 10，「Guest Wi-Fi」→ VLAN 11。
- 一台 AP 可以同時提供多個 WLAN，每個有自己的 SSID 與 **BSSID（通常末位遞增，例如 ...3456 與 ...3457）**，AP 與 switch 之間用 **trunk（802.1Q 幹線，可同時承載多個 VLAN）** 連線，允許 VLAN 10、11。
- 同一台 AP 提供多個 BSS 時，**BSSID 一定要各自唯一**。

```
 [Phone]~~SSID: Corp~~[AP]==trunk(VLAN10,11)==[SW]──[Router]
 [Guest]~~SSID: Guest~┘        Corp→VLAN10  Guest→VLAN11
```

### AP 其他工作模式

| 模式 | 用途 |
|---|---|
| **中繼器模式（repeater）** | 中繼放大，延伸 BSS 範圍。單 radio 必須與 AP 同通道，有效頻寬約**減半**；雙 radio 一邊收一邊用另一個通道轉送，沒有這個缺點 |
| **工作群組橋接器（WGB，Workgroup Bridge）** | AP 當作另一台 AP 的**無線客戶端**，讓有線設備（沒有無線網卡的 PC）能接入無線網路。uWGB（universal WGB，802.11 標準）只橋接一台；Cisco 的 WGB（專屬）可橋接多台有線設備 |
| **戶外橋接（outdoor bridge）** | 以**定向天線**把兩個站點遠距離無線相連；可點對點，或點對多點（hub-and-spoke） |

## 考試會怎麼考

1. **ESS 的敘述正確的是？** 每個 BSS 有唯一 **BSSID**、共用同一個 SSID、可 roaming；相鄰 AP 要用**不重疊通道**。
2. **BSSID 是什麼？** AP 的 radio MAC address。
3. **同一個 AP 提供多個 BSS 時，哪項敘述是錯的？** 「每個 BSS 共用同一個 BSSID」是錯的，BSSID 必須各自唯一。
4. **AP 的主要角色？** 把無線設備接到有線網路（DS）。
5. **陷阱**：BSS ≠ BSA；Mesh 的 RAP 才接有線；IBSS 沒有 AP。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| SSID (Service Set ID) | 服務集識別碼 | A human-readable name that identifies a service set; it does not have to be unique. |
| BSS (Basic Service Set) | 基本服務集 | An infrastructure service set in which clients communicate through an AP, never directly with each other. |
| BSSID | 基本服務集識別碼 | The MAC address of the AP's radio; it uniquely identifies a BSS. |
| BSA (Basic Service Area) | 基本服務區域 | The physical area around an AP where its signal is usable and devices can join its BSS. |
| ESS (Extended Service Set) | 擴充服務集 | Multiple BSSs connected by a wired network, sharing one SSID, with unique BSSIDs and non-overlapping channels. |
| IBSS (ad hoc) | 獨立基本服務集 | A wireless network in which devices connect directly to each other without an AP. |
| Roaming | 漫遊 | Moving between APs in an ESS without having to reconnect. |
| Workgroup bridge (WGB) | 工作群組橋接器 | An AP that acts as a wireless client of another AP so wired devices can join the wireless network. |

## 記憶口訣

- **S**SID 是 **S**ocial（好記名稱），**B**SSID 是 **B**adge（身分證，MAC）。
- Repeater 單 radio：**「邊收邊講，一半頻寬」**。

## Check-in

**Q1.** Three APs in an office are connected to the wired switch network and advertise the same SSID `Corp`. Which service set do they form, and are their BSSIDs identical or unique?
A. IBSS; identical BSSIDs
B. ESS; each AP has a unique BSSID (its radio MAC address)
C. BSS; identical BSSIDs
D. MBSS; no BSSIDs are used

**Q2.** Two wireless laptops are associated with the same infrastructure BSS. When Laptop A sends data to Laptop B, how does the traffic travel?
A. Directly from Laptop A to Laptop B without passing through the AP
B. From Laptop A to the AP, and then from the AP to Laptop B
C. Through an IBSS ad-hoc link only
D. Directly over the wired switch without using RF

**Q3.** A legacy wired printer without a wireless NIC needs to join an existing Wi-Fi network. Which AP operating mode solves this?
A. Repeater mode
B. Workgroup Bridge (WGB) mode
C. Monitor mode
D. IBSS mode

<!-- AI-ONLY -->
**Q1 答案：B。** 中文大意：辦公室三台接有線交換器的 AP 廣播相同 SSID `Corp`，構成哪種 service set？它們的 BSSID 一樣嗎？構成 **ESS（Extended Service Set）**，共用同一個 SSID 但每台 AP 的 radio MAC address（BSSID）必為唯一。
**Q2 答案：B。** 中文大意：同一個 infrastructure BSS 裡的兩台無線筆電互傳資料怎麼走？在基礎架構 BSS 中，client 之間不直接通訊，即使彼此就在旁邊也必須經過 AP 轉送。
**Q3 答案：B。** 中文大意：沒有無線網卡的有線印表機如何接入 Wi-Fi？使用 **Workgroup Bridge（WGB）** 模式：印表機用網路線接上 WGB，再由 WGB 以無線客戶端身分連到 AP（uWGB 僅橋接 1 台，Cisco WGB 可橋接多台）。
<!-- /AI-ONLY -->

## 來源

- CCNA 200-301 v1.1 考綱 1.1.d（Access points）、1.11（SSID、wireless principles）與 2.6（AP modes）— https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）
- IEEE 802.11 Service Sets（IBSS、BSS、ESS、MBSS、BSA、DS、BSSID）與 Cisco Workgroup Bridge／Repeater／Outdoor Bridge 概念 — https://www.cisco.com/ （經 WebSearch 摘要確認，原文未直接開啟）。
