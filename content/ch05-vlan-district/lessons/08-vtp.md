---
id: ch05-l08
title: VTP：一台交換器建 VLAN，全城同步（與它的危險）
days: [19]
videos: [JtQV_0Sjszg, ngTns2vF_44]
exam: []
xp: 10
---

> **考綱註記：背景知識，不在考綱明列範圍。** CCNA 200-301 v1.1 的考綱沒有列出 VTP（VLAN Trunking Protocol）；它是 2020 年改版（v1.0）之前的舊考點，現在 2.1 只要求 VLAN 本身（normal range VLAN 跨多台交換器）。學它是因為實務會遇到、也能理解為什麼大家叫你別用。不要把它當必考重點。（考綱以 Cisco 官方 Exam Topics 為準。）

## 故事鉤子

住宅區有 40 台交換器，Rooty 要新增一個 VLAN 50。「你要登入 40 台各打一次？」叮！Switchy 眼睛發亮：「用 VTP！在總管理處建一次，其他交換器自動抄作業！」Rooty 淡淡補一句：「前提是你抄對人。」

## 比喻

VTP 像**學校公布欄**：教務處（VTP server）貼出新課表，並在上面寫「第 N 版」（revision number）。各班教室（client）看到版本號比自己的新，就把自己的課表**整張換掉**。危險在哪？如果有人拿一張**版本號更大的舊課表**貼到公布欄，全校都會照這張換——所有人突然沒課可上。

（比喻在此為止：VTP 比的是 revision number 這個數字，而且只在同一 VTP domain、密碼相符的交換器之間，經由 trunk 傳遞；它不是「誰最新就聽誰的」，是「數字最大就聽誰的」。）

## 正式說明

- **VTP（VLAN Trunking Protocol）**：**Cisco 私有**，在一台交換器（server）建立／修改／刪除 VLAN，同一 domain 的其他交換器同步其 **VLAN 資料庫（VLAN database）**。但因為風險（見下），**很多團隊選擇不用**。
- VTP 只同步 **VLAN 資料庫**；**不會**把介面指派進 VLAN，仍要在各台交換器下 `switchport access vlan 10`。
- VTP 通告（advertisement）只經由 **trunk 埠**傳送。
- 版本：VTP **v1、v2、v3**。**v1 與 v2 只傳遞 normal range（1–1005）的 VLAN，不傳遞 extended range（1006–4094）**，那些要在每台自己設；**v3** 才支援傳遞 extended VLAN。v2 比 v1 多的功能之一是支援 Token Ring VLAN（細節以官方文件為準）。Cisco 文件說 VTP v3 預設為關閉，且 v3 與 v2 相容、與 v1 不相容；在 v1/v2 要建立 extended VLAN，需先把 VTP mode 設成 transparent。（預設跑 v1：Cisco 文件寫「v2 預設關閉、v3 預設關閉」，由此推得預設跑 v1；`show vtp status` 的 `VTP version running` 可驗證。）
- **VTP domain（網域名稱）**：同一 domain 的交換器才會同步。預設是空（`NULL`）；**domain 為空的 server／client 收到帶 domain 名稱的 VTP 通告時，會自動加入該 domain**。
- **VTP password**：domain 密碼不符，通告會被拒絕。

### VTP 模式

| | Server（預設） | Client | Transparent | Off |
|---|---|---|---|---|
| 能不能新增／修改／刪除 VLAN | 可以 | **不行**（指令被拒） | 可以（只影響本機） | 可以（只影響本機） |
| 同步別人的 VLAN 資料庫 | 會 | 會 | **不會** | 不會 |
| 通告自己的變更 | 會（改一次 revision +1） | 不能自己改，但轉發通告 | **不通告**自己的 VLAN | 不通告 |
| 轉發別人的通告 | 會 | 會 | 會（v1 只在 domain 相符時轉發；v2 不看 domain 一律轉發） | **不轉發** |
| 指令 | `vtp mode server` | `vtp mode client` | `vtp mode transparent` | `vtp mode off`（部分平台／版本才有，以官方文件為準） |

（`off` 模式與 v3 的 primary server 概念屬進階背景，這裡只點名，不展開。）

### Revision number（設定修訂號）

- 每次 server 新增／修改／刪除 VLAN，**revision number +1**。
- 接收端比較 revision：**號碼較大者勝**（同 domain、密碼相符），較小者**整份覆蓋**成較大的版本。Cisco 文件明說：server 或 client 模式、revision 較高且 domain／密碼相符的交換器，會讓別人取代自己的 VLAN 資料庫。
- 因為 **server 也兼 client**，另一台 revision 較高的 server 也會覆蓋它。
- 重設 revision 為 0 的兩個常見方法：**把 domain 改成不存在的名字**，或**先改成 transparent 再改回**（以 Cisco 的 VTP 排錯文件為準）。
- **經典災難**：把「revision 50、只有 VLAN 1/99/220」的舊交換器接進「revision 5、有 VLAN 10/20/30/40」的網路（domain 相同、密碼相符、中間是 trunk）→ 全部交換器同步到舊資料庫，VLAN 10/20/30/40 消失，主機斷線。所以：**接入前先重設 revision**。

```
 SW1(server, rev 5, V10,20,30,40)
        │
 舊交換器（rev 50, V1,99,220）──trunk──▶ 通告 rev 50
        ▼
 全部交換器：好，我換成 rev 50 → VLAN 10/20/30/40 消失
```

## 指令與輸出

以下輸出為示意，欄位值（例如 `Maximum VLANs supported locally`、Device ID）依平台與 IOS 版本而異。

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
Maximum VLANs supported locally   : 255
Number of existing VLANs          : 8
Configuration Revision            : 3
MD5 digest                        : (略)
```

（`Number of existing VLANs: 8` = 預設的 VLAN 1、1002–1005 共 5 個 + 新建 10、20、30。每建一個 VLAN，Revision +1，所以是 3。）

SW2 完全沒設定 VTP，接上 trunk 後自動加入 domain 並同步：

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
SW2(config)# vlan 40      ! 只在 SW2 本機生效，SW1/SW3 不會有 VLAN 40
```

transparent 模式的 `Configuration Revision` 為 0。設定 VTP 密碼：`vtp password <密碼>`；兩端密碼不同則通告被拒絕。

> **Packet Tracer 備註：** Packet Tracer 的 Catalyst 交換器支援 VTP v1／v2 的 server／client／transparent；VTP v3 與 pruning 在 7.2 時代的官方教材中標示為不支援，新版是否支援請自行確認。`show vtp status` 的欄位排版與真機不完全相同。

## 考試會怎麼考

（VTP 不在考綱明列範圍；以下是它若出現的常見重點，以及實務觀念。）

1. **預設模式是 server**；server 也兼 client（會被更高 revision 的 server 覆蓋）。
2. **陷阱**：client **不能**新增／刪除 VLAN；transparent **可以**，但不同步、不通告自己的 VLAN。
3. **陷阱**：VTP 不會幫你把埠分配到 VLAN；只同步 VLAN 資料庫。
4. 重設 revision number：改成未使用的 domain 名稱，或切換到 transparent（沒有 `vtp reset` 這種指令）。
5. 為什麼不建議用 VTP？一台 revision 較高、domain 相同的交換器就可能毀掉全網的 VLAN。
6. v1／v2 只傳遞到 VLAN 1005；extended VLAN 要 v3。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| VTP (VLAN Trunking Protocol) | VLAN 中繼協定 | A Cisco-proprietary protocol that synchronizes the VLAN database across switches. |
| VTP server / client / transparent | 伺服器／客戶端／透通模式 | The VTP modes; server is the default. |
| revision number | 修訂號 | A counter that increases with each VLAN change; the switch with the highest value overwrites the others. |
| VTP domain | VTP 網域 | The group of switches that share the same VTP domain name. |
| VLAN database | VLAN 資料庫 | The list of VLANs stored on a switch. |
| VTP advertisement | VTP 通告 | A message sent over trunk ports that carries VLAN database information. |

## 記憶口訣

**「S-C-T：Server 管，Client 抄，Transparent 路過不抄；版本號大的贏。」**

## Check-in

**Q1.** Which VTP mode lets a switch create VLANs that exist only locally and not synchronize its VLAN database with other switches?
A. server　B. client　C. transparent　D. dynamic

**Q2.** A used switch with revision number 50 is about to join a production VTP domain whose revision number is 5. Which two actions prevent the production VLANs from being overwritten? (Choose two.)
A. Change the VTP domain name to an unused name before connecting it　B. Set the switch to VTP transparent mode before connecting it　C. Set the switch to VTP client mode　D. Enable `switchport nonegotiate` on the trunk

**Q3.** A VTP client has learned VLAN 10 from the server. A PC is connected to its Fa0/1. What else must be configured so the PC is in VLAN 10?
A. Nothing, VTP assigns ports　B. `switchport mode access` and `switchport access vlan 10` on Fa0/1　C. `vtp mode transparent`　D. `vlan 10` on the client

<!-- AI-ONLY -->
**Q1 答案：C。** transparent 可建立本機 VLAN，不同步、不通告自己的 VLAN。
中文大意：哪個 VTP 模式能建立只存在本機的 VLAN、且不與他人同步？

**Q2 答案：A、B。** 改 domain 或切 transparent 都會讓 revision 歸 0。C 錯：切到 client 不會讓 revision 歸零，revision 較高的 client 一樣可能讓其他交換器更新成它的資料庫（Cisco 文件指出 server 或 client 皆可）；D 錯：`nonegotiate` 是 DTP 的指令，與 VTP 無關。
中文大意：舊交換器 revision 50 要接入 revision 5 的 domain，哪兩個做法可避免覆蓋？

**Q3 答案：B。** VTP 只同步 VLAN 資料庫，不指派埠；D 在 client 上會被拒絕。
中文大意：VTP client 已學到 VLAN 10，PC 要進 VLAN 10 還要做什麼？
答錯補救：用「公布欄版本號」比喻，問「版本號大小決定誰蓋掉誰」。
<!-- /AI-ONLY -->

## 來源

- Cisco：Understanding VTP / VTP 排錯與設定文件（modes、revision 覆蓋、extended VLAN 在 v1/v2 不傳遞、v3 預設關閉）— https://www.cisco.com/c/en/us/support/docs/lan-switching/vtp/10558-21.html 、https://www.cisco.com/c/en/us/support/docs/lan-switching/vtp/98155-tshoot-vlan.html 、https://www.cisco.com/c/en/us/support/docs/lan-switching/vtp/98154-conf-vlan.html （經 WebSearch 摘要取得，原文未逐字讀到，細節以官方為準）
- Catalyst 2960 Software Configuration Guide（VTP v2 預設關閉）— 經 WebSearch 摘要取得。
- Packet Tracer VTP 支援範圍：Cisco Networking Academy 教材（Packet Tracer 7.2 時代），例 https://sites.radford.edu/~hlee3/classes/itec453_spring2023/Labs/Cisco_ScalingNetworks/ScaNv6/ScaN%20v6%20Student%20Packet%20Tracer%20Source%20Files/2.1.4.4%20Packet%20Tracer%20-%20Configure%20VLANs,%20VTP,%20and%20DTP.docx
- 考綱：Cisco CCNA 200-301 v1.1 Exam Topics — https://learningcontent.cisco.com/documents/200-301-CCNA-v1.0.pdf
- 已刪除（無法驗證）：「client 不把 VLAN 存 NVRAM」說法；「重設 revision 只有兩種方法」改為「常見方法」。`vtp mode off` 的平台支援、v1 與 v2 的完整差異未驗證。
