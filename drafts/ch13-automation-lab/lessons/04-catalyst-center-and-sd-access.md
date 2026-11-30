---
id: ch13-l04
title: Catalyst Center 與 SD-Access：園區網路的中央司令部
days: [59, 61]
videos: [Fn_kAv35W5A, Luei0p-2h10]
exam: [6.2, 6.3]
xp: 10
---

> 編寫備註：本課的 Catalyst Center 名稱沿革、AI 功能與「它提供 REST API、回傳 JSON」出自逐字稿；underlay / overlay / fabric、SD-Access 的 VXLAN / LISP 細節**逐字稿沒有**，是依 CCNA 200-301 考綱的常見知識補充。

## 故事鉤子

Rooty 把你帶到機房最角落，一台黑色伺服器靜靜發光。「全園區四百台交換器的 VLAN、ACL、QoS 政策，都從這裡下指令。」Switchy 小聲說：「叮！所以以前我們是挨家挨戶敲門，現在是……里長廣播？」Rooty：「這叫意圖導向網路（intent-based networking），講人話，就是『我說我要什麼，系統負責做到』。」

## 比喻

叮！**傳統園區網路**像一棟老舊大樓，每層樓的管理員各自有一本規則手冊，規則改了得一層一層去更新。**軟體定義存取（SD-Access，Software-Defined Access）** 像把大樓改成「智慧大樓」：實體走廊與電梯（底層網路，**underlay**）照舊，上面再疊一套虛擬的專屬通道和門禁（疊加網路，**overlay**），而中控室（**Catalyst Center**）用一個畫面管理全部。實體 + 虛擬合起來的整體，就叫網路結構（**fabric**）。

> 比喻在此為止：overlay 不是多拉一條線，而是在同一批實體設備上用隧道（封裝）建出的邏輯網路；中控室也不代表設備自己不再轉送封包，轉送仍由 fabric 內的設備完成。

## 正式說明

### Cisco Catalyst Center（前身 DNA Center，Digital Network Architecture Center）

- 逐字稿：Catalyst Center **以前叫 DNA Center**，是 Cisco 的 SDN controller（controller-based networking 的產品）。
- 它對上提供 **REST API（NBI）**，對下用 SBI 管理設備；可用 Postman 之類工具對它送 REST 請求，拿回 **JSON** 格式的設備清單等資料（Day 61 會實作）。
- 內建 AI 功能（上一課：AI Network Analytics、MRE、AI Endpoint Analytics、AI-enhanced RRM）。
- 常見功能分區（補充）：**Design**（設計）、**Policy**（政策）、**Provision**（部署）、**Assurance**（保證／監控分析）。

### 傳統園區 vs Controller-based（補充）

| 項目 | 傳統園區網路 | Controller-based（如 Catalyst Center） |
|---|---|---|
| 設定方式 | 逐台 CLI（SSH/Console） | 在 controller 集中下政策，由它推到設備 |
| Control plane | 分散，每台自己跑 | 集中（至少部分功能）到 controller |
| 全網視野 | 沒有，要自己彙整 | controller 有全網拓樸與資料 |
| 政策一致性 | 容易 config drift | 由中央政策確保一致 |
| 自動化 | 要自己寫 script | 內建工具 + API |

### SD-Access 的三個詞（補充）

- **底層網路（underlay）**：實體網路，也就是交換器、路由器、線路，負責 IP 連線把所有 fabric 設備串起來。
- **疊加網路（overlay）**：疊在 underlay 上的**虛擬網路**，用**隧道（tunnel）**承載使用者流量。SD-Access 的 overlay 以 **VXLAN**（Virtual Extensible LAN）做 data plane 封裝，以 **LISP**（Locator/ID Separation Protocol）做 control plane，並用 **Cisco TrustSec** 的標籤做政策分群（細節以官方文件為準）。
- **網路結構（fabric）**：underlay + overlay 組成的整體。fabric 內常見角色：**邊緣節點（edge node）**（接終端裝置）、**邊界節點（border node）**（連出 fabric 外部）、**控制平面節點（control plane node）**（記錄端點位置）。
- SD-Access 由 **Catalyst Center** 管理；SD-WAN（Software-Defined WAN）則是把類似的 controller 概念用在 WAN（本章不展開）。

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

**Q1.** 在 SD-Access 中，哪一層是實體的交換器與線路？

**Q2.** Catalyst Center 以前的名稱是什麼？

**Q3.** 一位工程師想「對 controller 查詢設備清單」，會用哪個介面？

<!-- AI-ONLY -->
**A1.** Underlay。

**A2.** DNA Center。

**A3.** NBI（REST API），回傳通常是 JSON。
<!-- /AI-ONLY -->
