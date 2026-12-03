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
- 依 **RFC 3986**，URI 的完整結構包含三個核心部分加上兩個選用部分：**協定（scheme）**（如 `https`）、**主機（authority）**（主機名稱或 IP，可含埠號）、**路徑（path）**（資源路徑），以及選用的 **查詢參數（query，以 `?` 開頭，常用於 REST 篩選條件如 `?role=ACCESS`）** 與 **片段（fragment，以 `#` 開頭，由用戶端處理）**。

```
https://sandboxdnac.cisco.com/dna/intent/api/v1/network-device?role=ACCESS
└scheme┘ └────── authority ──┘ └──────────── path ─────────────┘ └── query ──┘
```

- **標頭（header）** 帶額外資訊，例如 `Accept: application/json`（告訴 server「我接受 JSON」）、`Content-Type: application/json`（說明送出的 body 是 JSON）、`X-Auth-Token: <token>`（Cisco Catalyst Center 用來帶驗證權杖 token）。

### REST API 常見驗證類型（Authentication Types，考綱 6.5）

因為 REST 是無狀態（stateless）的，每次請求都必須自帶身分憑證。CCNA 常見的 REST API 驗證方式：

| 類型 | 運作方式 | 常見場景與注意 |
|---|---|---|
| **無驗證（No Auth）** | 不帶任何憑證 | 僅限公開唯讀 API，正式網路管理介面絕不應使用 |
| **基本驗證（Basic Auth）** | 在 `Authorization: Basic <base64>` 標頭中送出 `username:password` 的 Base64 編碼 | **Base64 只是編碼、不是加密**，必須搭配 **HTTPS（TLS）** 保護；常用於第一步向 controller 換取 token |
| **API 金鑰（API Key）** | 預先核發一組固定金鑰字串，通常放在自訂 header（如 `X-API-Key`）或 query 參數中 | 實作簡單，適合服務對服務呼叫；放在 header 比放在 URL query 更安全（避免出現在存取日誌） |
| **權杖驗證（Token / Bearer Auth，如 JWT、OAuth 2.0）** | 先用帳密或授權流程換取有時效性的 token，後續每個請求在 header（常見 `Authorization: Bearer <token>` 或 Cisco Catalyst Center 的 `X-Auth-Token: <token>`）帶上 | 不必每次送出帳密、token 可設定過期時間與權限範圍，是現代 REST API（含 Catalyst Center）主流做法 |

### HTTP 回應（response）狀態碼（status code，RFC 9110）

第一位數字代表類別：

| 類別 | 意義 | 常見例子 |
|---|---|---|
| **1xx** | Informational（資訊性回應） | 100 Continue、101 Switching Protocols |
| **2xx** | Successful（成功） | **200 OK**、**201 Created**（常見於 POST 建立成功）、204 No Content（常見於 DELETE 成功） |
| **3xx** | Redirection（重新導向，需再採取動作） | 301 Moved Permanently、302 Found |
| **4xx** | Client error（用戶端請求有問題） | 400 Bad Request、**401 Unauthorized**（未驗證／需要提供有效憑證）、**403 Forbidden**（已辨識身分但無權限）、**404 Not Found**（找不到資源） |
| **5xx** | Server error（請求合法，但伺服器端出錯） | **500 Internal Server Error**、503 Service Unavailable |

> 易混淆辨別：依 RFC 9110，**401 Unauthorized** 實際語意是「未通過驗證（unauthenticated），請附上憑證重試」；**403 Forbidden** 則是「伺服器知道你是誰，但你沒有權限存取該資源」。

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
| URI | 統一資源識別碼 | Uniform Resource Identifier: identifies a resource and consists of scheme, authority, path, and optional query and fragment (RFC 3986). |
| authentication types | 驗證類型 | Methods used to authenticate REST API requests, such as Basic authentication, API keys, and Bearer/token-based authentication (e.g., OAuth 2.0 / JWT). |
| HTTP status code | HTTP 狀態碼 | The code in a response whose first digit gives the class: 1xx informational, 2xx successful, 3xx redirection, 4xx client error, 5xx server error. |
| stateless | 無狀態 | Each request is an independent event, so the server does not store information about previous requests and authentication is needed on every request. |
| client-server architecture | 客戶端－伺服器架構 | The client uses API calls to access resources on the server, and each side can evolve independently as long as the interface does not break. |
| cacheable | 可快取 | REST must support caching, and resources that can be cached must be declared as cacheable. |

## 記憶口訣

**「PGPD」→ Post Get Put Delete = Create Read Update Delete**；或「新增 POST、查 GET、改 PUT、刪 DELETE」。
狀態碼看第一位：**2 好、3 搬、4 你錯、5 我錯**。

## Check-in

**Q1.** A client sends an HTTP GET request for a device ID that does not exist on the controller. Which HTTP status code is expected?
A. 200 OK　B. 301 Moved Permanently　C. 404 Not Found　D. 500 Internal Server Error

**Q2.** Which HTTP verb maps to the **Create** operation in CRUD, and which status code commonly indicates that a new resource was created?
A. GET; 200 OK
B. POST; 201 Created
C. PUT; 401 Unauthorized
D. DELETE; 301 Moved Permanently

**Q3.** Why must a client include authentication credentials (such as a token) in every REST API request?
A. Because REST is stateless and the server does not store session state between requests
B. Because REST always runs over UDP instead of TCP
C. Because JSON cannot store usernames
D. Because HTTP status codes expire every second

<!-- AI-ONLY -->
**Q1 答案：C。** 中文大意：用戶端對不存在的設備 ID 送出 GET，預期哪個狀態碼？找不到目標資源為 `404 Not Found`（4xx client error）。
**Q2 答案：B。** 中文大意：哪個 HTTP verb 對應 CRUD 的 Create，成功建立新資源常見哪個狀態碼？Create 對應 `POST`，建立成功常見 `201 Created`（部分 API 亦可能回 `200 OK`）。
**Q3 答案：A。** 中文大意：為何每個 REST API 請求都要自帶驗證資訊？因為 REST 具備 stateless（無狀態）特性，伺服器不保存先前請求的對話狀態，因此每次請求都必須自帶憑證（如 Basic Auth、API key 或 token）。B 錯（HTTP/HTTPS 通常跑在 TCP 上，但 HTTP/REST 本身仍是 stateless）。
<!-- /AI-ONLY -->

## 來源

- IETF RFC 9110：HTTP Semantics（HTTP 方法與狀態碼語意，含 401 Unauthorized vs 403 Forbidden）— https://www.rfc-editor.org/rfc/rfc9110 （經 WebSearch 摘要確認，原文未直接開啟）
- IETF RFC 3986：Uniform Resource Identifier (URI): Generic Syntax（scheme、authority、path、query、fragment）— https://www.rfc-editor.org/rfc/rfc3986 （經 WebSearch 摘要確認，原文未直接開啟）
- Roy Fielding (2000)：REST 六大架構限制（Client-Server、Stateless、Cacheable、Layered System、Uniform Interface、Code-on-Demand）— 經 WebSearch 查詢文獻摘要
- CCNA 200-301 v1.1 考綱 6.5（Describe characteristics of REST-based APIs: authentication types, CRUD, HTTP verbs, and data encoding）— https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）。
- 備註：部分早期教學影片曾將「需要驗證」誤標為 403，本課已依 RFC 9110 校正為 401 Unauthorized（未驗證）與 403 Forbidden（無權限）。
