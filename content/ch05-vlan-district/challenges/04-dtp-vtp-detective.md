---
id: ch05-c04
type: troubleshoot
xp: 30
topics: [dtp, vtp, revision-number, show-interfaces-switchport, show-vtp-status]
---

# 挑戰 4：偵探 Switchy——是誰偷偷結盟？誰蓋掉了 VLAN？

## 任務

兩起案件同時進來。你只能看 show 輸出，不能登入亂改。Rooty：「先讀證據，再下結論，最後才准動手。」

**案件 A：幽靈 trunk。** 備用交換器 SW2 頂替故障的舊 SW2，沒有人設定 trunk，但兩台交換器之間居然變成 trunk。

SW1（新款）：
```
SW1# show interfaces gigabitEthernet 0/1 switchport
Name: Gi0/1
Switchport: Enabled
Administrative Mode: dynamic auto
Operational Mode: trunk
Administrative Trunking Encapsulation: dot1q
Operational Trunking Encapsulation: dot1q
Negotiation of Trunking: On
```
SW2（舊款，剛 reset）：
```
SW2# show interfaces gigabitEthernet 0/1 switchport
Name: Gi0/1
Switchport: Enabled
Administrative Mode: dynamic desirable
Operational Mode: trunk
Administrative Trunking Encapsulation: dot1q
Operational Trunking Encapsulation: dot1q
Negotiation of Trunking: On
```

**案件 B：消失的 VLAN。** 週一早上，所有 VLAN 10/20/30/40 的 PC 都斷線。前一天，維運同仁把一台「舊的實驗室交換器」接上主幹。

SW1（server）：
```
SW1# show vtp status
VTP Domain Name                 : CCNA
VTP Operating Mode              : Server
Maximum VLANs supported locally : 1005
Number of existing VLANs        : 7
Configuration Revision          : 50

SW1# show vlan brief
VLAN Name                             Status    Ports
---- -------------------------------- --------- -------------------------------
1    default                          active    Fa0/1, Fa0/2
99   LAB                              active
220  OLD-LAB                          active
1002 fddi-default                     act/unsup
1003 token-ring-default               act/unsup
1004 fddinet-default                  act/unsup
1005 trnet-default                    act/unsup
```
昨天網路正常時，SW1 的 Configuration Revision 是 5，有 VLAN 10/20/30/40。

## 驗收條件

回答下列問題（每題要說出推理依據，不可只給結論）：

1. 案件 A：為什麼兩端都沒人設 `switchport mode trunk`，卻形成 trunk？根據哪兩個欄位判斷？
2. 案件 A：怎麼修，才能讓這條連線**永遠**是 trunk 且更安全？（寫出指令）
3. 案件 B：根本原因是什麼？為什麼 VLAN 10/20/30/40 會「消失」？
4. 案件 B：為什麼交換器上的 PC 會斷線，而不是只有找不到名稱？
5. 案件 B：這起事故原本可以怎麼避免？（至少兩個方法）
6. 案件 B：復原後，要讓 PC 重新進入 VLAN 10，只靠 VTP 夠嗎？為什麼？

## 提示

**L1（方向）**：案件 A 看「Administrative Mode」的組合；案件 B 看「Revision」誰比較大。

**L2（具體）**：DTP 的組合表中 `dynamic auto` + `dynamic desirable` 的結果是什麼？VTP 比較的是 revision，不是 VLAN 的數量也不是誰比較「正確」。

**L3（近乎答案）**：案件 A 的修復指令有兩條，分別決定模式與是否送 DTP frame。案件 B 的預防要在「接上網路之前」把舊交換器的 revision 歸零，歸零的兩種方式與 domain 和 mode 有關。

## AI-ONLY

<!-- AI-ONLY -->
**案件 A 解答**

1. SW1 `dynamic auto`（被動）+ SW2 `dynamic desirable`（主動）→ DTP 協商成 trunk。判斷依據：兩端 Administrative Mode 是 auto 與 desirable（不是 access），且 `Negotiation of Trunking: On`，Operational Mode 為 trunk。舊款交換器預設 dynamic desirable，新款預設 dynamic auto。
2. 兩端都手動設定並關閉 DTP：
```
SW1(config-if)# switchport mode trunk
SW1(config-if)# switchport nonegotiate
SW2(config-if)# switchport mode trunk
SW2(config-if)# switchport nonegotiate
```
（`switchport mode trunk` 本身不會停止送 DTP frame，要再加 `nonegotiate`。）驗證 `Negotiation of Trunking: Off`。

**案件 B 解答**

3. 那台舊實驗室交換器的 VTP domain 與現網相同（CCNA），而且 revision number 為 50，高於現網的 5。VTP 以 revision 較大者為新；server 也兼 client，所以 SW1 與其他交換器都同步到舊資料庫（VLAN 1/99/220），VLAN 10/20/30/40 被覆蓋掉。
4. VLAN 資料庫裡已經沒有 VLAN 10/20/30/40，原本屬於這些 VLAN 的 access 埠變成 inactive（VLAN 被刪除後埠不會自動回到 VLAN 1），PC 沒有可用的 VLAN。
5. 接上之前先把舊交換器的 revision 歸零：(a) 把 VTP domain 改成沒人使用的名稱；(b) 改成 `vtp mode transparent`。另外長期做法：不使用 VTP，或使用 VTP password 並謹慎管理。
6. 不夠。VTP 只同步 VLAN 資料庫，不會把介面分配到 VLAN；埠要靠 `switchport access vlan 10` 指派（若埠仍記著 VLAN 10，VLAN 重新出現後就會恢復，但要檢查）。

**評分標準**：案件 A 兩題與案件 B 四題各一分，≥5 分過關。答錯回問：「兩個被動的湊在一起會怎樣？revision 是看 VLAN 數量，還是看數字大小？」
<!-- /AI-ONLY -->
