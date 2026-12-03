---
id: ch11-c02
title: 守住每一個孔：Port Security 實作
type: cli-sim
xp: 30
topics: [port-security, sticky, violation-modes, err-disabled, errdisable-recovery]
---

# 挑戰 2：守住每一個孔

## 任務

Rooty：「3 台 PC 接在 SW1，SW1 再用一條線接到 SW2。我要你做三件事：(1) SW1 面對 PC 的三個口，只准一個 MAC、違規就關門；(2) SW2 面對 SW1 的上行口，最多 4 個 MAC、違規只記錄不斷線、而且要用 sticky 學；(3) 把違規自動恢復的機制設好。做完，我會當場『換一台電腦』測你。」

English task: *Configure static access ports with Port Security on SW1 (`Fa0/1–3`: max 1, shutdown, aging 60 min) and SW2 (`Gi0/1`: max 4, restrict, sticky MAC learning), enable `errdisable recovery cause psecure-violation` (120s interval), save the sticky config, and verify violation behavior.*

## 拓樸

```
 PC1 0050.7966.6801 ─Fa0/1─┐
 PC2 0050.7966.6802 ─Fa0/2─┤[SW1]Gi0/1 ──── Gi0/1[SW2]Gi0/2 ──── Gi0/0 [R1]
 PC3 0050.7966.6803 ─Fa0/3─┘ SVI VLAN1                                    10.0.0.254/24
                             10.0.0.10/24
 PC1 10.0.0.1/24   PC2 10.0.0.2/24   PC3 10.0.0.3/24（皆在 VLAN 1）
```
初始狀態：所有介面為預設（`dynamic auto`），無 port security。

## 驗收條件

1. SW1 的 Fa0/1–3：靜態 access、啟用 port security、maximum 1、violation shutdown、aging time 60 分鐘。
2. SW2 的 Gi0/1：靜態 access、啟用 port security、maximum 4、violation restrict、sticky 學習。
3. 三台 PC 與 SW1 的 SVI 都 ping 過 R1（10.0.0.254）後，`show port-security interface gi0/1`（SW2）顯示 `Total MAC Addresses : 4`、`Sticky MAC Addresses : 4`。
4. 全域啟用 `psecure-violation` 的自動恢復，間隔 120 秒；用 `show errdisable recovery` 看得到 `psecure-violation Enabled`。
5. 驗證完設定後要存檔，讓 sticky 位址不會在重開機後消失。
6. 觸發測試：把 PC1 換成另一個 MAC 的裝置（0050.7966.6899）→ SW1 的 Fa0/1 進入 `Secure-shutdown`；從 SW1 SVI 之外再多一台新裝置經過 SW2 Gi0/1 → 違規計數增加但介面仍 `Secure-up`。你要能說明兩者為何不同。

English check: *SW1 `Fa0/1–3` show `Secure-up` (shutdown, max 1, aging 60), SW2 `Gi0/1` shows `Total/Sticky MAC Addresses : 4` (restrict), `psecure-violation` recovery is enabled at 120s, config is saved, and `shutdown` vs `restrict` violation behavior is explained.*

## 提示

- **L1**：想想預設 `dynamic auto` 介面能不能直接開 port security？以及三種 violation mode 哪一個會關介面。
- **L2**：先 `interface range fa0/1 - 3`、`switchport mode access`，再 `switchport port-security`；SW2 要用 `maximum 4`、`violation restrict`、`mac-address sticky`；檢查用 `show port-security`、`show port-security interface`、`show port-security address`。
- **L3**：SW1 骨架：`interface range fa0/1 - 3` → `switchport mode access` → `switchport port-security` → `switchport port-security aging time 60`。SW2 骨架：`interface gi0/1` → `switchport mode access` → 三條 port-security 設定（violation、maximum、mac-address sticky）→ `switchport port-security`。全域別忘了 `errdisable recovery ...`，最後 `write memory`。

## AI-ONLY

<!-- AI-ONLY -->
**完整參考設定**

SW1：
```
SW1(config)# interface range FastEthernet0/1 - 3
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# switchport port-security
SW1(config-if-range)# switchport port-security aging time 60
SW1(config-if-range)# end
```
（`maximum 1` 與 `violation shutdown` 是預設，不必輸入，也不會顯示在 running-config。）

SW2：
```
SW2(config)# interface GigabitEthernet0/1
SW2(config-if)# switchport mode access
SW2(config-if)# switchport port-security violation restrict
SW2(config-if)# switchport port-security maximum 4
SW2(config-if)# switchport port-security mac-address sticky
SW2(config-if)# switchport port-security
SW2(config-if)# exit
SW2(config)# errdisable recovery cause psecure-violation
SW2(config)# errdisable recovery interval 120
SW2(config)# end
SW2# write memory
```
SW1 也建議 `errdisable recovery cause psecure-violation`，驗收第 4 點針對全域設定；兩台都做最完整。

**驗證輸出（SW1 Fa0/1，已學到 PC1）**
```
SW1# show port-security interface FastEthernet0/1
Port Security              : Enabled
Port Status                : Secure-up
Violation Mode             : Shutdown
Aging Time                 : 60 mins
Aging Type                 : Absolute
SecureStatic Address Aging : Disabled
Maximum MAC Addresses      : 1
Total MAC Addresses        : 1
Configured MAC Addresses   : 0
Sticky MAC Addresses       : 0
Last Source Address:Vlan   : 0050.7966.6801:1
Security Violation Count   : 0
```

**驗證輸出（SW2 Gi0/1，四個 sticky）**
```
SW2# show port-security interface GigabitEthernet0/1
Port Security              : Enabled
Port Status                : Secure-up
Violation Mode             : Restrict
Aging Time                 : 0 mins
Aging Type                 : Absolute
SecureStatic Address Aging : Disabled
Maximum MAC Addresses      : 4
Total MAC Addresses        : 4
Configured MAC Addresses   : 0
Sticky MAC Addresses       : 4
Last Source Address:Vlan   : 0cab.cd00.0100:1
Security Violation Count   : 0

SW2# show port-security address
               Secure Mac Address Table
-------------------------------------------------------------------
Vlan    Mac Address       Type                          Ports   Remaining Age
                                                                   (mins)
----    -----------       ----                          -----   -------------
   1    0050.7966.6801    SecureSticky                  Gi0/1        -
   1    0050.7966.6802    SecureSticky                  Gi0/1        -
   1    0050.7966.6803    SecureSticky                  Gi0/1        -
   1    0cab.cd00.0100    SecureSticky                  Gi0/1        -
-------------------------------------------------------------------
```
（Last Source 取決於最後一個送出 frame 的來源，上面為 SW1 SVI 最後 ping 的情況。）

**觸發測試輸出**
- SW1 Fa0/1 收到 0050.7966.6899：
```
%PM-4-ERR_DISABLE: psecure-violation error detected on Fa0/1, putting Fa0/1 in err-disable state
%PORT_SECURITY-2-PSECURE_VIOLATION: Security violation occurred, caused by MAC address 0050.7966.6899 on port FastEthernet0/1.
SW1# show port-security interface FastEthernet0/1
Port Status                : Secure-shutdown
Security Violation Count   : 1
```
- SW2 Gi0/1 收到第 5 個 MAC：只丟棄該 frame，`Port Status : Secure-up`，`Security Violation Count` 每個違規 frame 加 1，並出現 `%PORT_SECURITY-2-PSECURE_VIOLATION` log。

**常見錯誤與錯誤輸出**
| 錯誤 | 輸出／結果 |
|---|---|
| 沒先設 access 就開 port security | `Command rejected: FastEthernet0/1 is a dynamic port.` |
| SW2 的 maximum 只設 3 | SW1 SVI 的 MAC 是第 4 個，會被 restrict 丟棄，`Security Violation Count` 增加 |
| 忘了 `write memory` | sticky 位址在 running-config，重開機消失 |
| 只拔掉違規裝置沒重新啟用 | Fa0/1 仍 `err-disabled`；需 `shutdown`/`no shutdown` 或等 recovery |
| 把 recovery 原因打成 `port-security` | `% Invalid input detected`；正確是 `psecure-violation` |

**故障注入清單（供出題者使用）**
1. SW1 Fa0/2 保持 `dynamic auto`（會看到 rejected）。
2. SW2 把 violation 設成 protect（觀察不到 log 與計數）。
3. SW2 sticky 沒開（Configured/Sticky 皆為 0，Total 仍有動態值）。
4. 沒設 errdisable recovery。
<!-- /AI-ONLY -->
