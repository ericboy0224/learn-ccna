# 第 13 章 · 自動化實驗室（Automation Lab）

```
╔═ 第 13 章 · 自動化實驗室 ═╗
   一百台設備，不能手動設定
╚═══════════════════════════╝
```

## 故事開場

Rooty 指著牆上一百個閃爍的設備燈：「明天以前，全部換成新標準。」Switchy 已經在轉筆：「叮！我敲到第 12 台就會把 `10` 打成 `01`……」Rooty 難得沒有罵人：「所以今天不教你敲得更快，教你**讓機器替你敲**。」Hex 在遠端留言：「看得懂 controller 的語言，才有資格跟我談。」

## 學習目標

學完這章你能：

1. 說出手動逐台設定的缺點，以及網路自動化的好處。
2. 分辨 data / control / management plane，並解釋 SDN 集中了哪個 plane。
3. 區分 SBI 與 NBI，說出常見例子；認識 Catalyst Center 與 SD-Access 的基本概念。
4. 說明 AI、ML、Predictive AI、Generative AI 的差異與在網路上的應用。
5. 讀懂 JSON，並辨認 XML、YAML 與 Ansible 等設定管理工具。
6. 說出 REST API 的 CRUD ↔ HTTP verb、狀態碼與主要特性。

## 對應 CCNA 200-301 考綱

6.0 Automation and Programmability（編號依來源逐字稿的考綱用法）：

- 6.1 Explain how automation impacts network management
- 6.2 Compare traditional networks with controller-based networking
- 6.3 Describe controller-based, software-defined architecture（overlay、underlay、fabric；control/data plane 分離；南向/北向 API）
- 6.4 Explain AI（generative and predictive）and machine learning in network operations
- 6.5 Describe characteristics of REST-based APIs（CRUD、HTTP verbs、資料編碼）
- 6.6 Recognize the capabilities of configuration management mechanisms（Ansible、Terraform；本章另補 Puppet、Chef）
- 6.7 Interpret JSON-encoded data

## 來源影片

| Day | 影片 ID | 標題 |
|---|---|---|
| 59 | `4tsBgMCPVuc` | Intro to Network Automation |
| 59 | `Fn_kAv35W5A` | AI & Machine Learning |
| 60 | `nohde2-QNJ4` | JSON, XML, & YAML |
| 61 | `Luei0p-2h10` | REST APIs |

本章沒有 Lab 影片。注意：來源影片中，Catalyst Center／SD-Access 的架構細節與 Ansible／Puppet／Chef／Terraform 的比較並未詳述（逐字稿只點名或簡述），這部分在 lesson 04、05 以「補充」標示。

## 內容清單

- lessons/：01 自動化與三個 Plane、02 SDN 與 Controller、03 AI 與 ML、04 Catalyst Center 與 SD-Access、05 設定管理工具、06 JSON、07 XML 與 YAML、08 REST API 基礎、09 REST 實戰
- challenges/：5 個（plane 分類、JSON 判讀、修資料、REST 配對、自動化策略）
- quiz.md：15 題
- boss.md：4 關（Hex 的自動化劫持）
- cheatsheet.md

## 預估時間

約 3.5–4.5 小時（lessons 約 2 小時、challenges 約 1 小時、quiz + boss 約 1 小時）。

## 前置章節

建議先完成 ch01–ch12（尤其 ch12 的 WLC 觀念有助理解 controller；ch10 的 SSH/Syslog/SNMP/NTP 有助分辨 management plane）。
