---
id: ch11-c01
title: DHCP 位址池被吃光了？（防守端觀察）
type: scenario
xp: 30
topics: [dhcp-exhaustion, spoofing, port-security, dhcp-snooping, err-disabled]
---

# 挑戰 1：DHCP 位址池被吃光了？

> 這是「防守端」的情境演練：你只負責看證據、做判斷、選防禦，不需要也不會操作任何攻擊工具。

## 任務

Rooty 把一份值班紀錄丟到你桌上：「早上九點開始，新來的同事全都拿不到 IP。Hex 在公告欄留言說『我只是借了一點點位址』。你來判斷是怎麼回事，然後告訴我該怎麼擋。」

English task: *Analyze the router DHCP pool/binding outputs, Windows `ipconfig /all` (APIPA), and switch MAC address table to identify the attack and CIA impact, explain the temporary remediation sequence, and specify the two Layer 2 switch defenses (Port Security and DHCP Snooping) that mitigate it.*

你要回答四個問題：
1. 根據證據，這是哪一種攻擊？打的是 CIA 的哪一項？
2. 為什麼新同事的電腦會出現 `169.254.x.x`？
3. 先怎麼讓城市暫時恢復正常？
4. 長期要在交換器上開哪**兩個**功能來擋？各自怎麼擋？

## 拓樸

```
 [PC1 新同事] ──Fa0/1─┐
                      [SW1]──Gi0/1── Gi0/0 [R1 DHCP 伺服器 192.168.1.1/24]
 [可疑裝置  ] ──Fa0/2─┘
```

R1 的 DHCP 設定：`ip dhcp excluded-address 192.168.1.1 192.168.1.1`，pool 為 192.168.1.0/24。

## 證據

證據 A：R1 的位址池狀態（部分欄位省略）

```
R1# show ip dhcp pool

Pool LAN :
 Total addresses                : 254
 Leased addresses               : 253
 Excluded addresses             : 1
 Pending event                  : none
```

證據 B：R1 的 binding 表，節錄（共 253 筆，每筆的 Hardware address 都不同）

```
R1# show ip dhcp binding
Bindings from all pools not associated with VRF:
IP address          Client-ID/              Lease expiration        Type       State      Interface
                    Hardware address/
                    User name
192.168.1.2         0100.5079.6668.0a      Nov 28 2026 09:03 AM    Automatic  Active     GigabitEthernet0/0
192.168.1.3         013a.5c91.d07e.12      Nov 28 2026 09:03 AM    Automatic  Active     GigabitEthernet0/0
192.168.1.4         0102.7b44.e1c9.50      Nov 28 2026 09:03 AM    Automatic  Active     GigabitEthernet0/0
...
```

證據 C：PC1（Windows）上的 `ipconfig /all`，節錄

```
   DHCP Enabled. . . . . . . . . . . : Yes
   Autoconfiguration IPv4 Address. . : 169.254.37.201(Preferred)
   Subnet Mask . . . . . . . . . . . : 255.255.0.0
```

證據 D：SW1 的 MAC 位址表，節錄

```
SW1# show mac address-table interface FastEthernet0/2
          Mac Address Table
-------------------------------------------

Vlan    Mac Address       Type        Ports
----    -----------       --------    -----
   1    3a5c.91d0.7e12    DYNAMIC     Fa0/2
   1    0a27.b44e.1c95    DYNAMIC     Fa0/2
   1    4e8d.20f3.9a61    DYNAMIC     Fa0/2
...（同一個介面上有成百上千個不同的 MAC）
```

## 驗收條件

用自己的話完整回答四題，要包含：
- 攻擊名稱（含別名）、CIA 項目、以及「為什麼這些 MAC 是偽造的」的推理依據。
- `169.254.0.0/16` 是什麼、為什麼出現。
- 一個能讓 R1 位址池立刻釋放的指令，以及「除非先把可疑裝置移除，否則會再被吃光」的觀念。
- 兩個防禦功能的**名稱**、**關鍵設定指令**、以及各自的運作原理（為什麼能擋）。

English check: *Attack identified as DHCP starvation/exhaustion (DoS impacting Availability), APIPA `169.254.0.0/16` explained, remediation includes disconnecting/shutting down `Fa0/2` before `clear ip dhcp binding *`, and both Port Security (`maximum`) and DHCP Snooping (`limit rate` + uplink `trust`) are configured.*

## 提示

- **L1（方向）**：看證據 D：一個實體介面後面出現了成百上千個來源 MAC，這正常嗎？一個人的電腦會有幾個 MAC？
- **L2（具體）**：這題的兩把鎖，一把鎖「一個介面最多能有幾個 MAC」，另一把鎖「每秒最多能送幾個 DHCP 訊息」。回想本章第 49、50 天。
- **L3（近乎答案）**：第一把是 port security（要記得 `switchport mode access` 在前、`maximum`、`violation`），第二把是 DHCP snooping（`ip dhcp snooping`、`vlan`、`limit rate`）。第三步清理 R1 用 `clear ip dhcp binding *`。其餘細節自己補齊。

## AI-ONLY

<!-- AI-ONLY -->
**標準答案**

1. **DHCP exhaustion（starvation，耗盡）攻擊**，同時是 spoofing（偽造來源 MAC）與 DoS，打的是 **Availability（可用性）**。依據：R1 pool 已全數租出（Leased 253 + Excluded 1 = 254），binding 表每筆 Hardware address 都不同，且 SW1 在**同一個介面 Fa0/2** 上學到成百上千個 MAC，一台正常電腦只會有 1 個（最多電話+PC 的 2 個）。
2. 用戶端 DHCP Discover 得不到 Offer，作業系統會自行指定 **IPv4 link-local 位址 169.254.0.0/16**（APIPA），遮罩 255.255.0.0；這個位址只能在本機網段互通，無法連到閘道與外部。
3. 暫時恢復：先**把 Fa0/2 的可疑裝置拔掉或 `shutdown` 該介面**，再在 R1 執行 `clear ip dhcp binding *`，之後用戶端重新要 IP 就能拿到。若沒先移除，位址池又會被吃光。
4. 兩個功能：
   - **Port security**（擋「MAC 數量」）：`interface FastEthernet0/2` → `switchport mode access` → `switchport port-security` → `switchport port-security maximum 1`（或 2）→ `switchport port-security violation shutdown`。超過 MAC 數量就 err-disabled，所以交換器的 MAC 表也不會被灌滿。
   - **DHCP snooping**（擋「DHCP 訊息速率」與偽造）：`ip dhcp snooping`、`ip dhcp snooping vlan 1`、`interface GigabitEthernet0/1` → `ip dhcp snooping trust`、`interface FastEthernet0/2` → `ip dhcp snooping limit rate 15`（合理值，示例）。再加 `errdisable recovery cause dhcp-rate-limit` 與 `errdisable recovery cause psecure-violation` 讓介面自動恢復。注意：snooping 的 CHADDR 與來源 MAC 比對**擋不住**「兩者都偽造」的耗盡，所以要靠 rate limit。

**完整參考設定（SW1）**
```
SW1(config)# ip dhcp snooping
SW1(config)# ip dhcp snooping vlan 1
SW1(config)# no ip dhcp snooping information option
SW1(config)# interface GigabitEthernet0/1
SW1(config-if)# ip dhcp snooping trust
SW1(config-if)# interface FastEthernet0/2
SW1(config-if)# switchport mode access
SW1(config-if)# switchport port-security
SW1(config-if)# switchport port-security maximum 1
SW1(config-if)# switchport port-security violation shutdown
SW1(config-if)# ip dhcp snooping limit rate 15
SW1(config-if)# exit
SW1(config)# errdisable recovery cause psecure-violation
SW1(config)# errdisable recovery cause dhcp-rate-limit
```

**常見錯誤**
- 答成 DHCP poisoning／冒牌伺服器：該攻擊的重點是「回 Offer 並塞假閘道」，不是把位址池吃光。
- 只答 DHCP snooping 的 MAC/CHADDR 檢查：攻擊者可同時偽造兩者，答案要提 rate limit。
- 在 `dynamic auto` 介面直接下 `switchport port-security`，會得到 `Command rejected: FastEthernet0/2 is a dynamic port.`
- 只拔線不處理 R1 的 binding：位址池仍是滿的。
<!-- /AI-ONLY -->
