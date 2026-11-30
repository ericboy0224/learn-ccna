---
id: ch10-l06
title: 設備會說話：SNMP 的 NMS、Agent、MIB 與三個版本
days: [40]
videos: [HXu0Ifj0oWU, v8WxIytUdS4]
exam: [4.4]
xp: 10
---

# 設備會說話：SNMP

## 故事鉤子

叮！封包城有 500 台設備，你不可能每台都登入看 CPU。Rooty 把一台大螢幕推到你面前：「設備自己會報告。你只要聽懂它們說什麼，還有，別讓駭客也聽懂。」

## 比喻

叮！**SNMP（Simple Network Management Protocol，簡單網路管理協定）** 像大樓的「保全中心」：

- **NMS（Network Management Station，網管站）** = 中央保全室的值班員，看著牆上的監視螢幕。
- **Agent** = 每台設備裡的**感測器管理員**，負責回答值班員的問題。
- **MIB（Management Information Base）** = 管理員手上的**檢查清單**：溫度、介面狀態、流量、CPU……每一項都有編號（**OID，Object ID**）。
- **Trap** = 火災警報器自己響了，值班員不用問就知道。

比喻在此為止：保全中心只「看」不「改」，但 SNMP 的 NMS 還能用 **Set** 改設備設定（例如改主機名稱、介面 IP）；而且 Trap 是 UDP 送出就不管，不像警報器響了還有人確認。

## 正式說明

### 角色與元件

| 名詞 | 說明 |
|---|---|
| **Managed device** | 被管理的設備：路由器、交換器、防火牆等 |
| **NMS** | 管理這些設備的 SNMP「server」，通常稱 NMS |
| **SNMP Manager** | 跑在 NMS 上的軟體，負責收發 SNMP 訊息 |
| **SNMP Application** | NMS 上給管理員看的介面（圖表、告警） |
| **SNMP Agent** | 跑在被管理設備上的軟體，與 Manager 溝通 |
| **MIB** | 設備上變數的集合；每個變數用階層式的 **OID** 識別（例：iso → org → dod → internet → mgmt → mib-2 → system → sysName，代表設備的主機名稱） |

### SNMP 三大用途

1. 設備**主動通知** NMS 事件（例如介面 down）。
2. NMS **詢問**設備狀態（例如 CPU 用量）。
3. NMS **修改**設備設定（例如改 IP 位址）。

### 訊息類型

| 類別 | 訊息 | 方向 | 說明 |
|---|---|---|---|
| Read | **Get**、**GetNext**、**GetBulk** | NMS -> Agent | 讀變數；GetBulk 是 v2 新增，一次大量取得，更有效率 |
| Write | **Set** | NMS -> Agent | 修改變數值 |
| Notification | **Trap**、**Inform** | Agent -> NMS | 主動通知。**Trap 沒有確認（不可靠）**；**Inform 有 Response 確認** |
| Response | **Response** | 雙向 | 回應 Get / Set / Inform |

- Agent 聽 **UDP 161**（收 Get/Set）；NMS 聽 **UDP 162**（收 Trap/Inform）。
- SNMP 用 UDP，Trap 送出去就不管；Inform 是在應用層自己加上確認。

### 三個版本

| 版本 | 安全性 | 重點 |
|---|---|---|
| **SNMPv1** | community string（明文密碼） | 最原始 |
| **SNMPv2c** | community string（**明文**） | 新增 GetBulk；`c` = community（v2 各版本中最廣泛使用的一種） |
| **SNMPv3** | **認證 + 加密** | 最安全，也最複雜；用 user/group，不用 community |

**community string** 就是 SNMP 的密碼，在 v1/v2c 以**明文**傳送，抓封包就看得到，所以不安全。課程與考試常以 `public`（RO，唯讀）與 `private`（RW，可讀寫）當「預設」community；**不要使用這兩個字串**（猜得到）。但依 Cisco 文件，設備預設 SNMP agent 是**關閉**的、沒有預設 community；只要下了任一 `snmp-server community/host/user` 就會開啟 UDP 161/162。

### SNMPv3 的 securityLevel

| 等級 | IOS 關鍵字 | 認證 | 加密 |
|---|---|---|---|
| noAuthNoPriv | `noauth` | 只比對 username | 無 |
| authNoPriv | `auth` | 有（MD5 或 SHA） | 無 |
| authPriv | `priv` | 有 | 有（例如 AES） |

安全性：`priv` > `auth` > `noauth`。

## 指令與輸出

SNMPv2c（考綱只要求「說明功能」，設定屬於加分）：

```
R1(config)#snmp-server contact noc@lab.example
R1(config)#snmp-server location Packet-City-DataCenter-Rack3
R1(config)#snmp-server community Kitten1 RO
R1(config)#snmp-server community Kitten2 RW
R1(config)#snmp-server host 192.168.10.100 version 2c Kitten1
R1(config)#snmp-server enable traps snmp linkdown linkup
R1(config)#snmp-server enable traps config
```

- `RO` 只能讀（Get）；`RW` 可讀可寫（Get + Set）。
- `snmp-server host` 指定 Trap 要送到哪個 NMS，以及用哪個版本、哪個 community。**這個例子用的是 Kitten1（RO）**，所以 NMS 只能讀，不能 Set。
- `snmp-server enable traps` 決定要送哪些 Trap（介面 up/down、設定變更等）。

SNMPv3 骨架（要用 `priv` 等級的最小設定）：

```
R1(config)#snmp-server group NOC-ADMINS v3 priv
R1(config)#snmp-server user alice NOC-ADMINS v3 auth sha AuthPassw0rd priv aes 128 PrivPassw0rd
R1(config)#snmp-server host 192.168.10.100 version 3 priv alice
```

常用驗證指令（輸出較長，考綱不需背輸出）：`show snmp`、`show snmp community`、`show snmp host`、`show snmp user`、`show snmp group`。

## 考試會怎麼考

1. **SNMP 在做什麼？** 網管：監控設備狀態、接收通知、遠端修改設定。
2. **Trap vs Inform**：Trap 不確認（unreliable）；Inform 要 Response。**陷阱：兩者都是 Agent -> NMS。**
3. **UDP port**：Agent 161、NMS 162。Get/Set 送 161；Trap/Inform 送 162。
4. **版本安全**：v1、v2c 的 community 是**明文**；只有 v3 有認證與加密。
5. **訊息歸類**：讀 = Get/GetNext/GetBulk；寫 = Set；`SetBulk` 不存在。
6. 預設 community：`public` = RO，`private` = RW。

## Exam Keywords

| English term | 中文 | 一句英文定義（考試措辭）|
|---|---|---|
| SNMP（Simple Network Management Protocol） | 簡易網路管理協定 | Monitors and manages network devices; the NMS can read variables, change settings, and receive notifications. |
| NMS（Network Management Station） | 網管站 | The SNMP server that manages the managed devices and runs the SNMP Manager software. |
| SNMP Agent | SNMP 代理程式 | Software on the managed device that answers the NMS and sends notifications; listens on UDP 161. |
| MIB（Management Information Base） | 管理資訊庫 | The structure on a managed device that holds the variables managed by SNMP. |
| OID（Object ID） | 物件識別碼 | A hierarchical identifier for each variable in the MIB. |
| Get / GetNext / GetBulk | 讀取訊息 | Read messages sent from the NMS to the agent; GetBulk was introduced in SNMPv2. |
| Set | 寫入訊息 | Sent from the NMS to the agent to change the value of a variable. |
| Trap | 陷阱通知 | An unacknowledged notification sent from the agent to the NMS on UDP 162. |
| Inform | 告知通知 | A notification from the agent to the NMS that is acknowledged with a Response. |
| community string | 社群字串 | The plain-text password used by SNMPv1 and SNMPv2c; RO allows read-only access and RW allows read and write. |

## 記憶口訣

- **161 被問（Agent 被 Get），162 被報（NMS 被 Trap）**：Agent 在 161 等你問，NMS 在 162 等它報。
- 訊息四類：**讀、寫、報、回**（Read、Write、Notification、Response）。
- v3 安全三級：**noauth（裸奔）< auth（只驗身分）< priv（驗身分又加密）**。

## Check-in

**Q1.** 下列哪些 SNMP 訊息是 NMS 用來「讀取」資訊的？（選兩個）
A. Trap　B. Get　C. Set　D. GetNext　E. Inform

**Q2.** 設備的 G0/1 介面 down，它主動送出一個不需要 NMS 確認的訊息到 NMS。這是哪個訊息、目的地 UDP port 是多少？

**Q3.** 為什麼 SNMPv2c 不適合在不安全的網路使用？SNMPv3 用什麼等級才能同時有認證與加密？

<!-- AI-ONLY -->
**Q1 答案：B、D。** Get 與 GetNext（還有 GetBulk，但這題未列）。Trap/Inform 是 Agent -> NMS；Set 是寫入。

**Q2 答案：Trap，UDP 162。** Trap 不確認；Inform 需要 Response，題目說「不需要確認」所以是 Trap。

**Q3 答案：** v2c 的 community string 與內容都是明文，可被抓封包看到；v3 用 `authPriv`（IOS 關鍵字 `priv`）才同時有認證與加密。

**答錯引導：** Q2 若答 161，問「Trap 是誰送給誰？誰在聽哪個 port？」
<!-- /AI-ONLY -->

## 來源

- 逐字稿 HXu0Ifj0oWU（訊息類型、port、版本、community 範例）。
- SNMP agent 預設關閉、設定 community/host/user 才開啟 UDP 161/162：https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9500/software/release/17-7/configuration_guide/nmgmt/b_177_nmgmt_9500_cg/configuring_simple_network_management_protocol.html
- IOS 12.2(33)SRE 起須手動設定 community：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/snmp/command/nm-snmp-cr-book/nm-snmp-cr-s5.html
