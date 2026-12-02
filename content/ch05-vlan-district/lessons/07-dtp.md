---
id: ch05-l07
title: DTP：交換器之間的「自動結盟」協定
days: [19]
videos: [JtQV_0Sjszg, ngTns2vF_44]
exam: []
xp: 10
---

> **考綱註記：背景知識，不在考綱明列範圍。** CCNA 200-301 v1.1 的考綱沒有單獨列出 DTP（Dynamic Trunking Protocol，動態主幹協定）；它是 2020 年改版（v1.0）之前的舊考點。但 2.2 的 trunk 設定題與實務排錯仍會碰到它（例如「為什麼我沒設 trunk 卻變 trunk」），所以要懂；只是不要把它當成必考重點。（考綱以 Cisco 官方 Exam Topics 為準，開考前請再核對最新版。）

## 故事鉤子

住宅區的新交換器剛插上線，沒有人下 `switchport mode trunk`，兩台交換器卻自己變成 trunk 了！Rooty 皺眉：「誰讓它們私下結盟的？」叮！Switchy 小聲：「呃……是 DTP。它們自己用 Cisco 的協商協定配對成功了。」

## 比喻

DTP 像**兩個人約定要不要握手**：
- `dynamic desirable` = 主動伸手：「我想握手（當 trunk），你呢？」
- `dynamic auto` = 手放著不動：「你伸手我就握。」
- `trunk` = 我已經決定握手，但還是會對你伸手問一聲（仍送 DTP 訊息）。
- `access` = 手插口袋：「別找我，我不握。」

兩個「手放著不動」的人站在一起？沒人伸手，就不會握手（兩端都變 access）。

（比喻在此為止：真實的 DTP 是交換器之間定期送 DTP frame 的協定，而且只在兩端都是支援 DTP 的設備時才有用；PC 和路由器根本不會回應。）

## 正式說明

- **DTP（Dynamic Trunking Protocol）**：**Cisco 私有**，讓兩台 Cisco 交換器自動協商介面要當 access 還是 trunk。在 Catalyst 2960 這類交換器上，**預設的 switchport mode 是 `dynamic auto`**，也就是 DTP 預設是開著的。
- 設定介面模式的指令：
  - `switchport mode access`：固定是 access（`show interfaces switchport` 會顯示 `Negotiation of Trunking: Off`）。
  - `switchport mode trunk`：固定是 trunk，但**仍會送 DTP frame**，除非再加 `switchport nonegotiate`。
  - `switchport mode dynamic desirable`：主動嘗試成為 trunk。
  - `switchport mode dynamic auto`：被動，對方主動才會變 trunk。
- `switchport nonegotiate`：不送 DTP frame。**只能用在 access 或 trunk 模式**；在 dynamic auto／desirable 下輸入會被拒絕（要先設成 access 或 trunk）。
- **預設值**：Catalyst 2960 與 3560 的預設是 `dynamic auto`。較舊的平台預設值可能不同（我們沒找到可靠官方文件列出哪些舊型號預設 desirable），所以別背「舊款一定 desirable」，要看該平台文件；實務上「某一端被設過 desirable」是意外形成 trunk 的常見原因。
- DTP 只能與**支援 DTP 的 Cisco 交換器**協商；PC、路由器、非 Cisco 設備不講 DTP。所以 router-on-a-stick 的交換器端一定要**手動** `switchport mode trunk`。
- 在同時支援 ISL（Inter-Switch Link，Cisco 舊的 trunk 封裝）與 802.1Q（`dot1q`）的舊平台上，介面預設是 `switchport trunk encapsulation negotiate`，DTP 也會協商封裝；2960 只支援 `dot1q`，沒有這條指令。
- **安全建議**：DTP 可被攻擊者利用（偽裝成 trunk 取得所有 VLAN 的流量，稱為 VLAN hopping 的一種手法）。對外或接用戶的埠要手動設成 access，交換器之間手動設 trunk，並加 `nonegotiate`。

### DTP 結果表（兩端的 administrative mode → 實際 operational mode）

| 這端 \ 對端 | dynamic auto | dynamic desirable | trunk | access |
|---|---|---|---|---|
| **dynamic auto** | access | **trunk** | **trunk** | access |
| **dynamic desirable** | **trunk** | **trunk** | **trunk** | access |
| **trunk** | **trunk** | **trunk** | **trunk** | 設定衝突（不要這樣設） |
| **access** | access | access | 設定衝突（不要這樣設） | access |

規則簡化：**auto 只會被動回應；auto + auto = access；desirable 與 trunk 會「拉」對端變 trunk（對端是 auto／desirable／trunk 時）；任一端 access → 不會形成 trunk。**

## 指令與輸出

```
SW1(config)# interface gigabitEthernet 0/1
SW1(config-if)# switchport mode dynamic desirable
SW1(config-if)# end
SW1# show interfaces gigabitEthernet 0/1 switchport
Name: Gi0/1
Switchport: Enabled
Administrative Mode: dynamic desirable
Operational Mode: trunk
Administrative Trunking Encapsulation: dot1q
Operational Trunking Encapsulation: dot1q
Negotiation of Trunking: On
Access Mode VLAN: 1 (default)
Trunking Native Mode VLAN: 1 (default)
...
```

- **Administrative Mode** = 你設定的；**Operational Mode** = 實際運作結果（`trunk` 或 `static access`）。
- `static access` 就是固定在單一 VLAN 的 access 埠。
- `Negotiation of Trunking: On` 表示該埠會送 DTP frame；access 模式或加了 `nonegotiate` 則是 `Off`。

對端是 `switchport mode access` 時：

```
SW1# show interfaces gigabitEthernet 0/1 switchport
Administrative Mode: dynamic desirable
Operational Mode: static access
```

最佳實務（手動 trunk + 關 DTP）：

```
SW1(config-if)# switchport mode trunk
SW1(config-if)# switchport nonegotiate
SW1# show interfaces gigabitEthernet 0/1 switchport
Administrative Mode: trunk
Operational Mode: trunk
Negotiation of Trunking: Off
```

`show interfaces trunk` 的 `Mode` 欄顯示的是該埠**設定的模式**：手動 trunk 顯示 `on`，dynamic 設定則顯示 `auto` 或 `desirable`。

> **Packet Tracer 備註：** Packet Tracer 的 2960 支援 `dynamic auto／desirable`、`switchport mode trunk` 與 `switchport nonegotiate`（我們未能從官方文件逐字確認，請在你的版本上實測）。輸出的某些欄位與真機可能略有差異。

## 考試會怎麼考

（再提醒：DTP 不在考綱明列範圍，下面是「遇到 trunk 題時可能順帶出現」的重點。）

1. **雙方模式組合 → 結果**：`auto + auto = access`、`desirable + auto = trunk`、`access + 任何 dynamic = access`。
2. **陷阱**：`switchport mode trunk` **不會**停止 DTP；要再加 `switchport nonegotiate`。
3. **陷阱**：接路由器（ROAS）、PC、伺服器的埠不會靠 DTP 形成 trunk，必須手動設定。
4. **陷阱**：`nonegotiate` 不能直接用在 dynamic 模式。
5. 與 VTP 一樣，DTP 是 Cisco 私有、屬於背景知識；考試重點是**手動設定 trunk**（見 lesson 04）。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| DTP (Dynamic Trunking Protocol) | 動態主幹協定 | A Cisco-proprietary protocol that lets switches negotiate whether a port is access or trunk. |
| dynamic desirable | 主動協商 | The port actively tries to form a trunk. |
| dynamic auto | 被動協商 | The port forms a trunk only if the neighbor actively asks. |
| `switchport nonegotiate` | 停止送 DTP | Stops the interface from sending DTP negotiation frames; valid only in access or trunk mode. |
| administrative mode / operational mode | 設定模式／實際模式 | The configured mode versus the mode actually in use. |
| static access | 靜態存取 | An access port that stays in one configured VLAN. |

## 記憶口訣

**「desirable 主動追，auto 被動等，trunk 強勢，access 拒絕；兩個被動 = 沒故事。」**

## Check-in

**Q1.** SW1 Gi0/1 is set to `dynamic auto` and SW2 Gi0/1 is set to `dynamic auto`. What is the operational mode of the link?
A. trunk　B. static access　C. dynamic desirable　D. The ports err-disable

**Q2.** Which two commands make an interface always a trunk and stop it from sending DTP frames? (Choose two.)
A. `switchport mode trunk`　B. `switchport mode dynamic desirable`　C. `switchport nonegotiate`　D. `switchport mode access`

**Q3.** A port on SW1 is `dynamic auto` and the port on SW2 was previously configured as `dynamic desirable`. Nobody configured a trunk. What happens?
A. Both ports stay access　B. A trunk forms　C. A configuration conflict is reported　D. SW2 shuts down the port

<!-- AI-ONLY -->
**Q1 答案：B。** 兩端都是被動（auto），沒人發起，operational mode 為 static access。A 錯：需要一端 desirable 或 trunk。
中文大意：兩端都設 dynamic auto，實際模式是什麼？

**Q2 答案：A、C。** `switchport mode trunk` 固定成 trunk，`nonegotiate` 停止送 DTP；B 仍會協商，D 是 access。
中文大意：哪兩個指令讓介面固定為 trunk 且不送 DTP？

**Q3 答案：B。** auto + desirable = trunk。這就是意外形成 trunk 的典型原因，也是建議手動設定的理由。
中文大意：一端 auto、另一端 desirable，沒人設 trunk，結果？
答錯補救：用「握手」比喻讓玩家自己推演每一格。
<!-- /AI-ONLY -->

## 來源

- Cisco Catalyst 2960 Command Reference（`switchport nonegotiate`：不送 DTP、僅適用 access／trunk，在 dynamic 模式下報錯）— 經 WebSearch 摘要取得，原文以 cisco.com 為準。
- DTP 預設 `dynamic auto`（2960／3560）、各模式結果：Cisco Networking Academy 課程教材 https://courses.cs.ut.ee/all/MTAT.08.003/mat/2mrs/course/module3/3.2.3.2/3.2.3.2.html ；Cisco Community 討論（矩陣，屬二手來源）https://community.cisco.com/t5/switching/dynamic-trunking-protocol-modes-please-answer/m-p/1940929/highlight/true
- 考綱：Cisco CCNA 200-301 v1.1 Exam Topics（2.3 為 CDP 與 LLDP；DTP／VTP 未列）— https://learningcontent.cisco.com/documents/200-301-CCNA-v1.0.pdf 、https://studylib.net/doc/27722133/200-301-ccna-v1.1 （二手轉載，請以 Cisco 官網最新版為準）
- 未能驗證並已刪除：DTP frame 走 native VLAN、「舊款交換器預設 desirable」的具體型號。
