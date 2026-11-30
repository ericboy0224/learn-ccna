---
id: ch11-l04
title: Port Security 基礎：誰能插進這個孔？
days: [49]
videos: [sHN3jOJIido]
exam: [5.7]
xp: 10
---

# Port Security 基礎：誰能插進這個孔？

## 故事鉤子

Hex 的第一步棋很土：趁午休，把一台自己的筆電插進會議室牆上的網路孔，立刻就取得了公司內網的位址。Rooty 看完監視紀錄，淡淡地說：「交換器上每一個孔，都該知道『誰有資格用我』。」Switchy 舉手：「這招我會！」

## 比喻

叮！Port security 像社區停車場的「車牌辨識柵欄」。每個車位（switch port）登記了允許的車牌（source MAC address）與最多可停幾台（maximum）。不認識的車開進來，柵欄會依照你的設定：直接把車位封鎖（shutdown）、拒絕那台車並登記違規（restrict），或默默不理它（protect）。比喻在此為止：實際上交換器檢查的是 frame 的 source MAC，MAC 可以偽造，所以它不是絕對安全的柵欄。

## 正式說明

**Port security** 是 Cisco 交換器的功能，**依介面設定**，控制兩件事：
1. **哪些**來源 MAC 位址可以進來。
2. **最多幾個**來源 MAC 位址可以進來。

這些被允許的位址叫 **secure MAC address**，來源有兩種：手動設定（static），或交換器動態學到。

**重點預設值**（只打 `switchport port-security`）：
- Maximum = **1** 個 MAC。
- 沒手動設定，就把「第一個進來的 MAC」當作合法。
- 違規動作（violation mode）= **shutdown**。
- Aging time = 0（不會過期）。

**前提**：介面必須是靜態 **access** 或 **trunk**。預設的 `dynamic auto` 會被拒絕：

```
Switch(config-if)# switchport port-security
Command rejected: GigabitEthernet0/1 is a dynamic port.
```

**三種 violation mode：**

| 模式 | 丟棄違規流量 | 介面關閉（err-disabled） | 產生 syslog / SNMP | 違規計數 |
|---|---|---|---|---|
| **shutdown**（預設） | 是 | **是** | 是（只在關閉那一次） | 設為 1（重新啟用後歸零） |
| **restrict** | 是 | 否 | 是（每次違規） | 每個違規 frame +1 |
| **protect** | 是 | 否 | **否** | **不增加** |

**為什麼要用？**
1. 防止「陌生裝置插上來」。但注意 MAC 位址可以偽造，所以不是完美防線。
2. 更實用的是**限制數量**：像 DHCP 耗盡攻擊用上千個偽造 MAC，會同時灌爆 DHCP 位址池，也會塞滿交換器的 MAC 位址表。表一滿，交換器沒法再學習，就把收到的 frame 全部 flood。限制每個孔的 MAC 數就能擋住。

**要多留幾個 MAC 的情境**：IP 電話後面再串一台 PC，電話與 PC 各用自己的 MAC，所以 maximum 至少要 2。允許的 MAC 也可以「一部分手動、一部分動態學」混用。

## 指令與輸出

```
Switch(config)# interface GigabitEthernet0/1
Switch(config-if)# switchport mode access
Switch(config-if)# switchport port-security
Switch(config-if)# switchport port-security maximum 1
Switch(config-if)# switchport port-security violation shutdown
```

查看某個介面（PC1 已 ping 過，所以學到了它）：

```
Switch# show port-security interface GigabitEthernet0/1
Port Security              : Enabled
Port Status                : Secure-up
Violation Mode             : Shutdown
Aging Time                 : 0 mins
Aging Type                 : Absolute
SecureStatic Address Aging : Disabled
Maximum MAC Addresses      : 1
Total MAC Addresses        : 1
Configured MAC Addresses   : 0
Sticky MAC Addresses       : 0
Last Source Address:Vlan   : 0050.7966.6801:1
Security Violation Count   : 0
```

換上另一台筆電（MAC 為 0050.7966.6802）之後，交換器會顯示 syslog，介面進入 err-disabled：

```
%PM-4-ERR_DISABLE: psecure-violation error detected on Gi0/1, putting Gi0/1 in err-disable state
%PORT_SECURITY-2-PSECURE_VIOLATION: Security violation occurred, caused by MAC address 0050.7966.6802 on port GigabitEthernet0/1.
%LINEPROTO-5-UPDOWN: Line protocol on Interface GigabitEthernet0/1, changed state to down
%LINK-3-UPDOWN: Interface GigabitEthernet0/1, changed state to down

Switch# show port-security interface GigabitEthernet0/1
Port Security              : Enabled
Port Status                : Secure-shutdown
Violation Mode             : Shutdown
...
Last Source Address:Vlan   : 0050.7966.6802:1
Security Violation Count   : 1

Switch# show interfaces status
Port      Name               Status       Vlan       Duplex  Speed Type
Gi0/1                        err-disabled 1            auto   auto 10/100/1000BaseTX
```

（`show port-security interface` 說 `Secure-shutdown`，`show interfaces status` 說 `err-disabled`，是同一件事的兩種說法。）

總覽所有已啟用的介面：

```
Switch# show port-security
Secure Port  MaxSecureAddr  CurrentAddr  SecurityViolation  Security Action
                (Count)       (Count)          (Count)
--------------------------------------------------------------------
      Gi0/1              1            0                  1         Shutdown
----------------------------------------------------------------------
```

（實機底下還會多兩行系統總量統計，數值依機型而異，這裡省略。）

## 考試會怎麼考

1. **預設值**：啟用後 max = 1、violation = shutdown。
2. **介面模式陷阱**：`dynamic auto` 不能啟用 port security，要先 `switchport mode access`（或 trunk）。
3. **三種模式比較**：只有 shutdown 會讓介面 err-disabled；restrict 與 protect 只丟違規 frame，合法裝置仍可用；**只有 protect 完全沒有 log 也不增加計數**。
4. 看輸出判讀：`Secure-up` 代表功能啟用且介面 up，`Secure-shutdown` 代表已被關掉。
5. 常見陷阱：只拔掉違規裝置，**介面並不會自己恢復**，要 `shutdown` + `no shutdown`，或 errdisable recovery（下一課）。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| Port security | 連接埠安全 | A switch feature that controls which source MAC addresses, and how many, are allowed on an interface. |
| Secure MAC address | 安全 MAC 位址 | A MAC address that is statically configured or dynamically learned on a port-security-enabled port. |
| Maximum | 最大位址數 | The maximum number of secure MAC addresses allowed on the interface; the default is 1. |
| Violation mode | 違規模式 | Determines the action taken when an unauthorized frame enters the interface: shutdown, restrict or protect. |
| shutdown (violation mode) | shutdown 模式 | The default mode; it puts the interface in the err-disabled state. |
| restrict (violation mode) | restrict 模式 | Discards unauthorized traffic, logs a message and increments the violation counter, but the interface stays up. |
| protect (violation mode) | protect 模式 | Silently discards unauthorized traffic: no syslog, no SNMP message, no counter increment. |
| Err-disabled | err-disabled | An interface state in which the port is effectively shut down and sends and receives no traffic. |
| Secure-up / Secure-shutdown | Secure-up / Secure-shutdown | Port status shown by show port-security interface: enabled and up, or disabled by a violation. |
| Dynamic auto restriction | dynamic auto 限制 | Port security cannot be enabled on a dynamic port; the interface must be statically access or trunk. |

## 記憶口訣

違規模式看「**關、記、默**」：shutdown 關門、restrict 記一筆、protect 默默丟。
只有「關」會 err-disabled；只有「默」不留紀錄。

## Check-in

**Q1.** 只輸入 `switchport port-security`，沒有任何其他設定，最多允許幾個 MAC？違規時預設做什麼？

**Q2.** 介面是預設的 `dynamic auto`，輸入 `switchport port-security` 會怎樣？

**Q3.** 哪一種 violation mode 會丟棄違規流量，但**不會**產生 syslog、也不會增加違規計數？

<!-- AI-ONLY -->
**Q1**：1 個；預設 violation = shutdown（介面進入 err-disabled）。
**Q2**：被拒絕，`Command rejected: ... is a dynamic port.`；要先設定 `switchport mode access` 或 `switchport mode trunk`。
**Q3**：protect。
<!-- /AI-ONLY -->
