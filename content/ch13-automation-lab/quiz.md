---
id: ch13-quiz
title: 自動化實驗室 章節測驗
chapter: ch13-automation-lab
questions: 15
pass: 80%
xp: 50
---

# 第 13 章測驗：自動化實驗室（Dr. Dot 主考）

> Dr. Dot：「題目與選項一律英文，這是考場的規矩。解析才是中文。標示 Choose two 的題目要兩個都對才算對。」
> 通過標準：80% 以上（15 題中答對 12 題）。涵蓋考綱 6.1–6.7：自動化效益（Q1）、三大平面與 SDN／SBI／NBI／SD-Access（Q2–Q6）、AI／ML（Q7–Q8）、設定管理 Ansible／Terraform（Q9）、JSON／XML／YAML（Q10–Q13）、REST API CRUD／狀態碼／驗證與無狀態（Q14–Q15）。Choose two 題：Q1、Q3、Q5、Q9、Q13。

---

### Q1 [automation-benefits] [難度 1]
Which two benefits are gained by implementing network automation compared to manual device-by-device CLI configuration? (Choose two.)

A. Reduced operating expenses (OpEx) by saving engineering time
B. Elimination of the data plane on network switches
C. Fewer human errors such as typos and reduced configuration drift
D. Removal of SSH access from all routers
E. Automatic conversion of Layer 2 switches into Layer 3 routers

<!-- AI-ONLY -->
答案：A、C
中文大意：相較於手動逐台 CLI 設定，導入網路自動化能帶來哪兩項好處？（選兩個）
解析：網路自動化透過腳本、設定管理工具或控制器統一部署，可節省重複工時進而降低 OpEx（A），並減少人工打字錯誤與 configuration drift、確保全網政策一致（C）。B、D、E 皆為無關的干擾選項。
<!-- /AI-ONLY -->

### Q2 [planes] [難度 1]
Which logical plane of a network device does Network Time Protocol (NTP) belong to?

A. Data plane
B. Control plane
C. Management plane
D. Forwarding plane

<!-- AI-ONLY -->
答案：C
中文大意：NTP（網路時間協定）屬於網路設備的哪一個邏輯平面？
解析：NTP 負責校準設備本身時鐘，供日誌時間戳記與憑證驗證等管理用途使用，不直接參與封包轉送也不建立路由或 MAC 表，因此屬於 management plane。Forwarding plane 是 data plane 的別稱。
<!-- /AI-ONLY -->

### Q3 [planes] [難度 2]
Which two operations are performed in the data plane of a router? (Choose two.)

A. Exchanging OSPF link-state advertisements with neighbors
B. Translating a source IP address using NAT and forwarding the packet
C. Building the ARP table from ARP replies
D. Matching a transit packet against an ACL to permit or drop it
E. Sending SNMP traps to a network monitoring server

<!-- AI-ONLY -->
答案：B、D
中文大意：下列哪兩項操作是在路由器的 data plane 執行？（選兩個）
解析：NAT 位址轉換（B）與 ACL 檢查放行／丟棄（D）皆發生在使用者封包的實際轉送流程中，屬於 data plane（通常由 ASIC／TCAM 處理）。A（OSPF）與 C（ARP 建表）屬於 control plane；E（SNMP）屬於 management plane。
<!-- /AI-ONLY -->

### Q4 [sdn] [難度 1]
In a controller-based (SDN) network architecture, which function is typically centralized rather than calculated independently on every device?

A. Control plane decisions such as route or policy computation
B. Forwarding user Ethernet frames based on destination MAC addresses
C. Adding and removing 802.1Q VLAN tags on transit frames
D. Performing line-rate NAT translation on user traffic

<!-- AI-ONLY -->
答案：A
中文大意：在控制器導向（SDN）網路架構中，哪一項功能通常會被集中處理，而非由每台設備各自獨立計算？
解析：SDN 的核心概念是將 control plane 與 data plane 分離，並將 control plane 功能集中到控制器（實際集中程度依產品架構而異）。B、C、D 皆屬於設備本地高速執行的 data plane 功能。
<!-- /AI-ONLY -->

### Q5 [sbi-nbi] [難度 2]
Which two interfaces or protocols are commonly classified as southbound interfaces (SBIs) between an SDN controller and managed network devices? (Choose two.)

A. OpenFlow
B. Northbound REST API used by business applications
C. NETCONF
D. JSON
E. HTTP status codes

<!-- AI-ONLY -->
答案：A、C
中文大意：下列哪兩項常被歸類為 SDN 控制器與被管理設備之間的南向介面（SBI）？（選兩個）
解析：OpenFlow、NETCONF（以及 OpFlex、RESTCONF）都是控制器對下管理設備的南向介面（SBI）。B 是 App 對控制器的北向介面（NBI）；D（JSON）是資料序列化格式；E 是 HTTP 回應碼，皆非 SBI。
<!-- /AI-ONLY -->

### Q6 [sd-access] [難度 2]
In Cisco SD-Access, what is the role of the underlay network compared to the overlay network?

A. The underlay is the virtual VXLAN tunnel network, and the overlay is the physical cabling.
B. The underlay is the physical network providing IP connectivity between fabric nodes, while the overlay is the virtual network carrying user traffic through tunnels.
C. The underlay only runs on the Catalyst Center server, while the overlay replaces all switches.
D. Both underlay and overlay refer exclusively to northbound REST APIs.

<!-- AI-ONLY -->
答案：B
中文大意：在 Cisco SD-Access 中，underlay 與 overlay 的角色差異為何？
解析：Underlay 是底層實體設備與線路（通常跑 IGP，如 IS-IS 或 OSPF）提供 fabric 節點間的 IP 連線；overlay 是建立在 underlay 之上的虛擬邏輯網路（以 VXLAN 做 data plane 封裝、LISP 做 control plane、TrustSec SGT 做政策分段）；兩者合稱 fabric。A 把兩者講反；C、D 錯誤。
<!-- /AI-ONLY -->

### Q7 [ai-ml] [難度 2]
A security team feeds millions of unlabeled network flow records into a machine learning model so it can automatically cluster similar traffic behaviors for engineers to review and label later. Which type of machine learning is being used?

A. Supervised learning
B. Unsupervised learning
C. Reinforcement learning
D. Static rule-based filtering

<!-- AI-ONLY -->
答案：B
中文大意：資安團隊把大量無標籤的流量紀錄輸入機器學習模型，讓它自行分群再由工程師檢視命名，這屬於哪一種機器學習？
解析：使用無標籤資料、由模型自行發現結構與分群的是 unsupervised learning。A（supervised）需要預先標記答案的訓練資料；C（reinforcement）透過 agent 與環境互動取得獎勵／懲罰學習；D 不是機器學習。
<!-- /AI-ONLY -->

### Q8 [predictive-vs-generative] [難度 2]
One operations team uses historical interface utilization data to forecast which WAN links will become congested next month, while another team uses an AI assistant to draft a Python script from a natural-language prompt. Which AI categories match these two use cases respectively?

A. Generative AI; Predictive AI
B. Predictive AI; Generative AI
C. Predictive AI; Predictive AI
D. Generative AI; Generative AI

<!-- AI-ONLY -->
答案：B
中文大意：一個團隊用歷史流量資料預測下個月哪條 WAN 鏈路會壅塞，另一個團隊用自然語言提示讓 AI 草擬 Python 腳本，兩者依序屬於哪種 AI？
解析：分析歷史資料預測未來趨勢或異常屬於 predictive AI；根據提示創造新內容（程式碼、設定檔、文件）屬於 generative AI（提醒：generative AI 可能出現 hallucination，輸出前務必驗證測試）。
<!-- /AI-ONLY -->

### Q9 [config-mgmt] [難度 2]
Which two statements accurately describe Ansible and Terraform? (Choose two.)

A. Ansible requires a persistent software agent installed on every managed Cisco switch.
B. Ansible is agentless, uses a push model, and defines automation playbooks in YAML.
C. Terraform is an agentless Infrastructure as Code (IaC) tool that uses HCL to provision resources through provider APIs.
D. Terraform uses Ruby recipes pulled by agents on each router.
E. Ansible replaces the OSPF control plane on every router it manages.

<!-- AI-ONLY -->
答案：B、C
中文大意：下列哪兩項正確描述 Ansible 與 Terraform？（選兩個）
解析：Ansible 為 agentless、push 模式、以 YAML 撰寫 playbook（B）；Terraform 為 agentless IaC 工具，以 HCL（`.tf` 檔）透過 provider API 佈建基礎設施（C）。A 錯（agent-based 是 Puppet／Chef 預設特性）；D 描述的是 Chef；E 錯（設定管理工具不會集中或取代路由器的 control plane）。
<!-- /AI-ONLY -->

### Q10 [json] [難度 2]
Refer to the JSON payload below. Which statement is correct?

```json
{
  "hostname": "SW1",
  "interfaces": ["Gi1/1", "Gi1/2"],
  "is_up": true,
  "uptime": null
}
```

A. The value of `is_up` is a JSON string.
B. The value of `interfaces` is a JSON object.
C. The value of `interfaces` is a JSON array containing two strings.
D. The value of `uptime` is the string `"null"`.

<!-- AI-ONLY -->
答案：C
中文大意：參考上述 JSON 資料，哪一個敘述正確？
解析：方括號 `[ ]` 表示有順序的 array，裡面包含兩個雙引號字串 `"Gi1/1"` 與 `"Gi1/2"`（C 正確）。`true` 沒有引號，是 boolean 而非 string（A 錯）；`interfaces` 是 array 不是 object（B 錯）；`null` 沒有引號，是 null 型態而非字串 `"null"`（D 錯）。
<!-- /AI-ONLY -->

### Q11 [json] [難度 2]
Why does a JSON parser reject the following data?

```text
{
  "name": "R1"
  "interfaces": ["Gi0/0", "Gi0/1"]
}
```

A. There is a trailing comma inside the `interfaces` array.
B. A comma is missing between two key-value pairs in the object.
C. The `interfaces` array is missing a closing square bracket.
D. One of the keys uses single quotes instead of double quotes.

<!-- AI-ONLY -->
答案：B
中文大意：為什麼 JSON 解析器會拒絕這段資料？
解析：`"name": "R1"` 與下一行 `"interfaces": ...` 兩組 key-value pair 之間缺少逗號 `,`（B 正確）。陣列結尾沒有尾端逗號（A 錯）、方括號成對（C 錯）、所有 key 皆使用雙引號（D 錯）。
<!-- /AI-ONLY -->

### Q12 [json] [難度 3]
Refer to the JSON response returned by a network controller. What is the JSON data type of `ip_interfaces`, and what is the `status` of the interface with IP address `10.2.2.1`?

```json
{
  "ip_interfaces": [
    {"name": "Gi0/0", "ip": "10.1.1.1", "status": "up"},
    {"name": "Gi0/1", "ip": "10.2.2.1", "status": "down"}
  ],
  "count": 2
}
```

A. Object; `"up"`
B. Array; `"down"`
C. Array; `"up"`
D. Object; `"down"`

<!-- AI-ONLY -->
答案：B
中文大意：參考控制器回傳的 JSON，`ip_interfaces` 是什麼型態？IP 為 `10.2.2.1` 的介面 `status` 為何？
解析：`ip_interfaces` 由 `[ ]` 包裹，因此是 array（陣列內每個元素是 object）；IP 為 `10.2.2.1` 的是索引 1 的元素（`Gi0/1`），其 `status` 為 `"down"`。（已用 `python3 -I` 驗證此 JSON 結構。）
<!-- /AI-ONLY -->

### Q13 [data-formats] [難度 2]
Which two statements accurately compare JSON, XML, and YAML? (Choose two.)

A. Whitespace indentation is syntactically significant in JSON.
B. XML represents data using opening and closing tags similar to HTML, such as `<status>up</status>`.
C. YAML ignores indentation and allows tabs freely for nesting.
D. Ansible playbooks are written in XML.
E. Whitespace indentation is syntactically significant in YAML, and spaces (not tabs) must be used.

<!-- AI-ONLY -->
答案：B、E
中文大意：下列哪兩項正確比較 JSON、XML 與 YAML？（選兩個）
解析：XML 使用成對標籤（B）；YAML 的空白縮排是語法一部分，依 YAML 1.2 規範須使用空格且禁止使用 Tab 縮排（E）。A 錯（JSON 不在乎縮排）；C 錯（YAML 嚴格看縮排且禁 Tab）；D 錯（Ansible 使用 YAML）。
<!-- /AI-ONLY -->

### Q14 [rest] [難度 2]
Refer to the HTTP REST API exchange below. Which statement is correct?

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

A. The request performs a CRUD Create operation, and the response is in the 2xx success class.
B. The request performs a CRUD Update operation, and the response is in the 2xx success class.
C. The request performs a CRUD Update operation, and the response is in the 4xx client error class.
D. The request performs a CRUD Read operation, and the response is in the 2xx success class.

<!-- AI-ONLY -->
答案：B
中文大意：參考上述 HTTP REST 請求與回應，哪個敘述正確？
解析：`PUT`（以及 `PATCH`）在 CCNA 考點對應 CRUD 的 **Update** 操作；回應碼 `200 OK` 屬於 **2xx** 成功類別。Create 對應 `POST`；Read 對應 `GET`；4xx 為 client error。
<!-- /AI-ONLY -->

### Q15 [rest-stateless] [難度 3]
An engineer runs a Python script that successfully authenticates to Cisco Catalyst Center with Basic Auth and obtains an `X-Auth-Token`, but the script forgets to include the `X-Auth-Token` header on the next `GET` request. The server responds with `401 Unauthorized`. Which REST architectural constraint explains why the request was rejected?

A. REST is stateful, so the server expected a persistent telnet session.
B. REST is stateless, meaning the server does not retain client session state and every request must carry its own authentication credentials.
C. REST uses UDP, so the authentication token was dropped in transit.
D. HTTP 401 means the requested URI path does not exist on the server.

<!-- AI-ONLY -->
答案：B
中文大意：腳本成功取得 `X-Auth-Token` 後，在下一次 GET 請求忘記附上該 header 而收到 `401 Unauthorized`，哪個 REST 架構限制解釋了此現象？
解析：REST 具備 **stateless（無狀態）** 特性：每個請求都是獨立事件，伺服器不保存前一次請求的登入狀態，因此每次呼叫都必須自帶憑證（如 token 或 Basic Auth）；依 RFC 9110，缺少有效驗證憑證會回 `401 Unauthorized`（若是已驗證但權限不足則回 `403 Forbidden`，找不到資源才是 `404 Not Found`）。
<!-- /AI-ONLY -->
