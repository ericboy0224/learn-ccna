---
id: ch12-l06
title: 雲端：五特性、三服務、四部署
days: [54]
videos: [_S3greGajJA]
exam: [1.2]
xp: 10
---

# 雲端：把機房「租」起來

## 故事鉤子

叮！老闆又有新點子：「我們不要買伺服器了，全部上雲！」Rooty 的眉毛抖了一下：「雲端不是魔法，它有一份官方定義，考試就考這份。」

## 比喻

叮！傳統 IT 像**自己買房**（on-premises）；colocation 像**租車位放自己的車**；雲端像**叫計程車與訂旅館**：用多少付多少、隨叫隨到、不必管引擎怎麼保養。

而 SaaS / PaaS / IaaS 像三種「開餐廳」的方式：

- **SaaS**＝直接去餐廳吃現成的餐點（只負責用）。
- **PaaS**＝租一間設備齊全的廚房，自己帶食譜煮自己的菜（管自己的程式與資料）。
- **IaaS**＝租一間有水電的空店面，爐具、裝潢、菜單都自己來（管 OS 以上全部）。

> 比喻在此為止：雲端的「隨需」「計量」是 NIST 定義的特性，計程車比喻只說明「用多少付多少」；三個服務模型的實際分界以 NIST 定義為準，下表是簡化圖。

## 正式說明

### 傳統部署（on-premises 與 colocation）

- **On-premises**：機器全在公司自己的場地，自己買、自己管電力與冷卻。
- **Colocation**：向資料中心租機架空間，機器是你的，場地、電力、冷卻、實體安全由資料中心供應。
- 雲端是另一個選項（現在常見三者混用）。

### 雲端的定義（NIST SP 800-145，美國國家標準暨技術研究院）

> 一種可以**隨處（ubiquitous）、方便、隨需**存取「共享資源池」（網路、伺服器、儲存、應用、服務）的模型，資源可快速配置與釋放，幾乎不需要管理工作或與服務商互動。

由 **5 個基本特性、3 種服務模型、4 種部署模型**組成。

### 五個基本特性

| 特性 | 白話 |
|---|---|
| On-demand self-service | 自己上網頁點一點就開通，不用打電話找業務 |
| Broad network access | 透過標準網路（Internet、WAN）、各種裝置都能用 |
| Resource pooling | 服務商把資源放進**共用池**，多租戶（multi-tenant）依需求動態分配 |
| Rapid elasticity | 快速擴張與縮減，對客戶來說資源看起來像是無限 |
| Measured service | 用量被計量、可監控，按用量計費 |

### 三種服務模型（誰管多少？）

```
            你管的 ▓    服務商管的 ░
 層級          IaaS     PaaS      SaaS
 應用程式       ▓        ▓         ░
 你的資料       ▓        ▓         ░*
 執行環境/中介層 ▓        ░         ░
 作業系統       ▓        ░         ░
 虛擬化/伺服器   ░        ░         ░
 儲存/網路      ░        ░         ░
 實體機房       ░        ░         ░
```

\* SaaS 的使用者仍可調整「使用者層級的應用程式設定」（NIST 原文：limited user-specific application configuration settings）。此圖依常見雲端分層責任簡化，以 NIST SP 800-145 文字定義為準。

| 模型 | 你拿到什麼 | 例子 |
|---|---|---|
| **SaaS** Software as a Service | 直接用**應用程式** | Microsoft 365（Office 365）、Gmail、Salesforce |
| **PaaS** Platform as a Service | **開發與執行平台**：部署自己寫的程式，免管底層 OS | **AWS Elastic Beanstalk**、**Google App Engine**、Azure App Service（註：AWS Lambda 屬 Serverless／FaaS，廣義亦常歸類在 PaaS 範疇） |
| **IaaS** Infrastructure as a Service | **虛擬機、儲存、網路**，OS 自己裝 | Amazon EC2、Google Compute Engine、Azure Virtual Machines |

IaaS 客戶的控制權最大，SaaS 最小。

### 四種部署模型

| 模型 | 說明 |
|---|---|
| **Private cloud** | 專供**單一組織**使用；可由組織或第三方擁有，可在機房內或外 |
| **Community cloud** | 專供有共同考量（任務、安全、法遵）的**一群組織**；最少見 |
| **Public cloud** | 對**一般大眾**開放，在服務商場地；最常見（AWS、Azure、GCP、OCI…） |
| **Hybrid cloud** | private、community、public 其中**兩種以上**，各自保持獨立，以標準或專有技術綁在一起，讓資料與應用可攜（例如 cloud bursting：私有雲資源不夠時，把負載轉到公有雲） |

重點：**cloud ≠ off-premises**。Private cloud 完全可以在自家機房。

### 好處（別神化）

- **成本**：**CapEx（Capital Expenses，資本支出，一次性大額）** → **OpEx（Operating Expenses，營運支出，經常性小額）**。
- **全球擴張**、**速度與敏捷**、**生產力**（免採購、上架、裝 OS）、**可靠度**（備份與跨地備援）。
- 不代表雲端永遠最好；多數公司是 on-prem + colo + 公有雲混用。

### 怎麼連上雲？

- 透過**私有 WAN**（例如 MPLS VPN）或透過 **Internet**（便宜靈活，但要用 VPN 加密）。
- 一樣要考慮備援（避免單點故障）。

## 考試會怎麼考

1. **哪個不是基本特性？** → 「無限資源池」不是；是「**看起來**無限」的 rapid elasticity。
2. **SaaS/PaaS/IaaS 配對**：用 Office 365 = SaaS；在 AWS 開 VM = IaaS；部署自己寫的 app 到託管平台 = PaaS。
3. **哪種部署模型可以在 off-premises？** 全部都可以；但 private 也可能在 on-premises。
4. **陷阱**：Hybrid 不是一種全新的雲，而是前三種（private／community／public）至少兩種的組合；CapEx vs OpEx 別搞反（雲端把 CapEx 變成 OpEx）；「cloud = off-premises」是錯的，private cloud 可以在 on-premises。

## Exam Keywords

| English term | 中文 | 一句英文定義（考試措辭） |
|---|---|---|
| on-demand self-service | 隨需自助服務 | A consumer can unilaterally provision computing capabilities as needed without requiring human interaction with the service provider. |
| resource pooling | 資源池化 | The provider's resources are pooled to serve multiple consumers using a multi-tenant model. |
| rapid elasticity | 快速彈性 | Capabilities can be elastically provisioned and released to scale outward and inward with demand, and appear unlimited to the consumer. |
| measured service | 計量服務 | Resource usage is metered, monitored, controlled and reported, providing transparency for both provider and consumer. |
| SaaS / PaaS / IaaS | 軟體／平台／基礎設施即服務 | Software, Platform and Infrastructure as a Service: the consumer uses an application, deploys its own applications on a platform, or provisions processing, storage and networks and runs arbitrary software. |
| public cloud | 公有雲 | Cloud infrastructure provisioned for open use by the general public, existing on the premises of the cloud provider. |
| private cloud | 私有雲 | Cloud infrastructure provisioned for exclusive use by a single organization; it may exist on or off premises. |
| hybrid cloud | 混合雲 | A composition of two or more distinct cloud infrastructures bound together by technology that enables data and application portability. |

## 記憶口訣

- 五特性：**「自、廣、池、彈、量」**（自助、廣泛網路、資源池、彈性、計量）。
- 服務模型由「管最多」到「管最少」：**I → P → S**（**I**aaS 你管最多，**S**aaS 你只管用）。
- 部署：**私、社、公、混**。

## Check-in

**Q1.** A company launches an Amazon EC2 virtual machine in AWS, installs Linux, and manages the OS patches and web server software itself. Which cloud service model is this?
A. SaaS　B. PaaS　C. IaaS　D. Community cloud

**Q2.** An organization builds a cloud platform in its own on-premises data center exclusively for its own employees. Which cloud deployment model is this, and can a cloud exist on-premises?
A. Public cloud; no, clouds must be off-premises
B. Private cloud; yes, a private cloud can exist either on-premises or off-premises
C. Hybrid cloud; no, on-premises is never considered cloud
D. Community cloud; yes, only on-premises

**Q3.** From a financial perspective, moving from buying physical servers to consuming public cloud services typically shifts spending from CapEx to what?
A. Static routing
B. OpEx (operating expenses)
C. Colocation fees only
D. Fixed hardware depreciation

<!-- AI-ONLY -->
**Q1 答案：C。** 中文大意：公司在 AWS 開 EC2 虛擬機並自行安裝管理 Linux 與網頁伺服器，屬哪種雲端服務模型？客戶取得虛擬硬體／運算資源並自行管理作業系統以上層級，屬於 **IaaS（Infrastructure as a Service）**。
**Q2 答案：B。** 中文大意：組織在自家機房建置專供自身使用的雲端平台，屬哪種部署模型？雲端可以在地端（on-premises）嗎？專供單一組織使用的是 **Private cloud**，且依 NIST SP 800-145，private cloud 可建在 on-premises 或 off-premises（cloud 不等於 off-premises）。
**Q3 答案：B。** 中文大意：上雲在財務上通常把 CapEx（資本支出）轉成什麼？轉成按使用量定期支付的 **OpEx（Operating Expenses，營運支出）**。
<!-- /AI-ONLY -->

## 來源

- NIST Special Publication 800-145：The NIST Definition of Cloud Computing（五基本特性、三服務模型、四部署模型）— https://csrc.nist.gov/pubs/sp/800/145/final （經 WebSearch 摘要確認，原文未直接開啟）
- CCNA 200-301 v1.1 考綱 1.2.f（On-premise and cloud）— https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）。
