---
id: ch05-l07
title: DTP：交換器之間的「自動結盟」協定
days: [19]
videos: [JtQV_0Sjszg, ngTns2vF_44]
exam: [2.2]
xp: 10
---

## 故事鉤子

住宅區的新交換器剛插上線，沒有人下 `switchport mode trunk`，兩台交換器卻自己變成 trunk 了！Rooty 皺眉：「誰讓它們私下結盟的？」叮！Switchy 小聲：「呃……是 DTP。它們自己用 Cisco 的『交友軟體』配對成功了。」

## 比喻

DTP 像**交友軟體上的配對**：
- `dynamic desirable` = 主動送出愛心「我想當 trunk，你呢？」
- `dynamic auto` = 被動型：「你要是主動追我，我就答應。」
- `trunk` = 直接宣告「我就是 trunk」，但仍會偷偷發送配對訊息。
- `access` = 「別找我，我只想當 access。」

兩個「被動型」湊在一起？沒人主動，什麼都不會發生（變成 access）。

## 正式說明

- **DTP（Dynamic Trunking Protocol，動態 trunk 協定）**：**Cisco 私有**，讓**兩台 Cisco 交換器**自動協商介面要當 access 還是 trunk。**預設在所有交換器介面上啟用**。
- 設定介面模式的指令：
  - `switchport mode access`：永遠是 access，**同時關閉 DTP**。
  - `switchport mode trunk`：永遠是 trunk，但**仍會送 DTP frame**（除非加 `nonegotiate`）。
  - `switchport mode dynamic desirable`：主動嘗試成為 trunk。
  - `switchport mode dynamic auto`：被動，對方主動才會變 trunk。
- **預設值**：**舊款**交換器預設 `dynamic desirable`；**新款**預設 `dynamic auto`。
- `switchport nonegotiate`：停止送 DTP frame（用在 trunk 或 dynamic 之外；對 access 不必，因為 access 本來就不送）。
- DTP 只會跟 **Cisco 交換器**協商；**接路由器、PC 時不會形成 trunk**。所以 router-on-a-stick 的交換器端一定要**手動** `switchport mode trunk`。
- **安全建議**：DTP 可被攻擊者利用，所有埠都應該手動設成 access 或 trunk，並關閉 DTP。
- 在支援 ISL 與 dot1q 的舊交換器上，DTP 也會協商封裝（預設 `switchport trunk encapsulation negotiate`；兩邊都支援 ISL 時 **ISL 優先於 dot1q**）。DTP frame 在 dot1q 時走 native VLAN（預設 VLAN 1）。

### DTP 結果表（兩端的 administrative mode → 實際 operational mode）

| 這端 \ 對端 | dynamic auto | dynamic desirable | trunk | access |
|---|---|---|---|---|
| **dynamic auto** | access | **trunk** | **trunk** | access |
| **dynamic desirable** | **trunk** | **trunk** | **trunk** | access |
| **trunk** | **trunk** | **trunk** | **trunk** | 設定衝突（misconfig） |
| **access** | access | access | 設定衝突（misconfig） | access |

規則簡化：**只要有一端是 desirable 或 trunk，對端不是 access 就會變 trunk；兩端都 auto → access；任一端 access → 不會形成 trunk。** trunk 對 access 是兩端各做各的，流量不通，千萬不要在實務這樣設。

## 指令與輸出

```
SW1(config)# interface gigabitEthernet 0/0
SW1(config-if)# switchport mode dynamic desirable
SW1(config-if)# end
SW1# show interfaces gigabitEthernet 0/0 switchport
Name: Gi0/0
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
- `static access` 就是「固定在單一 VLAN 的 access 埠」（另有 dynamic access 由伺服器依 MAC 分配 VLAN，CCNA 不考）。
- `Negotiation of Trunking: On` 表示該埠在送 DTP frame；access 模式或加了 `nonegotiate` 就是 `Off`。

對端是 `switchport mode access` 的情況：

```
SW1# show interfaces gigabitEthernet 0/0 switchport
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

也可以用 `show interfaces trunk` 的 `Mode` 欄看：手動 trunk 顯示 `on`；由 DTP 協商成 trunk 的埠，Mode 欄會顯示它的 dynamic 模式（`desirable` 或 `auto`）。

## 考試會怎麼考

1. **雙方模式組合 → 結果**（拖拉題）：背上面的表。重點：`auto + auto = access`、`desirable + auto = trunk`、`access + 任何 dynamic = access`、`trunk + access = 設定衝突`。
2. **陷阱**：`switchport mode trunk` **不會**停止 DTP；要再加 `switchport nonegotiate`。`switchport mode access` 則會關閉 DTP。
3. **陷阱**：接路由器（ROAS）、PC、伺服器的埠 DTP 不會成功，必須手動設定 trunk。
4. 新舊款預設不同：舊款 `dynamic desirable`、新款 `dynamic auto`。經典題：換上一台舊交換器後，兩台意外形成 trunk。
5. DTP 與 VTP 都是 **Cisco 私有**，CCNA 200-301 考綱已移除，但考試仍可能出現基礎題。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| DTP (Dynamic Trunking Protocol) | 動態主幹協定 | A Cisco-proprietary protocol that lets switches negotiate whether a port is access or trunk. |
| dynamic desirable | 主動協商 | The port actively tries to form a trunk. |
| dynamic auto | 被動協商 | The port forms a trunk only if the neighbor actively asks. |
| `switchport nonegotiate` | 停止送 DTP | Stops the interface from sending DTP negotiation frames. |
| administrative mode / operational mode | 設定模式／實際模式 | The configured mode versus the mode actually in use. |
| static access | 靜態存取 | An access port that belongs to one VLAN that does not change unless reconfigured. |

## 記憶口訣

**「desirable 主動追，auto 被動等，trunk 強勢，access 拒絕；兩個被動 = 沒故事。」**

## Check-in

**Q1.** SW1 Gi0/1 設 `dynamic auto`，SW2 Gi0/1 設 `dynamic auto`。兩端的 operational mode 是什麼？

**Q2.** 你想讓 SW1 Gi0/1 永遠是 trunk，而且完全不送 DTP frame。要下哪兩條指令？

**Q3.** 一台新交換器（預設 dynamic auto）接上一台剛 reset 的舊交換器（預設 dynamic desirable），沒人設任何指令，結果會如何？

<!-- AI-ONLY -->
**Q1 答案**：兩端都是 static access（VLAN 1）。兩個被動型湊在一起不會形成 trunk。
**Q2 答案**：`switchport mode trunk` + `switchport nonegotiate`。
**Q3 答案**：會形成 trunk（auto + desirable = trunk）。這就是意外形成 trunk 的典型原因，也是建議手動設定的理由。
答錯補救：用交友軟體比喻讓玩家自己推演每格。
<!-- /AI-ONLY -->
