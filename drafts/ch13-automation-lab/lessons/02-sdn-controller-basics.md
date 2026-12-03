---
id: ch13-l02
title: SDN 與 Controller：把大腦集中起來
days: [59]
videos: [4tsBgMCPVuc]
exam: [6.2, 6.3]
xp: 10
---

## 故事鉤子

Rooty 在牆上畫了一座城市：一百個路口，每個路口都有一位交警各自決定怎麼指揮。「現在，」他說，「把所有交警的『腦』拿掉，換成一個中央調度中心。路口的人只管照指令揮旗。」你問：「那中央調度中心要怎麼跟路口講話？」Rooty 難得微笑：「這題問得好。」

## 比喻

叮！傳統網路像「每個路口各有一位聰明交警」，每位自己看路況、自己決定。**軟體定義網路（SDN，Software-Defined Networking）** 像「導航中心」：中心掌握全城路況、算好路線，再用無線電（南向，**southbound**）通知每個路口怎麼放行；而你想問導航中心問題時，用手機 App（北向，**northbound**）去問它。

> 比喻在此為止：真實 SDN 的 controller 不一定接管全部決策，各家方案集中的程度不同；而 southbound / northbound 只是圖上的相對位置（controller 在上、設備在下），不是實體方向，也不是實體介面。

## 正式說明

**軟體定義網路（SDN）**：把控制平面（control plane）**集中**到一個叫 **控制器（controller）** 的應用程式裡的網路做法。也叫軟體定義架構（software-defined architecture）或 **控制器導向網路（controller-based networking）**。

- 你在 WLAN 章節看過類似概念：WLC（Wireless LAN Controller，無線區域網路控制器）把 AP（Access Point）的許多功能集中，AP 主要只剩轉送。
- 傳統：每台路由器自己跑 OSPF（Open Shortest Path First）、自己算路。SDN：controller 計算路由並「程式化」各設備的 data plane。
- 實際上各家方案集中的程度不同（全部或只集中部分 control plane 功能），Controller 和設備的分工因產品而異。

```
          [ App / 腳本 ]
                │  Northbound Interface (NBI)  ← REST API
          ┌─────┴──────┐
          │ Controller │   (集中的 control plane)
          └─────┬──────┘
                │  Southbound Interface (SBI)
        ┌───────┼───────┐
       R1      R2      SW1   (只剩 data plane 轉送)
```

### SBI 與 NBI

| | 南向介面（SBI，Southbound Interface） | 北向介面（NBI，Northbound Interface） |
|---|---|---|
| 連接 | Controller ↔ 被管理設備 | App / 使用者 ↔ Controller |
| 用途 | Controller 收集設備資訊（拓樸、介面、IP 設定）並下達設定、操作 data plane 表格 | 讓人或程式存取 controller 蒐集的資料、對 controller 下指令，再由它經 SBI 改網路 |
| 常見例子 | OpenFlow、Cisco OpFlex、NETCONF（Network Configuration Protocol，RFC 6241）、RESTCONF（RFC 8040）；部分舊教材另提到 Cisco onePK（現行考綱不考，其狀態以 Cisco 官方公告為準） | **REST API**（Representational State Transfer API） |

兩者都不是實體介面，而是「軟體介面」：通訊協定 + **應用程式介面（API，Application Programming Interface）**（讓程式之間交換資料的介面）。

NBI 的典型流程：App 對 controller 的 REST API 送出 **GET** 請求 → controller 回傳 **JSON**（JavaScript Object Notation）或 **XML**（eXtensible Markup Language）等結構化資料。（下一課起會詳談。）

### SDN vs 傳統網路的自動化

傳統網路一樣能自動化：用 Python 經 SSH 批次推設定，或用正規表達式（regular expression）去解析 `show interfaces` 這類給人看的文字輸出。但 SDN controller 的優勢：

- 有**全網視野**與集中資料，方便全網分析（analytics）。
- NBI 直接給 JSON/XML，不用再寫腳本去「解析 show 輸出」。
- 內建工具易用，即使不會寫程式也能受益；會寫程式的人還能經 API 串第三方 App。

結論：**SDN 只是網路自動化的一種手段，不等於自動化本身。**

## 考試會怎麼考

1. **哪些功能會被集中到 controller？** 計算路由（control plane）。轉送封包、NAT、ACL 判斷、加 VLAN tag 都是 data plane。
2. **SBI vs NBI 搞混**：
   - SBI：controller ↔ 設備。
   - NBI：App ↔ controller（REST API）。
   - 記法：Controller 在圖的中間，**往下（South）** 找設備，**往上（North）** 找 App。
3. **SBI 例子（選兩個）**：OpenFlow、OpFlex、NETCONF、RESTCONF（部分舊題庫可能仍出現 onePK，現行考綱不考）。REST API 在考題中通常指 NBI（App ↔ controller）。
4. 陷阱：SBI/NBI **不是實體介面**，不是某個 port。
5. 陷阱：「SDN 的 data plane 被集中到 controller」是錯的，**集中的是 control plane**。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| SDN (software-defined networking) | 軟體定義網路 | An approach to networking that centralizes the control plane into an application called a controller. |
| controller | 控制器 | The application that centralizes control plane functions and programs the data planes of the managed devices. |
| controller-based networking | 控制器導向網路 | Another name for SDN, also called software-defined architecture. |
| southbound interface (SBI) | 南向介面 | The software interface used for communication between the controller and the network devices it manages. |
| northbound interface (NBI) | 北向介面 | The software interface that lets apps access the controller's data and make changes through it, typically a REST API. |
| API (application programming interface) | 應用程式介面 | A software interface that allows two applications to exchange data. |
| OpenFlow / OpFlex / NETCONF / RESTCONF | 南向介面的例子 | Common examples of southbound interfaces (legacy materials may also mention Cisco onePK, which is not on the current exam topics). |
| centralized control plane | 集中式控制平面 | Control plane functions, such as calculating routes, are moved from each device to the controller. |

## 記憶口訣

**「南向管設備，北向接 App」**：S 像 Switch（設備）在下面，N 像 New app 在上面。

## Check-in

**Q1.** Which two protocols or interfaces are examples of a southbound interface (SBI) in an SDN architecture? (Choose two.)
A. REST API (NBI)　B. OpenFlow　C. Cisco OpFlex　D. JSON

**Q2.** What is the primary purpose of a southbound interface (SBI)?
A. To allow end-user applications to query the controller for device inventory
B. To enable communication between the SDN controller and the network devices it manages
C. To encrypt data plane packets between two hosts
D. To replace physical Ethernet cables with wireless links

**Q3.** A Python script sends an HTTP GET request to an SDN controller to retrieve a list of all managed switches. Which interface does the script use?
A. Southbound interface (SBI)
B. Northbound interface (NBI)
C. Console interface
D. Data plane interface

<!-- AI-ONLY -->
**Q1 答案：B、C。** 中文大意：下列哪兩項是 SDN 架構中的南向介面（SBI）範例？（選兩個）OpenFlow 與 Cisco OpFlex（以及 NETCONF、RESTCONF）都是 controller 與網路設備之間溝通的 SBI。A：REST API 通常是 App 與 controller 之間的 NBI；D：JSON 是資料序列化格式，不是介面。
**Q2 答案：B。** 中文大意：南向介面（SBI）的主要用途是什麼？SBI 負責讓 controller 與被管理設備交換資訊（收集拓樸、介面、設定）並下達規則或設定。A 是 NBI 的用途；C、D 與 SBI 無關。
**Q3 答案：B。** 中文大意：一個 Python 腳本送出 HTTP GET 向 SDN controller 查詢交換器清單，走的是哪個介面？App／腳本對 controller 溝通走的是北向介面（NBI），通常採用 REST API。
<!-- /AI-ONLY -->

## 來源

- CCNA 200-301 v1.1 考綱 6.2、6.3.a（Separation of control plane and data plane）、6.3.b（Northbound and Southbound APIs）— https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）
- NETCONF（RFC 6241）— https://www.rfc-editor.org/rfc/rfc6241 ；RESTCONF（RFC 8040）— https://www.rfc-editor.org/rfc/rfc8040 ；OpFlex／OpenFlow 屬 SBI 的定位（經 WebSearch 摘要確認，原文未直接開啟）；onePK 的停產狀態本次查核未能找到官方公告，已刪除「EOL」宣稱。
