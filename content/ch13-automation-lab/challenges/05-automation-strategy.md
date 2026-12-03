---
id: ch13-c05
type: scenario
xp: 30
topics: [automation-benefits, sdn, ansible, puppet, chef, terraform, config-management]
---

## 任務

封包城要在三個月內做三件事。Rooty 把三張工單丟給你：「每一張，告訴我你會選哪種做法、為什麼，並指出它屬於 SDN 還是設定管理。」

English task: *Select the most appropriate automation or controller-based solution for each of the three tickets, classify each as an SDN controller or configuration management tool, and compare Ansible against Puppet/Chef.*

## 拓樸（資料）

```
 工單 1：園區 400 台交換器的 VLAN / ACL / QoS 政策想在同一個畫面集中管理，
         並且想查詢全網拓樸與設備清單，還要提供 REST API 給內部 App 用。
 工單 2：100 台既有路由器要在不裝任何 agent 的情況下，以 SSH 一次推送同一份
         設定，工程師希望用 YAML 寫任務清單。
 工單 3：維運主管抱怨「各台設備設定慢慢走樣」，希望定期自動把設備拉回標準設定，
         且被管設備上會常駐一個 agent，定期向中央 server 拉取最新設定。
```

可選方案：Catalyst Center（SDN controller）、Ansible、Puppet、Chef、手動逐台 CLI

## 驗收條件

- 為三張工單各選出最適合的方案並說明理由。
- 正確分類每個方案屬 **SDN controller** 還是 **configuration management tool**。
- 指出 **Ansible** 與 **Puppet / Chef** 在 **agentless vs agent-based** 與 **push vs pull** 上的差異。
- 列出至少三個網路自動化相較於手動逐台 CLI 的好處（例如減少人為錯誤、policy compliance、降低 OpEx、scalability）。

English check: *Tickets 1–3 are matched to Catalyst Center, Ansible, and Puppet/Chef respectively, with accurate SDN vs configuration management classification and push/pull comparisons.*

## 提示

- **L1**：先問「這張工單要的是集中的 control / 全網視野，還是把設定批次推給設備？」
- **L2**：Agentless + push + YAML 是哪個工具的特徵？Agent + pull 又是誰？
- **L3**：工單 1 要 REST API 與全網拓樸 → controller；工單 2 的三個關鍵字（無 agent、SSH 推送、YAML）直指同一個工具；工單 3 的「常駐 agent、拉取」是另一類工具。

## AI-ONLY

- 工單 1：**Catalyst Center**（SDN／controller-based）。集中管理與全網視野，並提供 REST API（NBI）。
- 工單 2：**Ansible**（設定管理）。Agentless、push、以 YAML playbook 描述。
- 工單 3：**Puppet 或 Chef**（設定管理，agent + pull，Puppet 常見使用 manifest，Chef 使用 Ruby 寫的 recipe）。兩者皆可接受；重點是 agent + pull 與持續把設備拉回期望狀態。
- 差異：Ansible = agentless / push；Puppet、Chef = agent / pull。
- 自動化好處（任三）：減少人為錯誤（typo）、更好擴充、全網政策一致（對抗 config drift）、降低 OpEx、縮短變更與排錯時間。

**常見錯誤**

- 把 Ansible 說成 SDN controller：它是設定管理工具，不集中 control plane。
- 以為只有 SDN 才算自動化：Python script 與設定管理工具也是自動化。
- 把工單 3 選成 Ansible：題目明講「常駐 agent、定期拉取」。

**備註**：Terraform（agentless、HCL、IaC provisioning）亦為 CCNA v1.1 考綱 6.6 重點，若玩家額外比較 Terraform 用途可給予口頭肯定。
