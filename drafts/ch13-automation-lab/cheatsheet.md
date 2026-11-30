# 第 13 章速查表：自動化實驗室

## 三個 Plane

| Plane | 做什麼 | 例子 |
|---|---|---|
| Data（forwarding） | 轉送使用者資料 | 查表轉送、NAT、ACL 放行/丟棄、加拆 VLAN tag |
| Control | 建表、替 data plane 做決定 | OSPF、ARP、STP、MAC 學習 |
| Management | 管理設備本身 | SSH、Telnet、Syslog、SNMP、NTP |

傳統：control + data **分散式**。SDN：control plane **集中**到 controller。Data plane 用 **ASIC** + **TCAM**（MAC table 也叫 CAM table）。

## SDN / Controller

```
 [App] ──NBI (REST API)──▶ [Controller] ──SBI──▶ [設備]
```

- SBI 例：OpenFlow、OpFlex、onePK、NETCONF
- NBI 例：REST API（回 JSON / XML）
- 都是軟體介面，不是實體 port
- Catalyst Center = 前 DNA Center；underlay（實體）+ overlay（虛擬隧道）= fabric（SD-Access 補充）

## 自動化好處

減少人為錯誤 / 更好擴充 / 全網政策一致（防 config drift）/ 降低 OpEx。

## AI / ML

AI ⊃ ML ⊃ Deep learning

| 類型 | 關鍵字 |
|---|---|
| Supervised | 有標籤 |
| Unsupervised | 無標籤、分群 |
| Reinforcement | reward / penalty、agent |
| Deep learning | 多層神經網路，模仿大腦 |

Predictive = 看歷史預測未來（流量、威脅、維護）；Generative = 產生新內容（文件、設定、script），注意 hallucination。
Catalyst Center AI：Network Analytics（baseline/異常）、MRE（根因分析）、Endpoint Analytics、AI-enhanced RRM（Wi-Fi）。

## 設定管理工具（補充）

| 工具 | Agent | 模式 | 格式/語言 |
|---|---|---|---|
| Ansible | 無（agentless） | push | YAML playbook |
| Puppet | 有 | pull | manifest |
| Chef | 有 | pull | Ruby recipe |
| Terraform | 無（透過 provider） | plan/apply | HCL |

## JSON

6 種型態：string `"x"`、number `5`、boolean `true/false`、null、object `{}`、array `[]`
- key 必為雙引號 string；冒號分隔；逗號分隔 pair；**最後一個不加逗號**
- 括號要成對；空白不影響意義
- object = dictionary

| | JSON | XML | YAML |
|---|---|---|---|
| 長相 | `{ } [ ]` | `<key>v</key>` | 縮排 + `-` + `key: v` |
| 空白有意義 | 否 | 否 | **是** |
| 常見 | REST API | REST API | Ansible |

## REST

| CRUD | Verb |
|---|---|
| Create | POST |
| Read | GET |
| Update | PUT / PATCH |
| Delete | DELETE |

- URI = scheme + authority + path
- 狀態碼：1xx 資訊、2xx 成功（200、201）、3xx 轉址（301）、4xx client（401、403、404）、5xx server（500）
- REST 特性：client-server、**stateless**、cacheable（另有 uniform interface、layered system、optional code-on-demand）
- REST 是框架，HTTP 是協定；常用 HTTPS
- Cisco DNA Center：`X-Auth-Token` header 帶 token

## 易混淆

- SBI（controller↔設備）vs NBI（App↔controller）
- NAT/ACL = data plane；NTP = management plane
- `true` boolean vs `"true"` string
- PUT/PATCH = Update，不是 Create
- Ansible（agentless/push）vs Puppet/Chef（agent/pull）
- 401（要驗證）vs 403（沒權限）vs 404（找不到）

## 考前 10 秒

1. 這功能是搬資料、算路，還是管設備？
2. JSON：括號成對？逗號？引號？
3. 看到 verb 想到 CRUD；看到狀態碼看第一位。
4. REST = stateless，每次都帶驗證。
