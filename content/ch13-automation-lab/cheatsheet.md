# 第 13 章速查表：自動化實驗室

> 考綱範圍：CCNA 200-301 v1.1 **6.0 Automation and Programmability（10%）**（6.1–6.7）。

## 1. 三個 Plane（邏輯分層）

| Plane | 做什麼 | 例子 | 硬體 |
|---|---|---|---|
| **Data**（forwarding） | 轉送使用者資料 | 查表轉送、L2 重封裝、NAT、ACL 放行／丟棄、加拆 802.1Q tag | **ASIC** + **TCAM**（MAC 表又稱 CAM table） |
| **Control** | 建表、替 data plane 做決定 | OSPF、ARP、STP、MAC 學習 | CPU（依平台有硬體輔助） |
| **Management** | 管理設備本身 | SSH、Telnet、Syslog、SNMP、NTP | CPU |

- 傳統網路：control + data 皆為**分散式（distributed）**。
- SDN（controller-based）：將控制／編排集中到 **controller**。

## 2. SDN、SBI／NBI 與 Cisco SD-Access

```
 [App / Script] ──NBI (REST API / JSON)──▶ [Controller] ──SBI──▶ [網路設備]
```

- **SBI（Southbound Interface）**：controller ↔ 設備。例：OpenFlow、Cisco OpFlex、NETCONF（RFC 6241）、RESTCONF（RFC 8040）；部分舊教材另提 Cisco onePK（現行考綱不考）。
- **NBI（Northbound Interface）**：App ↔ controller。例：**REST API**（回傳 JSON／XML）。兩者皆為**軟體介面**，不是實體埠。
- **Cisco Catalyst Center**（前身 DNA Center）：四大區 **Design / Policy / Provision / Assurance**。
- **SD-Access**：
  - **Underlay**：實體交換器、路由器、線路（跑 IGP 如 IS-IS 或 OSPF 提供 IP 連線）。
  - **Overlay**：建立在 underlay 上的虛擬隧道網路 — **VXLAN**（data plane，UDP 4789）、**LISP**（control plane，由 Control Plane Node 維護 EID↔RLOC 對應）、**Cisco TrustSec / SGT**（policy plane）。
  - **Fabric** = Underlay + Overlay；節點角色：Edge、Control Plane、Border（及 underlay Intermediate）。

## 3. 自動化好處

減少人為錯誤（typo）／更好擴充（scalability）／全網政策一致（防止 **configuration drift**）／降低 **OpEx**。

## 4. AI 與 Machine Learning

範圍：**AI ⊃ ML ⊃ Deep Learning**

| 類型 | 關鍵字 |
|---|---|
| Supervised | **有標籤**資料，學對應關係做分類／預測 |
| Unsupervised | **無標籤**資料，自行分群／找結構 |
| Reinforcement | agent 與環境互動，靠 **reward / penalty** 學習 |
| Deep learning | 多層人工神經網路（模仿大腦），吃資源、如黑盒子 |

- **Predictive AI**：分析歷史資料預測未來（流量壅塞、資安異常、預測性維護）。
- **Generative AI**：創造新內容（設定檔、文件、Python script），須防 **hallucination**，上線前必驗證。
- **Catalyst Center AI**：AI Network Analytics（動態 baseline／異常）、**MRE**（Machine Reasoning Engine，根因分析／修復）、AI Endpoint Analytics（終端分類）、AI-Enhanced RRM（Wi-Fi 頻道與功率）。

## 5. 設定管理與 IaC 工具（考綱 6.6 主打 Ansible、Terraform）

| 工具 | Agent | 模式 | 格式／語言 | 備註 |
|---|---|---|---|---|
| **Ansible** | 無（agentless，SSH／NETCONF／API） | **push** | **YAML** playbook（Python 開發） | 網路設定自動化最常見 |
| **Terraform** | 無（agentless，provider API） | **push**（`plan`/`apply`） | **HCL**（`.tf` 檔） | IaC 基礎設施佈建、宣告式 |
| **Puppet** | 有（預設） | **pull** | Puppet DSL **manifest**（Ruby 開發） | 舊考綱常考對比 |
| **Chef** | 有 | **pull** | Ruby **recipe / cookbook** | 舊考綱常考對比 |

- 共同點：**冪等（idempotent）**、對抗 configuration drift；皆**不是**集中 control plane 的 SDN controller。

## 6. JSON、XML、YAML（RFC 8259 / YAML 1.2）

- **JSON 6 種型態**：string `"x"`、number `5`（十進位，禁八／十六進位）、boolean `true`/`false`（小寫無引號）、`null`（無引號）、**object `{}`**（無序 key-value）、**array `[]`**（有序清單）。
- **JSON 規則**：key 必為**雙引號** string（禁單引號 `'`）；冒號分隔；pair 間逗號分隔；**禁止尾端逗號（trailing comma）**；括號成對；空白無意義；UTF-8 編碼。

| | JSON | XML | YAML |
|---|---|---|---|
| 長相 | `{ } [ ]` | `<key>v</key>` | 縮排 + `-` + `key: v`（常見 `---` 開頭） |
| 空白有意義 | 否 | 否（結構排版） | **是**（用空格，**禁 Tab**） |
| 常見用途 | REST API、RESTCONF | REST API、NETCONF | **Ansible** playbook |

## 7. REST API（RFC 9110 / RFC 3986）

| CRUD | HTTP Verb | 說明 |
|---|---|---|
| **C**reate | **POST** | 建立新資源（常見回 `201 Created`） |
| **R**ead | **GET** | 讀取資源（`200 OK`） |
| **U**pdate | **PUT** / **PATCH** | `PUT` 整份取代；`PATCH` 局部修改 |
| **D**elete | **DELETE** | 刪除資源（`200 OK` 或 `204 No Content`） |

- **URI 組成**：`scheme://authority/path?query#fragment`（後兩者選用）。
- **驗證類型（Authentication types）**：No Auth、**Basic Auth**（Base64 編碼非加密，必配 HTTPS）、**API Key**（header 優於 query）、**Token / Bearer Auth**（JWT、OAuth 2.0、Catalyst Center `X-Auth-Token`）。
- **HTTP 狀態碼**：**1xx** 資訊（100、101）、**2xx** 成功（200、201、204）、**3xx** 轉址（301、302）、**4xx** Client error（400、**401 Unauthorized 未驗證**、**403 Forbidden 無權限**、**404 Not Found**）、**5xx** Server error（500、503）。
- **REST 特性**：client-server、**stateless**（每次請求自帶驗證）、cacheable（加上 uniform interface、layered system、optional code-on-demand 共六項）。
- **Catalyst Center 實戰**：`POST /dna/system/api/v1/auth/token`（Basic Auth 換 token，約 1 小時過期）→ `GET /dna/intent/api/v1/network-device`（header 帶 `X-Auth-Token`）。

## 8. 易混淆與考前 10 秒

- **NAT / ACL 執行 = data plane**；**NTP = management plane**；OSPF / ARP / STP = control plane。
- `true`（boolean）≠ `"true"`（string）；`null` ≠ `"null"`；JSON 禁單引號與尾端逗號。
- **401**（沒驗證／憑證無效）vs **403**（已驗證但沒權限）vs **404**（找不到資源）。
- **SBI**（controller↔設備）vs **NBI**（App↔controller）；**Underlay**（實體）vs **Overlay**（虛擬隧道）。
- **Ansible**（agentless / push / YAML）vs **Terraform**（agentless / push API / HCL）vs **Puppet & Chef**（agent / pull）。
