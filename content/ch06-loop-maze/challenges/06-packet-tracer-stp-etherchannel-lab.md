---
id: ch06-c06
type: pt-lab
xp: 40
topics: [stp, rapid-pvst, root-bridge, root-primary, portfast, bpdu-guard, etherchannel, lacp, show-spanning-tree, show-etherchannel-summary]
---

## 目標

Rooty：「三台交換器圍成一個三角形，還有兩條線平行拉在同一對交換器之間。出廠設定下，STP 會自己選市長，而且很可能選到最爛的那台。你自己動手：指定 root、改成 Rapid PVST+、保護接 PC 的埠、把兩條平行線綁成一條 EtherChannel，最後把 `show` 輸出貼給我。」

English task: *Build a three-switch network in Packet Tracer. Make SW1 the root bridge, enable Rapid PVST+, enable PortFast and BPDU Guard on the access ports, and bundle two links between SW1 and SW2 into an LACP EtherChannel. Verify with `show spanning-tree`, `show etherchannel summary` and ping.*

## 拓樸

設備（Packet Tracer 內建）：3 台 **2960** Switch（SW1、SW2、SW3；Fa0/1–24、Gi0/1–2）、3 台 PC。

```
                     ┌──────────────┐
   PC1 ── Fa0/10 ── │     SW1      │
                     │ (預計 root)  │
                     └─┬──┬───────┬─┘
                Fa0/1 ─┘  └─ Fa0/2 │ Fa0/3
                  ║         ║      │
                Fa0/1     Fa0/2    │
              ┌───┴─────────┴───┐  │
 PC2 ─Fa0/10─ │      SW2        │  │
              └────────┬────────┘  │
                     Fa0/4         │
                       │         Fa0/3
                     Fa0/4         │
                     ┌─┴───────────┴─┐
        PC3 ─Fa0/10─ │     SW3       │
                     └───────────────┘

SW1 Fa0/1–2 ═══ SW2 Fa0/1–2   兩條平行線，之後綁成 Port-channel 1（LACP）
SW1 Fa0/3   ─── SW3 Fa0/3
SW2 Fa0/4   ─── SW3 Fa0/4
```

線材（Packet Tracer 的 Connections 裡選對的種類）：

| 連線 | 線材 | 原因 |
|---|---|---|
| PC ↔ 交換器 Fa0/10（3 條，PC 的 `FastEthernet0` 接交換器） | Copper Straight-Through | 終端與交換器是不同類設備 |
| SW1 Fa0/1、Fa0/2 ↔ SW2 Fa0/1、Fa0/2（2 條） | Copper Cross-Over | 交換器與交換器是同類設備 |
| SW1 Fa0/3 ↔ SW3 Fa0/3；SW2 Fa0/4 ↔ SW3 Fa0/4 | Copper Cross-Over | 同上（若你的 PT 版本會自動協商，直通線也可能通，仍請照規範選） |

IP 規劃（已用 `python3 -I` 與 `ipaddress` 驗算：所有位址都在 `192.168.6.0/24`、無重複、皆為可用主機位址；全部在預設的 VLAN 1，不需要建立 VLAN 或 trunk）：

| 設備 | 介面 | IP / mask | 備註 |
|---|---|---|---|
| SW1 | `interface vlan 1` | 192.168.6.1 / 255.255.255.0 | 管理位址，`no shutdown` |
| SW2 | `interface vlan 1` | 192.168.6.2 / 255.255.255.0 | 同上 |
| SW3 | `interface vlan 1` | 192.168.6.3 / 255.255.255.0 | 同上 |
| PC1 | Fa0 → SW1 Fa0/10 | 192.168.6.11 / 255.255.255.0 | 不需要 gateway（同網段） |
| PC2 | Fa0 → SW2 Fa0/10 | 192.168.6.12 / 255.255.255.0 | 同上 |
| PC3 | Fa0 → SW3 Fa0/10 | 192.168.6.13 / 255.255.255.0 | 同上 |

STP 規劃（目標狀態）：

| 項目 | 規劃 |
|---|---|
| mode | 三台都用 `rapid-pvst` |
| SW1 | VLAN 1 的 **root bridge**（priority 24576，顯示 24577） |
| SW2 | VLAN 1 的 **secondary**（priority 28672，顯示 28673） |
| SW3 | 預設 32768（顯示 32769） |
| PC 埠 | 三台交換器的 Fa0/10：**PortFast + BPDU Guard** |
| EtherChannel | SW1 Fa0/1–2 與 SW2 Fa0/1–2 綁成 **Port-channel 1**，SW1 `active`、SW2 `passive`（LACP） |

**Packet Tracer 的限制與版本提醒**（以下皆為**依 lesson 與 Cisco NetAcad 教材整理，尚未在每個 PT 版本逐一實測**，不確定時用 `?` 查看）：

- PT 的 2960 可用 `spanning-tree mode rapid-pvst`、`spanning-tree vlan ... root primary`（lesson 05、09 引用 NetAcad 的 PT 練習）；若你的版本不認得 `root primary`，改用 `spanning-tree vlan 1 priority 24576`（結果相同）。
- PT 的 `channel-group` 支援 `on`、`active`、`passive`、`desirable`、`auto`（lesson 10）；`show etherchannel summary` 的排版與旗標可能與真機不同。
- PT 對 STP 的模擬不完整、偶有與真機不同的行為；`show spanning-tree` 的 `Type` 欄是否顯示 `Edge`、是否支援 `spanning-tree portfast edge`、是否真的在收到 BPDU 時把埠 err-disable，**未查證**，以你的 PT 版本為準。本實驗使用不帶 `edge` 的 `spanning-tree portfast`。
- Port-channel 的 STP cost 在真機與 PT 上可能不同；**本實驗的驗收不依賴它**（見 AI-ONLY 的穩定性說明）。
- 本實驗不使用 PAgP、Layer 3 EtherChannel、MST 與 UDLD。

## 步驟

1. **擺設備與接線**：照上表放好設備並接線，PC 設定好 IP 與 mask。三台交換器的 `interface vlan 1` 設定管理位址並 `no shutdown`。
   驗證：等約 30 秒（STP 收斂），連線燈號變綠；SW1 `ping 192.168.6.2` 應該通。
2. **看一次預設的 STP（基準線）**：先**不要**做任何 STP 設定，在三台上執行 `show spanning-tree`，記下：誰是 root、哪些埠是 Altn（blocking）。注意 SW1—SW2 之間那兩條平行線，其中一條會被擋掉。
   驗證：把 SW1、SW2 `show spanning-tree` 的 Root ID 區與介面表記下來，之後比較。預設 root 由 MAC 決定，不一定是 SW1。
3. **指定 root 與改成 Rapid PVST+**：三台都改成 Rapid PVST+；讓 SW1 成為 VLAN 1 的 primary root；讓 SW2 成為 VLAN 1 的第二順位（secondary）。
   驗證：三台 `show spanning-tree`，第一行 `Spanning tree enabled protocol` 要是 `rstp`；SW1 要寫 `This bridge is the root`。
4. **保護接 PC 的埠**：在三台交換器接 PC 的 Fa0/10 上，啟用 PortFast 與 BPDU Guard。
   驗證：`show running-config` 看 Fa0/10 的介面段落（以及在支援的版本上 `show spanning-tree interface fa0/10 detail`）。
5. **把兩條平行線綁成 EtherChannel**：把 SW1 Fa0/1–2 與 SW2 Fa0/1–2 綁成 Port-channel 1，使用 LACP；SW1 主動、SW2 被動。建議先把兩端成員埠 `shutdown`、設定完再 `no shutdown`，避免綁定中途出現暫時的 loop。
   驗證：兩台 `show etherchannel summary`，要看到 `Po1(SU)` 與成員 `(P)`。
6. **重新檢查 STP**：綁好之後，再在三台執行 `show spanning-tree`。SW1—SW2 之間不應再出現被擋的平行線，STP 只看到一條 Po1。找出 SW3 的哪個埠現在是 Altn。
   驗證：見驗收條件 1–3。
7. **測試互通與備援**：PC1 ping PC2、PC3；從 SW1 ping SW2、SW3。然後在 SW1 `shutdown` Fa0/1，再看 `show etherchannel summary` 與 ping 是否仍通；測完 `no shutdown` 回復。
   驗證：見驗收條件 5、6。
8. **（選做）BPDU Guard 實測**：多放一台 2960（SW4），用 Cross-Over 線接到 SW3 的 Fa0/10（先把 PC3 移到 SW3 的 Fa0/11 並也設 PortFast + BPDU Guard）。觀察 SW3 的 Fa0/10 是否變成 err-disabled，然後說出要先做什麼才能把埠救回來。此步驟能否在 PT 重現**未查證**，若你的版本沒反應，把 `show` 的輸出貼上並說明即可。

## 驗收條件

把下列輸出（用文字貼上，不要截圖描述）貼回對話，並確認每個輸出的關鍵行：

1. `SW1# show spanning-tree`：`Spanning tree enabled protocol rstp`；Root ID 區有 `This bridge is the root`，`Priority 24577`；介面表中 `Po1` 與 `Fa0/3` 都是 `Desg` / `FWD`。
2. `SW2# show spanning-tree`：Root ID 的 `Priority` 是 `24577`（不是 SW2 自己）；Bridge ID 的 `Priority` 是 `28673`；`Po1` 是 `Root` / `FWD`；`Fa0/4` 是 `Desg` / `FWD`。
3. `SW3# show spanning-tree`：Root ID 的 `Priority` 是 `24577`；`Fa0/3` 是 `Root` / `FWD`（cost 19）；`Fa0/4` 是 `Altn` / `BLK`（Rapid PVST+ 下 `BLK` 的意思是 discarding）。
4. `SW1# show etherchannel summary` 與 `SW2# show etherchannel summary`：`Po1(SU)`、Protocol `LACP`（PT 版本可能顯示不同，以 `Po1(SU)` 與成員 `(P)` 為準）、成員 `Fa0/1(P)` 與 `Fa0/2(P)`。
5. `PC1> ping 192.168.6.12`、`PC1> ping 192.168.6.13`：至少 3 個 `Reply from`（第一個封包可能逾時）；`SW1# ping 192.168.6.3`：`!!!!!`（第一次可能是 `.!!!!`）。
6. 在 SW1 `shutdown` Fa0/1 之後：`show etherchannel summary` 仍是 `Po1(SU)`，且 Fa0/2 仍是 `(P)`；ping 仍然通（可能掉 0–1 個封包）。
7. 三台各自 Fa0/10 的設定中，有 `spanning-tree portfast` 與 `spanning-tree bpduguard enable`。
8. 簡答（英文或中文皆可）：*Why do we configure PortFast only on access ports that connect to end devices?* 以及 *Why does STP no longer block one of the two parallel links after the EtherChannel is formed?*

English check: *SW1 must be the root bridge with priority 24577, Po1 must show SU with both members bundled (P), and PC1 must reach PC2 and PC3.*

## 提示

**L1（方向）**：先做 Layer 2 的基礎（接線、管理 IP），看預設 STP 的樣子，再一項一項加功能。EtherChannel 兩端的 mode 要能配對：至少一端要主動。

**L2（具體）**：`spanning-tree mode` 是全域指令；root 設定是 per-VLAN；PortFast 與 BPDU Guard 是介面指令（接 PC 的埠）；`channel-group` 要打在**實體介面**（可用 `interface range`）。`show etherchannel summary` 的 `SU` 是邏輯介面的狀態，`(P)` 是成員的狀態。若 Po1 沒成形，先比對兩端的 mode 與成員埠設定是否一致。

**L3（近乎答案）**：
```
SW1(config)# spanning-tree mode ______
SW1(config)# spanning-tree vlan 1 root ______
SW1(config)# interface range fastEthernet 0/1 - 2
SW1(config-if-range)# channel-group 1 mode ______
（SW2 要被動；Fa0/10 的 PortFast 與 BPDU Guard、SW2 的 secondary、SW3、管理 IP 請自己完成）
```

## AI-ONLY

<!-- AI-ONLY -->
**參考設定**

```
SW1
Switch> enable
Switch# configure terminal
Switch(config)# hostname SW1
SW1(config)# spanning-tree mode rapid-pvst
SW1(config)# spanning-tree vlan 1 root primary
SW1(config)# interface range fastEthernet 0/1 - 2
SW1(config-if-range)# shutdown
SW1(config-if-range)# channel-group 1 mode active
SW1(config-if-range)# no shutdown
SW1(config-if-range)# exit
SW1(config)# interface fastEthernet 0/10
SW1(config-if)# spanning-tree portfast
SW1(config-if)# spanning-tree bpduguard enable
SW1(config-if)# exit
SW1(config)# interface vlan 1
SW1(config-if)# ip address 192.168.6.1 255.255.255.0
SW1(config-if)# no shutdown
SW1(config-if)# end
SW1# write memory
```

```
SW2
Switch(config)# hostname SW2
SW2(config)# spanning-tree mode rapid-pvst
SW2(config)# spanning-tree vlan 1 priority 28672
SW2(config)# interface range fastEthernet 0/1 - 2
SW2(config-if-range)# shutdown
SW2(config-if-range)# channel-group 1 mode passive
SW2(config-if-range)# no shutdown
SW2(config-if-range)# exit
SW2(config)# interface fastEthernet 0/10
SW2(config-if)# spanning-tree portfast
SW2(config-if)# spanning-tree bpduguard enable
SW2(config-if)# exit
SW2(config)# interface vlan 1
SW2(config-if)# ip address 192.168.6.2 255.255.255.0
SW2(config-if)# no shutdown
SW2(config-if)# end
SW2# write memory
```

```
SW3
Switch(config)# hostname SW3
SW3(config)# spanning-tree mode rapid-pvst
SW3(config)# interface fastEthernet 0/10
SW3(config-if)# spanning-tree portfast
SW3(config-if)# spanning-tree bpduguard enable
SW3(config-if)# exit
SW3(config)# interface vlan 1
SW3(config-if)# ip address 192.168.6.3 255.255.255.0
SW3(config-if)# no shutdown
SW3(config-if)# end
SW3# write memory
```

說明：
- `spanning-tree vlan 1 root secondary` 在 SW2 上等效（28672），本參考設定用 `priority 28672` 讓結果不依賴 macro 行為。若 PT 版本的 `root primary` 不被接受，SW1 改用 `spanning-tree vlan 1 priority 24576`。
- 在成員埠 `channel-group 1 mode active` 時 IOS 會自動建立 `Port-channel 1`。想另外限定協定可加 `channel-protocol lacp`（選用，lesson 10）。
- 兩端 Po1 不需要設 trunk（本實驗只有 VLAN 1，成員為 access／預設模式；兩端成員埠設定一致即可）。PT 版本若要求，兩端成員埠一律明確 `switchport mode access` 以確保一致。

**預期輸出**（排版以 Packet Tracer 實際版本為準，驗收只看關鍵行；`xxxx` 為你的 PT 產生的 MAC，每次不同）

```
SW1# show spanning-tree
VLAN0001
  Spanning tree enabled protocol rstp
  Root ID    Priority    24577
             Address     0001.xxxx.xxxx
             This bridge is the root
             Hello Time  2 sec  Max Age 20 sec  Forward Delay 15 sec

  Bridge ID  Priority    24577  (priority 24576 sys-id-ext 1)
             Address     0001.xxxx.xxxx
             ...
Interface        Role Sts Cost      Prio.Nbr Type
---------------- ---- --- --------- -------- --------------------------------
Fa0/3            Desg FWD 19        128.3    P2p
Fa0/10           Desg FWD 19        128.10   P2p
Po1              Desg FWD （Cost 依平台）

SW2# show spanning-tree
VLAN0001
  Spanning tree enabled protocol rstp
  Root ID    Priority    24577
             Address     （SW1 的 MAC）
             Cost        （Po1 的 cost，依平台）
             Port        （Po1）
  Bridge ID  Priority    28673  (priority 28672 sys-id-ext 1)
  ...
Interface        Role Sts Cost      Prio.Nbr Type
Fa0/4            Desg FWD 19        128.4    P2p
Fa0/10           Desg FWD 19        128.10   P2p
Po1              Root FWD （Cost 依平台）

SW3# show spanning-tree
VLAN0001
  Spanning tree enabled protocol rstp
  Root ID    Priority    24577
             Cost        19
             Port        3 (FastEthernet0/3)
  Bridge ID  Priority    32769  (priority 32768 sys-id-ext 1)
  ...
Interface        Role Sts Cost      Prio.Nbr Type
Fa0/3            Root FWD 19        128.3    P2p
Fa0/4            Altn BLK 19        128.4    P2p
Fa0/10           Desg FWD 19        128.10   P2p
```

```
SW1# show etherchannel summary
Flags:  D - down        P - bundled in port-channel
        I - stand-alone s - suspended
        H - Hot-standby (LACP only)
        R - Layer3      S - Layer2
        U - in use      f - failed to allocate aggregator
...
Number of channel-groups in use: 1
Group  Port-channel  Protocol    Ports
------+-------------+-----------+-----------------------------------------------
1      Po1(SU)         LACP      Fa0/1(P)    Fa0/2(P)
```

（PT 的 Protocol 欄可能顯示 `-` 或 `LACP`；SW2 的輸出相同。）

**角色已用腳本驗算，且驗收不依賴未知值**：腳本（`python3 -I`）用 STP 角色計算器對這個拓樸驗算 SW1 priority 24576、SW2 28672、SW3 32768，並嘗試 Po1 的 cost 為 4、9、12、19 四種假設，以及兩組不同的 MAC 排列，**結果完全一致**：SW1 是 root；SW2 的 root port 是 Po1；SW3 的 root port 是 Fa0/3（19）；SW2 Fa0/4 是 designated；**SW3 Fa0/4 是 Altn（blocking）**。穩定的原因：SW3 經 Fa0/3 直連 root 永遠是 19；SW2 經 Po1 的 cost 不論 4–19 都小於繞 SW3 的 38；SW2—SW3 這條線上，若 SW2 的 root path cost 低於 19，SW2 勝；若平手（Po1 = 19），比 Bridge ID，SW2 的 28673 小於 SW3 的 32769，SW2 仍勝。因此 MAC 與 Po1 cost 都不影響驗收。（Po1 的 cost 究竟是多少，在 lesson 10 標註「依平台與版本」，本實驗不驗收。）

**故障注入與診斷**

| 症狀（玩家貼的輸出） | 原因 | 診斷方向（只指出哪個輸出的哪一行不對） |
|---|---|---|
| `Spanning tree enabled protocol ieee` | 沒有 `spanning-tree mode rapid-pvst`（或只改了其中兩台） | 「看第一行的 protocol。」 |
| SW1 的 Root ID 不是自己，Priority 是 32769 | 沒設 `root primary`／priority，或設在別的 VLAN | 「root 設定是 per-VLAN，你設在哪個 VLAN？」 |
| `Po1(SD)`，成員 `(I)` | 兩端都 `passive`，或一端 `on`／混用 PAgP | 「兩端的 mode 配得起來嗎？」 |
| `Po1(SD)`，成員 `(s)` | 兩端成員埠設定不一致（speed、duplex、switchport mode、VLAN） | 「兩條成員線、兩端的介面設定一樣嗎？」 |
| 沒有 Po1，Fa0/1、Fa0/2 單獨出現，其中一條 Altn | 沒有 `channel-group`，或只設了一端 | 「`show etherchannel summary` 有幾個 channel-group？」 |
| Fa0/10 不是 `FWD` 很久 | 沒有 PortFast（等 30 秒），或埠被 `err-disabled` | 「看 Sts 欄與 `show interfaces status`。」 |
| PC 之間 ping 不通，但交換器彼此通 | PC 的 IP／mask 打錯，或在不同 VLAN | 「PC 與交換器管理位址在同一網段嗎？」 |
| 步驟 8：Fa0/10 `err-disabled` 後沒辦法救回 | 對方交換器還插著 | 「先處理根本原因，再 `shutdown` / `no shutdown`。」 |

**評分**：八項驗收全過給 40 XP；缺 1 項扣 5 XP 並指出缺哪個輸出（只說哪個輸出的哪一行不對，依 L1/L2/L3 引導）。玩家沒有 Packet Tracer 時改用 cli-sim 版本，XP 減半。

## 來源

- 角色與 cost：見 lesson 03、05、08、09；EtherChannel：lesson 10（Cisco NetAcad 的 Packet Tracer 教學實驗同時使用 `active`／`passive` 與 `desirable`／`auto`）。
- IP 規劃以 `python3 -I` + `ipaddress` 驗算（位址皆在 192.168.6.0/24、無重複、為可用主機位址）。
- STP 角色以 `python3 -I` 的角色計算器驗算（含 Po1 cost 與 MAC 的敏感度測試）。
- 未能查證：PT 各版本對 `spanning-tree vlan ... root primary`、`spanning-tree portfast`、`spanning-tree bpduguard enable`、`channel-group ... mode active|passive` 的支援與輸出排版；PT 是否顯示 `Edge` 型別、是否真的模擬 BPDU Guard 的 err-disabled；Port-channel 在 PT 的 STP cost。
<!-- /AI-ONLY -->
