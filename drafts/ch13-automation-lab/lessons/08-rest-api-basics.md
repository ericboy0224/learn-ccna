---
id: ch13-l08
title: REST API 基礎：CRUD、HTTP Verb 與狀態碼
days: [61]
videos: [Luei0p-2h10]
exam: [6.5]
xp: 10
---

## 故事鉤子

Hex 傳來一則挑釁：「你的控制器只會回 `404` 吧？」Switchy 嚇了一跳：「叮！404 是什麼意思？是我們家的門牌號碼嗎？」Rooty 搖頭：「那是 HTTP（HyperText Transfer Protocol）的回應碼。想跟 controller 說話，你得先學會它的語言：**請求（request）與回應（response）**。」

## 比喻

叮！REST API 像「餐廳點餐」：
- 你（client）對櫃檯（server）說：「我要 **看**菜單（GET）／**點**一份新餐（POST）／**改**餐點內容（PUT/PATCH）／**取消**訂單（DELETE）」。
- 每次點餐，櫃檯都**不記得你上一次來過**（無狀態，stateless），所以每次都要重新出示會員卡（驗證，authentication）。
- 櫃檯回你一個狀態：「OK（2xx）」「沒這道菜（404）」「廚房著火了（500）」。

> 比喻在此為止：真實的 REST 請求是由程式送出、以 HTTP 傳輸，每個請求都帶明確的 verb、URI 與 header；POST/PUT/PATCH 的差別（新增、整份取代、局部修改）也比「點餐」細緻。

## 正式說明

### API 與 REST

- **應用程式介面（API，Application Programming Interface）**：讓兩個應用程式交換資料的軟體介面。
- 在 SDN：apps ↔ controller 用 **NBI**（通常是 **REST API**）；controller ↔ 設備用 **SBI**（例如 NETCONF、RESTCONF 等）。
- **REST**（表現層狀態轉換）= **RE**presentational **S**tate **T**ransfer。REST 不是某個特定 API，而是**設計 API 的規則框架**；符合的叫 REST-based / **RESTful** API。
- REST 通常搭配 **HTTP**（HyperText Transfer Protocol）（或加密的 **HTTPS**，HTTP Secure）傳輸，但兩者不是同一件事：HTTP 是協定，REST 是框架。CCNA 可假設 REST 用 HTTP。

### CRUD ↔ HTTP verb

CRUD = Create、Read、Update、Delete，是對資料做的四種基本操作；HTTP 動詞（HTTP verb，也稱 method）與它們一一對應。

| CRUD | 意義 | HTTP verb | 例子 |
|---|---|---|---|
| **C**reate | 建立新資料 | **POST** | 新增一個 `ip_address` 變數 |
| **R**ead | 讀取資料 | **GET** | 詢問 `ip_address` 的值 |
| **U**pdate | 修改資料 | **PUT** / **PATCH** | 把 `ip_address` 改成別的值 |
| **D**elete | 刪除資料 | **DELETE** | 刪掉 `ip_address` |

> 補充：PUT 通常用來「整份取代」，PATCH 用來「局部修改」；有時 PUT 也能用來建立。考試以「PUT / PATCH = Update」為主。

### HTTP 請求（request）長什麼樣

```
 [IP header][TCP header][ HTTP verb + URI ][ headers ][ data/body ]
```

- **URI**（Uniform Resource Identifier）：指出要存取哪個資源。URL（Uniform Resource Locator）是 URI 的一種。
- URI 的三段：**協定（scheme）**，如 `https`；**主機（authority）**，即主機位址／名稱；**路徑（path）**，即資源路徑。

```
https://sandboxdnac.cisco.com/dna/intent/api/v1/network-device
└scheme┘ └────── authority ──┘ └──────────── path ─────────────┘
```

- **標頭（header）** 帶額外資訊，例如 `Accept: application/json`（告訴 server「我接受 JSON」）、`Content-Type: application/json`（說明送出的 body 是 JSON）、`X-Auth-Token: <token>`（Cisco DNA Center 用來帶驗證權杖 token）。

### HTTP 回應（response）狀態碼（status code）

第一位數字代表類別：

| 類別 | 意義 | 常見例子 |
|---|---|---|
| **1xx** | Informational | 102 Processing |
| **2xx** | Successful（成功） | **200 OK**、**201 Created**（常見於 POST 建立成功） |
| **3xx** | Redirection（需再採取動作） | 301 Moved Permanently |
| **4xx** | Client error（請求有問題） | **401 Unauthorized**（需要驗證）、403 Forbidden、**404 Not Found** |
| **5xx** | Server error（請求合法，但 server 做不到） | **500 Internal Server Error** |

> 校正提醒：逐字稿把「需要驗證」的例子寫成 403 並稱 unauthorized。標準 HTTP 中，**401 Unauthorized** 才是「需要驗證（authenticate）」；**403 Forbidden** 是「已知道你是誰，但沒有權限」。考試以 4xx = client error 為主，記住 401/403/404 的差別最安全。

### REST 的特性（必背三個）

1. **客戶端-伺服器架構（client-server）**：client 用 API call（HTTP 請求）存取 server 資源；兩邊可獨立演進，只要介面別壞。
2. **無狀態（stateless）**：每個請求都是獨立事件，server 不記得之前的請求；若需要驗證，**每次請求都要帶驗證資訊**。
   - 澄清：HTTP 底下雖用有狀態的 TCP，但 HTTP/REST 本身仍是 stateless（各層功能獨立）。
3. **可快取／不可快取（cacheable / non-cacheable）**：必須**支援**快取；不是每個資源都得可快取，但可快取的資源要被標示成可快取。

REST 六大限制：uniform interface、client-server、stateless、cacheable、layered system、（可選）code-on-demand。

## 考試會怎麼考

1. **CRUD 配對**：Create=POST、Read=GET、Update=PUT/PATCH、Delete=DELETE。
2. **狀態碼類別**：成功是 2xx；找不到資源是 404；client 請求有問題是 4xx；server 掛了是 5xx。
3. **哪個不是 REST 的限制？** Stateful（REST 是 stateless）。
4. **URI scheme**：REST API 的 scheme 通常是 HTTPS（或 HTTP）。
5. 陷阱：REST ≠ HTTP；REST 是 stateless，即使它跑在有狀態的 TCP 上；GET 是 Read，不是 Create。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| REST / RESTful API | REST 風格 API | A framework of rules for designing APIs, commonly used over HTTP or HTTPS; REST is not a specific API or protocol. |
| CRUD | 建立／讀取／更新／刪除 | Create, Read, Update, Delete: the four basic operations performed on data. |
| HTTP verb (method) | HTTP 動詞 | POST = create, GET = read, PUT/PATCH = update, DELETE = delete. |
| URI | 統一資源識別碼 | Uniform Resource Identifier: identifies the resource and consists of a scheme, an authority and a path. |
| HTTP status code | HTTP 狀態碼 | The code in a response whose first digit gives the class: 1xx informational, 2xx successful, 3xx redirection, 4xx client error, 5xx server error. |
| stateless | 無狀態 | Each request is an independent event, so the server does not store information about previous requests and authentication is needed on every request. |
| client-server architecture | 客戶端－伺服器架構 | The client uses API calls to access resources on the server, and each side can evolve independently as long as the interface does not break. |
| cacheable | 可快取 | REST must support caching, and resources that can be cached must be declared as cacheable. |

## 記憶口訣

**「PGPD」→ Post Get Put Delete = Create Read Update Delete**；或「新增 POST、查 GET、改 PUT、刪 DELETE」。
狀態碼看第一位：**2 好、3 搬、4 你錯、5 我錯**。

## Check-in

**Q1.** 對一個不存在的資源送 GET，預期回應碼是？

**Q2.** 要「建立」一筆新資料，用哪個 HTTP verb？成功時常見回應碼？

**Q3.** 為什麼 REST 是 stateless？對驗證有什麼影響？

<!-- AI-ONLY -->
**A1.** 404 Not Found。

**A2.** POST；成功常見 201 Created（也可能是 200 OK，視 API 實作而定）。

**A3.** 每個請求都是獨立事件，server 不保存先前請求的資訊；所以每個請求都要自帶驗證資訊（例如 token 或 Basic auth）。
<!-- /AI-ONLY -->
