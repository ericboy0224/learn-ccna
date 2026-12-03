---
id: ch13-l04
title: Catalyst Center 與 SD-Access：園區網路的中央司令部
days: [59, 61]
videos: [Fn_kAv35W5A, Luei0p-2h10]
exam: [6.2, 6.3]
xp: 10
---

## 故事鉤子

Rooty 把你帶到機房最角落，一台黑色伺服器靜靜發光。「全園區四百台交換器的 VLAN、ACL、QoS 政策，都從這裡下指令。」Switchy 小聲說：「叮！所以以前我們是挨家挨戶敲門，現在是……里長廣播？」Rooty：「這叫意圖導向網路（intent-based networking），講人話，就是『我說我要什麼，系統負責做到』。」

## 比喻

叮！**傳統園區網路**像一棟老舊大樓，每層樓的管理員各自有一本規則手冊，規則改了得一層一層去更新。**軟體定義存取（SD-Access，Software-Defined Access）** 像把大樓改成「智慧大樓」：實體走廊與電梯（底層網路，**underlay**）照舊，上面再疊一套虛擬的專屬通道和門禁（疊加網路，**overlay**），而中控室（**Catalyst Center**）用一個畫面管理全部。實體 + 虛擬合起來的整體，就叫網路結構（**fabric**）。

> 比喻在此為止：overlay 不是多拉一條線，而是在同一批實體設備上用隧道（封裝）建出的邏輯網路；中控室也不代表設備自己不再轉送封包，轉送仍由 fabric 內的設備完成。

## 正式說明

### Cisco Catalyst Center（前身 DNA Center，Digital Network Architecture Center）

- **Cisco Catalyst Center**（以前叫 **Cisco DNA Center**）是 Cisco 園區與無線網路的意圖導向網路（intent-based networking）中央管理與自動化控制器。
- 它對上提供 **REST API（NBI）**，對下透過 SBI（如 NETCONF、SSH、SNMP 等）管理與設定設備；可用 Postman 或 Python 對它送 REST 請求，拿回 **JSON** 格式的設備清單等資料（本節第 9 課會實戰示範）。
- 內建 AI 功能（上一課：AI Network Analytics、MRE、AI Endpoint Analytics、AI-Enhanced RRM）。
- 四大核心功能分區（DPPA）：**Design**（設計：站點階層、IP 池、憑證）、**Policy**（政策：分段與 QoS 意圖）、**Provision**（部署：自動化推送設定與 Plug-and-Play）、**Assurance**（保證：遙測監控、健康度與排錯）。

### 傳統園區 vs Controller-based

| 項目 | 傳統園區網路 | Controller-based（如 Catalyst Center） |
|---|---|---|
| 設定方式 | 逐台 CLI（SSH/Console） | 在 controller 集中定義意圖與政策，由它推到設備 |
| 控制與管理模式 | 分散式，每台設備獨立設定與維運 | 由 controller 集中管理與編排；在 SD-Access 中另由專門的 fabric 節點集中維護端點對應表 |
| 全網視野 | 沒有，要自己彙整 | controller 有全網拓樸、健康度與遙測資料 |
| 政策一致性 | 容易發生 configuration drift | 由中央政策確保全網一致 |
| 自動化 | 要自己寫 script 解析 CLI | 內建自動化工具 + 北向 REST API |

### SD-Access 的三個詞（Underlay、Overlay、Fabric）

- **底層網路（underlay）**：實體網路，也就是交換器、路由器、線路，通常跑 IGP（例如 IS-IS 或 OSPF；實際依部署方式而定）提供所有 fabric 設備之間的 IP 連線（讓設備的 Loopback 位址彼此可達）。
- **疊加網路（overlay）**：疊在 underlay 上的**虛擬網路**，用**隧道（tunnel）**承載使用者流量，讓邏輯分段與實體位置解耦。SD-Access 的 overlay 分成三個角色：
  - **Data plane**：**VXLAN**（Virtual Extensible LAN，封裝於 UDP，標準埠 4789）做隧道封裝。
  - **Control plane**：**LISP**（Locator/ID Separation Protocol）維護「端點識別（EID）↔ 所在邊緣交換器位置（RLOC）」的對應資料庫。
  - **Policy plane**：**Cisco TrustSec** 搭配 Cisco ISE 核發的 **SGT**（Scalable Group Tag / Security Group Tag），把安全群組標籤帶進封裝裡，做到跨園區一致的微隔離（micro-segmentation）。
- **網路結構（fabric）**：underlay + overlay 合起來的整體。fabric 內的常見設備角色：
  - **邊緣節點（edge node）**：接終端設備（PC、AP、IP 電話），負責 VXLAN 封裝／解封裝並作為分散式 anycast gateway。
  - **控制平面節點（control plane node）**：執行 LISP map server／resolver，記錄所有端點在哪一台 edge node 底下。（注意：**Catalyst Center 負責集中編排與管理 SD-Access**，LISP 端點對應資料庫本身是跑在 fabric 的 Control Plane Node 上，不要把兩者混為一談。）
  - **邊界節點（border node）**：連接 SD-Access fabric 與外部網路（網際網路、WAN、資料中心或傳統非 fabric 網路）。
  - **中繼節點（intermediate node）**：在 underlay 中負責高速轉送 VXLAN 封包的交換器／路由器，不需處理 LISP 或 SGT。
- SD-Access 由 **Catalyst Center** 集中管理；**SD-WAN**（Software-Defined WAN）則是把類似的 controller 概念用在廣域網路（WAN）。

```
        [ Catalyst Center ]   <- NBI: REST API (JSON)
               │ SBI
   ┌───────────┼───────────┐
 [Border]   [Edge]       [Edge]    <- Fabric 節點
   ═══════ Overlay (VXLAN 隧道) ═══════
   ─────── Underlay (實體線路 / IP 連線) ───────
```

## 考試會怎麼考

1. **名稱題**：DNA Center = 現在的 Catalyst Center。
2. **三個詞配對**：實體網路 = underlay；虛擬隧道網路 = overlay；兩者合起來 = fabric。
3. **傳統 vs controller-based**：逐台 CLI、分散 control plane = 傳統；集中管理、API、全網視野 = controller-based。
4. 陷阱：Catalyst Center 的北向是 **REST API**，南向則是透過 SBI 與設備溝通；不要把 REST 當成 SBI。
5. 陷阱：overlay 是「虛擬」，underlay 才是真的設備與線路；別顛倒。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| Cisco Catalyst Center | Cisco Catalyst Center（前身 DNA Center） | Cisco's SDN controller for campus networks, formerly named DNA Center. |
| intent-based networking | 意圖導向網路 | A model in which the administrator states the desired outcome and the system works out how to achieve it. |
| SD-Access | 軟體定義存取 | Cisco's software-defined campus solution that is managed through Catalyst Center. |
| underlay | 底層網路 | The physical network of switches, routers and links that provides IP connectivity between fabric devices. |
| overlay | 疊加網路 | A virtual network built on top of the underlay that carries user traffic through tunnels. |
| fabric | 網路結構 | The overall network formed by the underlay and the overlay. |
| northbound REST API | 北向 REST API | The interface through which an app queries Catalyst Center and receives structured data such as JSON. |

## 記憶口訣

**「Under 是地基，Over 是屋頂，Fabric 是整棟樓」。**

## Check-in

**Q1.** In a Cisco SD-Access architecture, which term describes the physical switches, routers, and links that provide IP connectivity between fabric nodes?
A. Overlay　B. Underlay　C. Northbound API　D. TrustSec

**Q2.** What was Cisco Catalyst Center formerly named?
A. Cisco APIC-EM
B. Cisco DNA Center
C. Cisco Prime Infrastructure
D. Cisco vManage

**Q3.** An engineer writes a script to query Cisco Catalyst Center for a list of managed devices in JSON format. Which interface is the script using?
A. Southbound interface (SBI)
B. Underlay routing protocol
C. Northbound REST API (NBI)
D. VXLAN data plane

<!-- AI-ONLY -->
**Q1 答案：B。** 中文大意：在 Cisco SD-Access 架構中，哪個詞代表提供 fabric 節點之間 IP 連線的實體交換器、路由器與線路？實體網路是 underlay；疊在上面的虛擬隧道網路是 overlay；兩者合起來叫 fabric。
**Q2 答案：B。** 中文大意：Cisco Catalyst Center 以前叫什麼名字？前身是 Cisco DNA Center（Digital Network Architecture Center）。
**Q3 答案：C。** 中文大意：工程師寫腳本向 Catalyst Center 查詢 JSON 格式的設備清單，使用的是哪個介面？App／腳本呼叫 controller 走的是北向 REST API（NBI）。A 是 controller 連向底層設備用的；B 與 D 是網路層與隧道層概念。
<!-- /AI-ONLY -->

## 來源

- CCNA 200-301 v1.1 考綱 6.2、6.3（Describe controller-based, software-defined architecture: overlay, underlay, and fabric）— https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）
- Cisco Catalyst Center 四大流程（Design、Policy、Provision、Assurance）與名稱沿革 — 經 WebSearch 查詢 Cisco 官方文件摘要（https://www.cisco.com/c/en/us/products/cloud-systems-management/catalyst-center/index.html ）
- Cisco SD-Access 架構（underlay IGP（IS-IS／OSPF）、overlay VXLAN UDP 4789／LISP／TrustSec SGT、Edge／Control Plane／Border／Intermediate nodes）— 經 WebSearch 查詢 Cisco SD-Access Solution Design Guide 摘要（https://www.cisco.com/c/en/us/td/docs/solutions/CVD/Campus/cisco-sda-design-guide.html ，原始頁面未直接開啟，細節以官方文件為準）。
