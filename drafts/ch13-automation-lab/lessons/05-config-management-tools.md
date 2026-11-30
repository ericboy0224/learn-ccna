---
id: ch13-l05
title: 設定管理工具：Ansible、Puppet、Chef、Terraform
days: [59, 60]
videos: [4tsBgMCPVuc, nohde2-QNJ4]
exam: [6.6]
xp: 10
---

> 編寫備註：本章 4 支逐字稿只**點名**這些工具（第一支列出 SDN、Ansible、Puppet、Python script；YAML 那支提到 Ansible 用 YAML，並說 Ansible 會在之後的影片再講）。各工具的詳細比較**不在逐字稿內**，下面是依 CCNA 考綱的常見知識補充；細節以官方文件為準。

## 故事鉤子

Rooty 丟給你一張清單：「一百台設備要統一加 Loopback，還要確保明年也長一樣。你已經知道可以寫 Python script。但老闆想要的是『把想要的狀態寫成一份檔案，工具自己去對齊』。」Switchy 舉手：「叮！那就是設定管理工具（configuration management tools）！」

## 比喻

叮！**設定管理工具**像「裝潢施工說明書」。Ansible 是你拿著說明書「**主動**到每戶去施工」（推送模式，push）。Puppet、Chef 則像每戶住了一位「**駐點師傅**」（代理程式，agent），定時去中央辦公室拿最新說明書、自己對照施工（拉取模式，pull）。

> 比喻在此為止：Ansible 其實是從控制端連線進設備執行任務，並不是真人到場；Puppet / Chef 的 agent 是跑在被管端的軟體；網路設備能否裝 agent、怎麼管，因平台而異，以官方文件為準。

## 正式說明

自動化網路的做法不只 SDN：還有 Python script、Ansible、Puppet 等（逐字稿原話列舉）。設定管理工具的共通點：把「想要的設定」寫成程式碼／檔案，大量套用到許多設備，並維持一致，對抗 configuration drift。

| 工具 | 架構 | 傳送模式 | 設定檔語言／格式（補充） |
|---|---|---|---|
| **Ansible** | **無代理程式（agentless）**（被管設備不用裝 agent，常用 SSH 連線） | **推送（push）**：控制端主動推送 | **Playbook**，用 **YAML** 撰寫；工具本身以 Python 開發 |
| **Puppet** | 通常需在被管端裝**代理程式（agent）**（網路設備的做法因平台而異，以官方文件為準） | **拉取（pull）**：agent 向 Puppet server 拉取 | **Manifest**，使用 Puppet 自己的宣告式語言 |
| **Chef** | 需要**代理程式（agent）** | **拉取（pull）** | **Recipe / Cookbook**，使用 **Ruby** |
| **Terraform** | Agentless，透過 provider 呼叫各平台 API | 由使用者執行 plan / apply 套用 | **HCL**（HashiCorp Configuration Language）；偏重基礎設施的**佈建（provisioning）**，屬基礎設施即程式碼（Infrastructure as Code，IaC） |

額外觀念（補充）：
- **宣告式（declarative）**：描述「想要的最終狀態」，工具自己決定怎麼做到（Terraform 典型）。**命令式（imperative / procedural）**：描述「一步一步怎麼做」。
- **冪等（idempotent）**：同一份設定重複套用多次，結果一樣，不會重複建出東西。
- 逐字稿中的重要連結：**YAML** 是 Ansible 使用的資料格式，所以 YAML 的縮排規則（下一課）是學 Ansible 的前置知識。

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

**Q1.** 哪個工具不需要在被管設備上安裝 agent，並以 YAML playbook 描述任務？

**Q2.** Pull 模式是「控制端把設定推下去」還是「被管端去拿」？

**Q3.** 判斷：「Ansible 會把整個網路的 control plane 集中到單一 controller。」對或錯？

<!-- AI-ONLY -->
**A1.** Ansible。

**A2.** 被管端（agent）去 server 拿；Puppet、Chef 屬此模式。

**A3.** 錯。Ansible 是設定管理／自動化工具，把設定推給設備，並不集中 control plane（那是 SDN controller 的特徵）。
<!-- /AI-ONLY -->
