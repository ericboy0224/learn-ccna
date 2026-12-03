```
╔═ 第 13 章 · 自動化實驗室 ═╗
```

# 第 13 章：自動化實驗室（Automation Lab）

## 故事開場

Rooty 指著牆上一百個閃爍的設備燈：「明天以前，全部換成新標準。」Switchy 已經在轉筆：「叮！我敲到第 12 台就會把 `10` 打成 `01`……」Rooty 難得沒有罵人：「所以今天不教你敲得更快，教你**讓機器替你敲**。」Hex 在遠端留言：「看得懂 controller 的語言，才有資格跟我談。」

## 學習目標

學完這章，你能：

1. 說出手動逐台設定的缺點（人為錯誤、configuration drift），以及網路自動化的好處（降低 OpEx、一致與可擴充）。
2. 分辨 data / control / management plane，並解釋傳統分散式架構與 controller-based（SDN）架構的差異。
3. 區分 SBI 與 NBI，說出常見例子；解釋 Cisco Catalyst Center 與 SD-Access 的 underlay、overlay 與 fabric。
4. 說明 AI、ML（supervised／unsupervised／reinforcement／deep learning）、Predictive AI 與 Generative AI 的差異與網路維運應用。
5. 比較 Ansible、Terraform（以及 Puppet、Chef）的架構與格式，並解讀 JSON、辨認 XML 與 YAML。
6. 說出 REST API 的驗證類型、CRUD ↔ HTTP verb、URI 組成、HTTP 狀態碼與 stateless 等特性，並在 Packet Tracer 體驗 Network Controller 探索與 API 流程。

## 對應 CCNA 200-301 考綱（v1.1 編號）

**6.0 Automation and Programmability（佔考試 10%）**：

- 6.1 Explain how automation impacts network management（lesson 01）
- 6.2 Compare traditional networks with controller-based networking（lesson 01、02、04）
- 6.3 Describe controller-based, software-defined architecture (overlay, underlay, and fabric)（lesson 02、04）
  - 6.3.a Separation of control plane and data plane
  - 6.3.b Northbound and Southbound APIs
- 6.4 Explain AI (generative and predictive) and machine learning in network operations（lesson 03）
- 6.5 Describe characteristics of REST-based APIs (authentication types, CRUD, HTTP verbs, and data encoding)（lesson 08、09）
- 6.6 Recognize the capabilities of configuration management mechanisms such as Ansible and Terraform（lesson 05；另附 Puppet、Chef 比較）
- 6.7 Recognize components of JSON-encoded data（lesson 06、07、09）

> 注意：Cisco 公告 CCNA 200-301 將由 v1.1 改版為 v2.0（v1.1 最後考試日為 2027-02-02、v2.0 自 2027-02-03 起，據二手來源；確切條目請以 Cisco Learning Network 公告為準），條目編號與措辭可能變動；本章沿用現有 v1.1 編號。

## 章節內容

| 類型 | 檔案 |
|---|---|
| Lessons（9） | `01-automation-and-planes`、`02-sdn-controller-basics`、`03-ai-and-machine-learning`、`04-catalyst-center-and-sd-access`、`05-config-management-tools`、`06-json`、`07-xml-and-yaml`、`08-rest-api-basics`、`09-rest-call-hands-on` |
| Challenges（6） | `01-plane-sorting`（matching）、`02-json-reading`（calc）、`03-fix-the-data`（troubleshoot）、`04-rest-matching`（matching）、`05-automation-strategy`（scenario）、`06-packet-tracer-network-controller-lab`（pt-lab） |
| 測驗與 Boss | `quiz.md`（15 題）、`boss.md`（4 關）、`cheatsheet.md` |

## 來源影片

| Day | 影片 | YouTube ID | 長度 |
|---|---|---|---|
| 59 | Intro to Network Automation | `4tsBgMCPVuc` | 33 分 |
| 59 | AI & Machine Learning | `Fn_kAv35W5A` | 41 分 |
| 60 | JSON, XML, & YAML | `nohde2-QNJ4` | 28 分 |
| 61 | REST APIs | `Luei0p-2h10` | 31 分 |

## 預估時間與前置

- 原影片合計約 2 小時 13 分（133 分鐘）；含閱讀、英文 Check-in、挑戰（含 Packet Tracer Network Controller 實作）與 Boss，約 4.5～6 小時。
- 前置章節：ch01–ch12（尤其 ch10 的 SSH／SNMP／NTP／Syslog 有助理解 management plane 與 PT 實作；ch12 的 WLC 觀念有助理解 controller 架構）。
- 建議安裝 **Cisco Packet Tracer 8.0 以上**（挑戰 06 使用內建 Network Controller）；沒有的話可改由 AI 以 `cli-sim` 與模擬 REST 呼叫陪練（XP 減半）。

## 事實查核紀錄

第二輪獨立複審（跨模型審查，非初稿作者）。環境限制：cisco.com、rfc-editor.org、learningcontent.cisco.com、tutorials.ptnetacad.net 等原文頁面無法直接開啟，所有外部事實僅依 WebSearch 摘要與二手來源比對；PT 與 IOS 輸出皆未在實機執行。JSON／YAML 範例、c02/c03 答案、boss 關卡 2、quiz Q10–Q12、lesson 06/09 範例與 PT Lab IP 規劃，皆以 `python3 -I`（`json`、`ipaddress`、PyYAML）重新驗算通過（腳本未放入專案）。

**已查證（WebSearch 摘要層級）**

| 宣稱 | 結果 |
|---|---|
| v1.1 考綱 6.0 佔 10%、6.6 為 Ansible 與 Terraform、AI 新增（generative／predictive AI + ML） | 與 Cisco 部落格摘要相符；6.1–6.7 逐字條文僅有二手轉述，未開啟官方 PDF |
| v1.1 於 2027-02-02 最後考試日、v2.0 於 2027-02-03 起 | 多個二手來源一致（已更新上方提示） |
| Catalyst Center `POST /dna/system/api/v1/auth/token`、Basic Auth、token 1 小時有效、後續以 `X-Auth-Token` header 帶入 | Cisco DevNet 文件摘要相符 |
| SD-Access：VXLAN UDP 4789、LISP map server/resolver 在 Control Plane Node、Border Node 連外、Edge Node 接終端 | 相符；underlay IGP 來源不一（IS-IS 或 OSPF），已改為「例如 IS-IS 或 OSPF」 |
| Catalyst Center AI 功能（MRE、AI Network Analytics baseline／異常、AI Endpoint Analytics 分群與 profiling、AI-Enhanced RRM） | 與 Cisco 資料表／Cisco Live 摘要相符 |
| PT Network Controller 位於 End Devices；PT 北向 API 有 `POST /api/v1/ticket` | PT 說明頁摘要相符 |
| JSON（RFC 8259）六型態與禁尾端逗號／單引號；YAML 縮排不可用 Tab；HTTP 狀態碼類別與 401／403（RFC 9110）；URI 五段（RFC 3986）；NETCONF RFC 6241、RESTCONF RFC 8040 | 與本人既有知識及摘要相符 |

**本輪修正（4 處事實、2 處紀錄）**

1. `lesson 02`、`cheatsheet`：原稿斷言 Cisco onePK「已 End-of-Life」，查無官方公告可佐證，已刪除 EOL 宣稱，改為「舊教材用語，現行考綱不考」。
2. `lesson 04`、`quiz Q6`、`cheatsheet`：原稿把 SD-Access underlay 寫成固定跑 IS-IS；來源之間不一致，改為「IGP，例如 IS-IS 或 OSPF」。
3. `lesson 07`：原稿宣稱 IOS／IOS-XE 可對 `show ...` 加 `| format` 輸出 XML；只找到論壇與簡報佐證，且僅對 YANG 模型化設定有效，已改為 `show running-config | format netconf-xml`、依版本而異、CCNA 不考。
4. `challenge 06`（pt-lab）：刪除未能查證的 PT 細節（控制器介面名 `FastEthernet0`、預設／自訂管理員帳密、「Real World Access」按鈕名稱），改為「以裝置 Config 頁與 PT 內建說明為準」，並補上外部存取需先啟用的說明。
5. 本 README：舊的查核表含不宜保留的來源措辭與無法重現的「9 處修正」敘述，已改寫為本表。
6. 全章 quiz（15 題）與 boss（4 關）答案逐題重驗：未發現答案錯誤或歧義。

**仍未能驗證**

1. v1.1 官方 Exam Topics PDF 逐字條文（6.1–6.7）。
2. RFC 8259／9110／3986／6241／8040 與 YAML 1.2.2 原文（依摘要與既有知識）。
3. Cisco onePK 的停產狀態（已刪除宣稱）。
4. `| format netconf-xml` 的版本與完整語法。
5. PT 8.x Network Controller：Config 分頁欄位、GUI 登入帳密、探索所需憑證種類（CLI／SNMP）、`/api/v1/network-device` 與回應欄位、受管設備需啟用的項目；c06 未在 PT 執行過。
6. Catalyst Center 沙箱網址與帳密（隨 DevNet 異動）、lesson 09 範例 JSON 之欄位值（為簡化示意）。
7. lesson 04 的 `days: [59, 61]` 與影片 ID 對應是否精確（CHAPTER-MAP 只標 Day 60、61）。

## 來源

- Cisco Learning Network CCNA 200-301 v1.1 Exam Topics — https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）
- Cisco Catalyst Center — https://www.cisco.com/c/en/us/products/cloud-systems-management/catalyst-center/index.html （經 WebSearch 摘要確認）
- Cisco SD-Access Solution Design Guide — https://www.cisco.com/c/en/us/td/docs/solutions/CVD/Campus/cisco-sda-design-guide.html （經 WebSearch 摘要確認）
- Cisco DevNet Catalyst Center API Docs — https://developer.cisco.com/docs/dna-center/ （經 WebSearch 摘要確認）
- IETF RFC 8259 (JSON) — https://www.rfc-editor.org/rfc/rfc8259 ；RFC 9110 (HTTP Semantics) — https://www.rfc-editor.org/rfc/rfc9110 ；RFC 3986 (URI) — https://www.rfc-editor.org/rfc/rfc3986 ；RFC 6241 (NETCONF) — https://www.rfc-editor.org/rfc/rfc6241 ；RFC 8040 (RESTCONF) — https://www.rfc-editor.org/rfc/rfc8040 （皆經 WebSearch 摘要確認）
- YAML 1.2.2 Spec — https://yaml.org/spec/1.2.2/ （經 WebSearch 摘要確認）
- 其餘細節見各 lesson 與 challenge 的 `## 來源`。
