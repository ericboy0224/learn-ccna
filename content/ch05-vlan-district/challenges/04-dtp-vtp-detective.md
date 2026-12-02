---
id: ch05-c04
type: troubleshoot
xp: 30
topics: [dtp, vtp, revision-number, show-interfaces-switchport, show-vtp-status]
---

# 挑戰 4：偵探 Switchy——是誰偷偷結盟？誰蓋掉了 VLAN？

> DTP 與 VTP 屬背景知識，不在 CCNA 200-301 v1.1 考綱明列範圍（見 lesson 07／08）；這個挑戰訓練的是「讀 show 輸出推理」的能力。

## 任務

兩起案件同時進來。你只能看 show 輸出，不能登入亂改。Rooty：「先讀證據，再下結論，最後才准動手。」

**案件 A：幽靈 trunk。** 備用交換器 SW2 頂替故障的舊 SW2，沒有人手動設定 trunk，但兩台交換器之間居然變成 trunk。（SW2 的介面是從別的地方拆來的，之前被設成 dynamic desirable。）

SW1：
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
SW2：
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

**案件 B：消失的 VLAN。** 週一早上，所有 VLAN 10/20/30/40 的 PC 都斷線。前一天，維運同仁把一台「舊的實驗室交換器」（VTP domain 同樣是 CCNA、密碼相同）用 trunk 接上主幹。

SW1（server）：
```
SW1# show vtp status
VTP Domain Name                 : CCNA
VTP Operating Mode              : Server
Maximum VLANs supported locally : 255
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

*Task: Using only the show output, explain why a trunk formed without manual configuration (Case A) and why VLANs 10/20/30/40 disappeared (Case B), then state how to fix and prevent each.*

## 驗收條件

Answer each question and give your reasoning (not only the conclusion):

1. Case A: Which two fields in the output show why a trunk formed although no one configured `switchport mode trunk`?
2. Case A: Which commands make the link a permanent trunk and stop DTP negotiation?
3. Case B: What is the root cause? Why did VLANs 10/20/30/40 disappear?
4. Case B: Why did the PCs lose connectivity?
5. Case B: Name at least two ways to prevent this incident.
6. Case B: After the VLANs are restored, is VTP alone enough to put a PC back in VLAN 10? Why or why not?

**Packet Tracer 備註：** 這個挑戰以讀輸出為主，不需要 Packet Tracer。若想自己重現：PT 的 Catalyst 2960 支援 DTP 模式與 VTP v1／v2（server／client／transparent）；VTP v3 在舊版 PT 不支援。`show vtp status` 與 `show interfaces switchport` 的欄位排版與真機略有不同，請自行在你的版本實測。

## 提示

**L1（方向）**：案件 A 看「Administrative Mode」的組合；案件 B 看「Revision」誰比較大。

**L2（具體）**：DTP 的組合表中 `dynamic auto` + `dynamic desirable` 的結果是什麼？VTP 比較的是 revision，不是 VLAN 的數量，也不是誰比較「正確」。

**L3（近乎答案）**：案件 A 的修復指令有兩條，分別決定模式與是否送 DTP frame。案件 B 的預防要在「接上網路之前」把舊交換器的 revision 歸零，歸零的方式與 domain 和 mode 有關。

## AI-ONLY

<!-- AI-ONLY -->
**案件 A 解答**

1. SW1 `dynamic auto`（被動）+ SW2 `dynamic desirable`（主動）→ DTP 協商成 trunk。依據：兩端 Administrative Mode 是 auto 與 desirable（不是 access）、`Negotiation of Trunking: On`、Operational Mode 為 trunk。2960 的預設是 dynamic auto；SW2 是因為之前被設成 desirable。
2. 兩端都手動設定並關閉 DTP：
```
SW1(config-if)# switchport mode trunk
SW1(config-if)# switchport nonegotiate
SW2(config-if)# switchport mode trunk
SW2(config-if)# switchport nonegotiate
```
（`switchport mode trunk` 本身不會停止送 DTP frame，要再加 `nonegotiate`；`nonegotiate` 要先設成 trunk 或 access 才能用，在 dynamic 模式下會被拒絕。）驗證 `Negotiation of Trunking: Off`、`Administrative Mode: trunk`。

**案件 B 解答**

3. 舊實驗室交換器的 VTP domain 與現網相同（CCNA）、密碼相符，revision number 為 50，高於現網的 5。VTP 比 revision 大小；server 也兼 client，所以 SW1 與其他交換器都用舊資料庫（VLAN 1/99/220）取代自己的，VLAN 10/20/30/40 被覆蓋掉。
4. VLAN 資料庫裡已沒有 VLAN 10/20/30/40，原本屬於這些 VLAN 的 access 埠變成 inactive（VLAN 被刪掉後，埠的設定不會自動回到 VLAN 1），PC 沒有可用的 VLAN，所以整個 VLAN 都斷線，不只是名稱找不到。
5. 接上之前先把舊交換器的 revision 歸零：(a) 把 VTP domain 改成沒人使用的名稱；(b) 先改成 `vtp mode transparent`。長期做法：不使用 VTP（所有交換器 transparent 或 off），或至少設 VTP password 並嚴格管控誰能接上 trunk。
6. 不夠。VTP 只同步 VLAN 資料庫，不會把介面分配到 VLAN；埠要靠 `switchport access vlan 10` 指派（若埠設定仍記著 VLAN 10，VLAN 重新出現後會恢復，但要檢查 `show vlan brief`）。

**事實依據與限制**：revision 覆蓋行為與重設方法依 Cisco VTP 文件（見 lesson 08 來源）；`show vtp status` 的 `Maximum VLANs supported locally` 因平台而異（此處為 2960 示意值 255）。

**評分標準**：案件 A 兩題與案件 B 四題各一分，≥5 分過關。答錯回問：「兩個被動的湊在一起會怎樣？revision 是看 VLAN 數量，還是看數字大小？」
<!-- /AI-ONLY -->

## 來源

- Cisco VTP 文件（revision 覆蓋、模式）：https://www.cisco.com/c/en/us/support/docs/lan-switching/vtp/10558-21.html 、https://www.cisco.com/c/en/us/support/docs/lan-switching/vtp/98155-tshoot-vlan.html
- DTP 預設與模式結果、`switchport nonegotiate` 限制：見 lesson 07 的來源（Cisco Networking Academy 教材、Catalyst 2960 Command Reference）。
- Packet Tracer 支援範圍：Cisco Networking Academy 教材（PT 7.2 時代），新版未逐項驗證。
