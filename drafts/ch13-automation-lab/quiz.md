---
id: ch13-quiz
title: 第 13 章測驗：自動化實驗室
questions: 15
pass: 80%
xp: 50
---

> Dot 博士：「請閉上嘴，只看螢幕。每題只有最佳答案，除非題目明寫『選兩個』。」

### Q1 [automation-benefits] [難度 1]
下列哪兩項是網路自動化的好處？（選兩個）

A. 降低網路的 OpEx
B. 讓每台設備不再需要 control plane
C. 減少 typo 等人為錯誤
D. 讓 SSH 不再能使用
E. 讓所有設備自動變成 Layer 3 交換器

<!-- AI-ONLY -->
答案：A、C
解析：自動化減少手動輸入 CLI 的人為錯誤，並縮短作業時間而降低營運費用（OpEx）。B、D、E 是無關的捏造選項。
<!-- /AI-ONLY -->

### Q2 [planes] [難度 1]
NTP 屬於下列哪一個 plane？

A. Data plane
B. Control plane
C. Management plane
D. Forwarding plane

<!-- AI-ONLY -->
答案：C
解析：NTP 用來讓設備時間準確，不參與轉送，也不影響 data plane 如何轉送，屬於 management plane。Forwarding plane 是 data plane 的另一個名稱。
<!-- /AI-ONLY -->

### Q3 [planes] [難度 2]
下列哪兩項屬於 data plane 的功能？（選兩個）

A. OSPF 與鄰居交換路由資訊
B. NAT 轉換來源 IP 位址後轉送封包
C. ARP 建立 ARP table
D. ACL 決定封包放行或丟棄
E. SNMP 讓監控系統查詢設備

<!-- AI-ONLY -->
答案：B、D
解析：NAT 與 ACL 的放行/丟棄都是轉送封包過程的一部分，屬 data plane。A、C 是 control plane（建表）；E 是 management plane。
<!-- /AI-ONLY -->

### Q4 [sdn] [難度 1]
在 SDN 架構中，下列哪個功能最可能被集中到 controller？

A. 計算路由
B. 依目的 MAC 轉送 frame
C. NAT 轉換位址
D. 加上 802.1Q VLAN tag

<!-- AI-ONLY -->
答案：A
解析：計算路由是 control plane 功能，SDN 的核心就是把 control plane 集中到 controller。B、C、D 都是轉送過程的 data plane 功能。
<!-- /AI-ONLY -->

### Q5 [sbi-nbi] [難度 2]
下列哪兩項是 southbound interface（SBI）的例子？（選兩個）

A. OpenFlow
B. REST API
C. Cisco OpFlex
D. JSON
E. HTTP 狀態碼

<!-- AI-ONLY -->
答案：A、C
解析：OpenFlow、OpFlex（以及 onePK、NETCONF）是 SBI 的例子。REST API 常用於 NBI（App ↔ controller）；JSON 是資料格式；狀態碼是 HTTP 回應的一部分，都不是 SBI。
<!-- /AI-ONLY -->

### Q6 [ai-ml] [難度 2]
資安團隊把一大批「沒有任何標籤」的網路流量紀錄交給模型，要求它自行找出相似行為的群組，再由工程師替各群組命名。這屬於哪一種機器學習？

A. Supervised learning
B. Unsupervised learning
C. Reinforcement learning
D. 一定要使用 generative AI

<!-- AI-ONLY -->
答案：B
解析：資料無標籤、由模型自行分群、人類事後解讀命名，是 unsupervised learning。Supervised 需要有標籤；reinforcement 是靠獎勵/懲罰與環境互動。
<!-- /AI-ONLY -->

### Q7 [catalyst-ai] [難度 2]
Cisco Catalyst Center 的哪個功能用 AI 對網路問題做 root-cause analysis，並可提出解法或自動修復？

A. AI Endpoint Analytics
B. AI-enhanced RRM
C. Machine Reasoning Engine（MRE）
D. AI Network Analytics 的 baseline 功能

<!-- AI-ONLY -->
答案：C
解析：MRE 負責根因分析、建議或自動執行修正。AI Endpoint Analytics 辨識與分類終端；AI-enhanced RRM 調整 Wi-Fi 無線設定；AI Network Analytics 建立 baseline 並偵測異常。
<!-- /AI-ONLY -->

### Q8 [predictive-vs-generative] [難度 2]
某公司想「根據過去一年的流量資料預測下個月哪些鏈路會壅塞」，另一個團隊想「輸入需求描述後，自動草擬路由器設定檔」。兩者最適合的 AI 類型依序是？

A. Generative；Predictive
B. Predictive；Generative
C. 兩者都是 Predictive
D. 兩者都是 Generative

<!-- AI-ONLY -->
答案：B
解析：用歷史資料預測未來趨勢 = predictive AI；依提示產生新內容（設定檔、文字、script）= generative AI。提醒：AI 產生的設定要先驗證再上線（可能 hallucination）。
<!-- /AI-ONLY -->

### Q9 [config-mgmt] [難度 2]
下列哪兩項描述 Ansible 的特性？（選兩個）

A. 被管設備需要常駐 agent
B. Agentless
C. 使用 YAML 撰寫 playbook
D. 使用 Ruby 撰寫 recipe
E. 被管設備定期向 server 拉取設定（pull）

<!-- AI-ONLY -->
答案：B、C
解析：Ansible 是 agentless、以 push 方式運作，playbook 用 YAML 撰寫。A、E 比較像 Puppet/Chef 的 agent + pull；D 是 Chef 的 recipe（Ruby）。（逐字稿僅提到 Ansible 使用 YAML；其餘為 CCNA 常見知識補充。）
<!-- /AI-ONLY -->

### Q10 [json] [難度 2]
閱讀以下 JSON 資料，哪個敘述正確？

```json
{
  "hostname": "SW1",
  "interfaces": ["Gi1/1", "Gi1/2"],
  "is_up": true,
  "uptime": null
}
```

A. `is_up` 的值是 string
B. `interfaces` 的值是 object
C. `interfaces` 的值是 array，內含兩個 string
D. `uptime` 的值是字串 "null"

<!-- AI-ONLY -->
答案：C
解析：`[ ]` 代表 array，內含兩個有雙引號的 string。`true` 沒有引號，是 boolean（A 錯）；`null` 沒有引號，是 null 型態而不是 string（D 錯）；B 把 array 說成 object，錯。
<!-- /AI-ONLY -->

### Q11 [json] [難度 2]
下列資料為什麼不是合法 JSON？

```text
{
  "name": "R1"
  "interfaces": ["Gi0/0", "Gi0/1"]
}
```

A. array 最後一個元素後有多餘逗號
B. 兩組 key-value pair 之間缺少逗號
C. array 缺少結尾的方括號
D. key 沒有使用雙引號

<!-- AI-ONLY -->
答案：B
解析：`"name": "R1"` 後面缺少逗號。array 結尾有 `]`，最後一個元素後也沒有多餘逗號，key 都有雙引號。
<!-- /AI-ONLY -->

### Q12 [json] [難度 3]
閱讀以下 controller 回傳資料：

```json
{
  "ip_interfaces": [
    {"name": "Gi0/0", "ip": "10.1.1.1", "status": "up"},
    {"name": "Gi0/1", "ip": "10.2.2.1", "status": "down"}
  ],
  "count": 2
}
```

`ip_interfaces` 的值是什麼資料型態？IP 為 10.2.2.1 的介面 `status` 是什麼？

A. object；up
B. array；down
C. array；up
D. object；down

<!-- AI-ONLY -->
答案：B
解析：`ip_interfaces` 用 `[ ]`，是 array（元素是 object）；IP 為 10.2.2.1 的是第二個元素（Gi0/1），status 為 `"down"`。
<!-- /AI-ONLY -->

### Q13 [data-formats] [難度 2]
關於 JSON、XML、YAML，下列哪兩項敘述正確？（選兩個）

A. JSON 的縮排有語法意義
B. XML 用類似 HTML 的標籤表示資料，如 `<status>up</status>`
C. YAML 完全不在乎縮排
D. Ansible 的 playbook 以 XML 撰寫
E. YAML 的空白（縮排）有意義

<!-- AI-ONLY -->
答案：B、E
解析：XML 用標籤；YAML 的空白有意義。JSON 與 XML 的空白不重要；Ansible 使用 YAML。
<!-- /AI-ONLY -->

### Q14 [rest] [難度 2]
一個 client 送出下列請求並收到回應：

```http
PUT /api/v1/devices/7 HTTP/1.1
Host: ctrl.packet.city
Content-Type: application/json
X-Auth-Token: abc123

{"hostname": "SW9"}
```

```http
HTTP/1.1 200 OK
Content-Type: application/json
```

下列敘述哪個正確？

A. 這是 Create 操作，回應屬於 2xx 成功類別
B. 這是 Update 操作，回應屬於 2xx 成功類別
C. 這是 Update 操作，回應屬於 4xx client error
D. 這是 Read 操作，回應屬於 2xx 成功類別

<!-- AI-ONLY -->
答案：B
解析：PUT（與 PATCH）對應 CRUD 的 Update；200 OK 屬 2xx（成功）。Create 用 POST；Read 用 GET；4xx 是 client error。
<!-- /AI-ONLY -->

### Q15 [rest-stateless] [難度 3]
工程師用腳本對 controller 的 REST API 送 GET，得到 `401 Unauthorized`。之後他確認前一個請求已經成功登入過，但下一個請求都沒有帶 token。哪個 REST 特性最能解釋為什麼仍被拒絕？

A. REST 是 stateful，所以 server 會記得上一次登入
B. REST 是 stateless，每個請求都必須自帶驗證資訊
C. REST 使用 UDP，所以請求會遺失
D. REST 規定 GET 一定要回 404

<!-- AI-ONLY -->
答案：B
解析：REST 是 stateless：每個請求都是獨立事件，server 不保存先前請求的狀態，因此每次都要帶驗證資訊（如 token）。HTTP 雖然常跑在 TCP 上，但 REST/HTTP 本身仍是 stateless。
<!-- /AI-ONLY -->
