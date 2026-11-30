---
id: ch05-l08
title: VTP：一台交換器建 VLAN，全城同步（與它的危險）
days: [19]
videos: [JtQV_0Sjszg, ngTns2vF_44]
exam: [2.1]
xp: 10
---

## 故事鉤子

住宅區有 40 台交換器，Rooty 要新增一個 VLAN 50。「你要登入 40 台各打一次？」叮！Switchy 眼睛發亮：「用 VTP！在總管理處建一次，其他交換器自動抄作業！」Rooty 淡淡補一句：「前提是你抄對人。」

## 比喻

VTP 像**學校公布欄**：教務處（VTP server）貼出新課表，並在上面寫「第 N 版」（revision number）。各班教室（client）看到版本號比自己的新，就把自己的課表**整張換掉**。危險在哪？如果有人拿一張**版本號 50 的舊課表**貼到公布欄，全校都會照這張舊的換——所有人突然沒課可上。

## 正式說明

- **VTP（VLAN Trunking Protocol，VLAN 中繼協定）**：**Cisco 私有**，讓你在一台中央交換器（server）建立/修改/刪除 VLAN，其他交換器（client）同步其 **VLAN 資料庫**。適合 VLAN 很多的大網路。但**現今很少使用，建議不要用**（原因見下）。
- VTP 只同步 **VLAN 資料庫**；**不會**把介面指派進 VLAN，你仍要在各台交換器下 `switchport access vlan 10`。
- VTP 通告只在 **trunk 埠**上傳送（access 埠不送）。
- 版本：VTP **v1、v2、v3**。預設跑 v1。v1 與 v2 只支援**normal range（1–1005）**；要用 extended（1006–4094）要用 **v3**。v1 與 v2 的主要差別是 v2 支援 Token Ring VLAN，所以幾乎沒理由用 v2。
- **VTP domain（網域名稱）**：同一 domain 的交換器才會同步。預設是 `NULL`（空）；**domain 為空的交換器收到帶 domain 名稱的 VTP 通告時，會自動加入該 domain**。
- **VTP password**：domain 密碼不符，通告會被拒絕。

### 三種模式

| | Server（預設） | Client | Transparent |
|---|---|---|---|
| 能不能新增/修改/刪除 VLAN | 可以 | **不行**（指令被拒） | 可以（只影響本機） |
| VLAN 資料庫存放 | NVRAM | 一般不存 NVRAM（v3 才存）| NVRAM |
| 會不會跟 server 同步 | 會（server 也是 client） | 會 | **不會** |
| 會不會公告自己的 VLAN | 會，改一次 revision +1 | 會轉發通告 | **不公告**，只轉發同 domain 的通告 |
| 範例指令 | `vtp mode server` | `vtp mode client` | `vtp mode transparent` |

### Revision number（設定修訂號）

- 每次 server 新增/修改/刪除 VLAN，**revision number +1**。
- 接收端比較 revision：**號碼較大者勝**（在同一 domain 與密碼下），較小者**整份覆蓋**成較大的版本。
- 因為 **server 也兼 client**，所以**另一台 revision 較高的 server 也會覆蓋它**。
- 重設 revision 為 0 的兩個方法：**把 domain 改成不存在的名字**，或**把模式改成 transparent**。
- **經典災難**：把「revision 50、只有 VLAN 1/99/220」的舊交換器接進「revision 5、有 VLAN 10/20/30/40」的網路（domain 相同）→ 全部交換器同步到舊的資料庫，VLAN 10/20/30/40 消失，全部主機斷線。所以：**接入前先重設 revision**（改 domain 或切 transparent）。

```
 SW1(server, rev 5, V10,20,30,40)
        │
 舊交換器（rev 50, V1,99,220）──trunk──▶ 通告 rev 50
        ▼
 全部交換器：好，我換成 rev 50 → VLAN 10/20/30/40 消失 💥
```

## 指令與輸出

```
SW1(config)# vtp domain CCNA
Changing VTP domain name from NULL to CCNA
SW1(config)# vlan 10
SW1(config-vlan)# vlan 20
SW1(config-vlan)# vlan 30
SW1(config-vlan)# exit
SW1# show vtp status
VTP Version capable             : 1 to 3
VTP version running             : 1
VTP Domain Name                 : CCNA
VTP Pruning Mode                : Disabled
VTP Traps Generation            : Disabled
Device ID                       : 0cb2.7a00.0000
Configuration last modified by 0.0.0.0 at 3-1-93 00:03:21
Local updater ID is 0.0.0.0 (no valid interface found)

Feature VLAN:
--------------
VTP Operating Mode                : Server
Maximum VLANs supported locally   : 1005
Number of existing VLANs          : 8
Configuration Revision            : 3
MD5 digest                        : (略)
```

（`Number of existing VLANs: 8` = 1、1002–1005 預設 5 個 + 新建 10、20、30。每建一個 VLAN，Revision +1，所以是 3。）

SW2 完全沒設定，就自動加入 domain 並同步：

```
SW2# show vtp status
VTP Domain Name                 : CCNA
...
Configuration Revision            : 3
SW2# show vlan brief
VLAN Name                             Status    Ports
---- -------------------------------- --------- -------------------------------
1    default                          active    Fa0/1, Fa0/2, ...
10   VLAN0010                         active
20   VLAN0020                         active
30   VLAN0030                         active
...
```

設成 client 之後試圖新增 VLAN：

```
SW3(config)# vtp mode client
Setting device to VTP Client mode for VLANs.
SW3(config)# vlan 50
VTP VLAN configuration not allowed when device is in CLIENT mode.
```

設成 transparent：

```
SW2(config)# vtp mode transparent
Setting device to VTP Transparent mode for VLANs.
SW2(config)# vlan 40      ← 只在 SW2 本機生效，SW1/SW3 不會有 VLAN 40
```

transparent 模式的 `Configuration Revision` 會變 0。在這個 Lab（VTP v1）中，transparent 交換器只在**通告的 domain 名稱與自己相同**時才轉發通告；domain 不同就不轉發，下游的 SW4 就同步不到。

設定 VTP 密碼：`vtp password cisco`；兩端密碼不同則通告被拒絕，revision 不會更新。

## 考試會怎麼考

1. **預設模式是 server**；server 也兼 client（會被更高 revision 的 server 覆蓋）。
2. **陷阱**：client **不能**新增/刪除 VLAN；transparent **可以**但不同步、不公告。
3. **陷阱**：VTP 不會幫你把埠分配到 VLAN；只同步 VLAN 資料庫。
4. 重設 revision number 的兩種方法：**改成未使用的 domain 名稱**、**改成 transparent mode**（沒有 `vtp reset` 這種指令）。
5. 想要「轉發 VTP 通告但不同步自己的 VLAN 資料庫」→ `vtp mode transparent`。
6. 為什麼不建議用 VTP？有一台高 revision 的交換器就可能毀掉全網的 VLAN。
7. v1/v2 最多支援到 VLAN 1005；extended VLAN 要 v3。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| VTP (VLAN Trunking Protocol) | VLAN 中繼協定 | A Cisco-proprietary protocol that synchronizes the VLAN database across switches. |
| VTP server / client / transparent | 伺服器／客戶端／透通模式 | The three VTP modes; server is the default. |
| revision number | 修訂號 | A counter that increases with each VLAN change; the highest value wins. |
| VTP domain | VTP 網域 | The group of switches that share the same VTP domain name. |
| VLAN database | VLAN 資料庫 | The list of VLANs stored on a switch. |
| VTP advertisement | VTP 通告 | A message sent over trunk ports that carries the VLAN database. |

## 記憶口訣

**「S-C-T：Server 管，Client 抄，Transparent 路過不抄；版本號大的贏。」**

## Check-in

**Q1.** 你要讓 SW2 轉發 SW1 的 VTP 通告給 SW3，但 SW2 自己不同步 VLAN 資料庫。SW2 要設什麼模式？

**Q2.** 你手上有一台舊交換器，revision number 是 50，要接進現有的 VTP domain（revision 5）。接入前該怎麼做？選兩個方法。

**Q3.** 一台 VTP client 同步了 VLAN 10 之後，PC 接在它的 Fa0/1，需要額外做什麼才能讓 PC 進 VLAN 10？

<!-- AI-ONLY -->
**Q1 答案**：`vtp mode transparent`。
**Q2 答案**：把 VTP domain 改成一個沒人用的名字；或改成 `vtp mode transparent`（再改回 server/client）。兩者都會讓 revision 歸 0。
**Q3 答案**：在 Fa0/1 下 `switchport mode access` 與 `switchport access vlan 10`。VTP 只同步 VLAN 資料庫，不指派埠。
答錯補救：用「公布欄版本號」比喻，問「版本號大小決定誰蓋掉誰」。
<!-- /AI-ONLY -->
