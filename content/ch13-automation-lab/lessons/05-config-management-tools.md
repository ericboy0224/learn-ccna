---
id: ch13-l05
title: 設定管理工具：Ansible、Puppet、Chef、Terraform
days: [59, 60]
videos: [4tsBgMCPVuc, nohde2-QNJ4]
exam: [6.6]
xp: 10
---

## 故事鉤子

Rooty 丟給你一張清單：「一百台設備要統一加 Loopback，還要確保明年也長一樣。你已經知道可以寫 Python script。但老闆想要的是『把想要的狀態寫成一份檔案，工具自己去對齊』。」Switchy 舉手：「叮！那就是設定管理工具（configuration management tools）！」

## 比喻

叮！**設定管理工具**像「裝潢施工說明書」。Ansible 是你拿著說明書「**主動**到每戶去施工」（推送模式，push）。Puppet、Chef 則像每戶住了一位「**駐點師傅**」（代理程式，agent），定時去中央辦公室拿最新說明書、自己對照施工（拉取模式，pull）。

> 比喻在此為止：Ansible 其實是從控制端連線進設備執行任務，並不是真人到場；Puppet / Chef 的 agent 是跑在被管端的軟體；網路設備能否裝 agent、怎麼管，因平台而異，以官方文件為準。

## 正式說明

自動化網路的做法不只 SDN：還有 Python script 與各式設定管理（configuration management）／基礎設施即程式碼（Infrastructure as Code，IaC）工具。CCNA 200-301 v1.1 考綱 6.6 點名 **Ansible** 與 **Terraform**（舊版考綱亦曾涵蓋 Puppet 與 Chef，一併整理比較以利辨識）。它們的共通點：把「想要的設定或基礎設施」寫成檔案，大量套用到許多設備並維持一致，對抗 configuration drift。

| 工具 | 架構 | 傳送模式 | 設定檔語言／核心檔案 |
|---|---|---|---|
| **Ansible** | **無代理程式（agentless）**（被管設備不用裝 agent，透過 SSH、NETCONF 或 REST API 連線） | **推送（push）**：控制端主動推送 | **Playbook**，用 **YAML** 撰寫；工具本身以 Python 開發 |
| **Terraform** | **無代理程式（agentless）**（透過 provider 呼叫雲端或網路平台 API） | **推送（push，API 驅動）**：由使用者執行 `plan` / `apply` 套用 | **HCL**（HashiCorp Configuration Language，`.tf` 檔）；偏重基礎設施的**佈建（provisioning）**，屬基礎設施即程式碼（IaC） |
| **Puppet** | 通常需在被管端裝**代理程式（agent）**（網路設備若無法裝 agent 則需 proxy 或無代理模式，依平台而異） | **拉取（pull）**：agent 定期向 Puppet server 拉取 | **Manifest**，使用 Puppet 自己的宣告式語言（Puppet DSL，以 Ruby 開發） |
| **Chef** | 需要**代理程式（agent）** | **拉取（pull）**：agent 向 Chef server 拉取 | **Recipe / Cookbook**，使用 **Ruby** |

額外觀念：
- **宣告式（declarative）**：描述「想要的最終狀態」，由工具決定怎麼達成（Terraform、Puppet 是典型代表）。**命令式（imperative / procedural）**：描述「一步一步怎麼做」。
- **冪等（idempotent）**：同一份設定重複套用多次，最終狀態一樣，不會重複建出多餘項目。
- 重要連結：**YAML** 是 Ansible playbook 使用的資料格式，所以 YAML 的縮排規則（下一課）是看懂 Ansible 的前置知識。

## 考試會怎麼考

1. **Agentless vs agent**：Ansible = agentless、push、YAML playbook；Puppet/Chef = agent、pull。
2. **語言配對**：Ansible 用 YAML；Chef 用 Ruby（recipe）；Terraform 用 HCL。
3. **用途**：一致性、減少 drift 屬於設定管理工具的共同賣點，而非 SDN 獨有。
4. 陷阱：**設定管理工具 ≠ SDN controller**。Ansible 不會集中 control plane；它是把設定推給設備。
5. 陷阱：CCNA 不需要你會寫 playbook，只要你認得工具特性與差異。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| configuration management tool | 設定管理工具 | Software that applies a desired configuration to many devices and keeps them consistent. |
| Ansible | Ansible | An agentless tool that pushes tasks defined in YAML playbooks to managed devices. |
| Puppet | Puppet | An agent-based tool in which managed nodes pull their configuration from a Puppet server. |
| Chef | Chef | An agent-based tool that uses Ruby-based recipes, with nodes pulling their configuration. |
| Terraform | Terraform | An infrastructure-as-code tool that uses HCL and provisions resources through provider APIs. |
| agentless | 無代理程式 | No software agent needs to be installed on the managed device. |
| push model / pull model | 推送／拉取模式 | In a push model the control node sends the configuration; in a pull model the managed node fetches it. |
| idempotent | 冪等 | Applying the same configuration repeatedly produces the same result. |

## 記憶口訣

**「Ansible 免裝、主動推；Puppet、Chef 要裝、來拉」**（A 不用 Agent，A 主動 Action）。

## Check-in

**Q1.** Which configuration management tool is agentless, uses a push model over SSH, and defines tasks in YAML playbooks?
A. Puppet　B. Chef　C. Ansible　D. Terraform

**Q2.** How does a pull-based configuration management model operate?
A. The control node connects via SSH and pushes commands to each device
B. An agent on each managed node periodically contacts the central server to retrieve and apply its configuration
C. The SDN controller removes the data plane from every switch
D. Engineers manually pull running configurations with TFTP

**Q3.** Which statement about Terraform is true?
A. It requires an agent installed on every managed router and uses Ruby recipes
B. It is an agentless Infrastructure as Code (IaC) tool that uses HCL and provider APIs to provision infrastructure
C. It replaces the OSPF control plane on campus switches
D. It uses XML playbooks exclusively over Telnet

<!-- AI-ONLY -->
**Q1 答案：C。** 中文大意：哪個設定管理工具免裝 agent、用 SSH 推送模式並以 YAML playbook 定義任務？答案是 Ansible。A（Puppet）與 B（Chef）預設為 agent + pull；D（Terraform）使用 HCL，偏重 IaC 基礎設施佈建。
**Q2 答案：B。** 中文大意：拉取（pull）模式的設定管理如何運作？被管節點上的 agent 定期向中央 server 拉取最新設定並套用（如 Puppet、Chef）。A 描述的是 push 模式（Ansible）；C、D 無關。
**Q3 答案：B。** 中文大意：關於 Terraform，哪個敘述正確？Terraform 是無代理程式（agentless）的 IaC 工具，以 HCL（`.tf` 檔）撰寫並透過 provider API 佈建基礎設施。A 描述的是 Chef；C、D 錯誤（Terraform 與 Ansible 都不是集中控制平面的 SDN controller）。
<!-- /AI-ONLY -->

## 來源

- CCNA 200-301 v1.1 考綱 6.6（Recognize the capabilities of configuration management mechanisms such as Ansible and Terraform）— https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）
- Ansible、Terraform、Puppet、Chef 架構與語言比較 — 經 WebSearch 彙整 CCNA 學習指南與官方文件摘要（https://docs.ansible.com/ 、https://developer.hashicorp.com/terraform/docs ，原始頁面未直接開啟；各工具在特定網路設備上的進階模式依平台官方文件為準）。
