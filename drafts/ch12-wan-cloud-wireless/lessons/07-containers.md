---
id: ch12-l07
title: 便當盒 vs 小套房：Container 與 VM 的差別
days: [54]
videos: [K731pAS22Aw]
exam: [1.12]
xp: 10
---

# 便當盒 vs 小套房：Container

## 故事鉤子

叮！機房裡的 VM 已經很省空間，但開機要等好幾分鐘，每台還要自帶一整套 OS（作業系統）。Rooty 說：「有人想出更輕的辦法：**容器（container）**。」

## 比喻

叮！VM 像**公寓套房**：每間都有自己的廚房、衛浴、電表（自己的作業系統）。Container 像**共用大廚房裡的便當盒**：每個便當盒只裝一道菜加調味料（App 與相依套件），大家共用同一個廚房（Host OS）。便當盒小又快，但廚房著火（OS 當機），所有便當一起遭殃。

> 比喻在此為止：真實的 container 之間仍有一定程度的隔離，只是共用同一個 Host OS，隔離強度比 VM 弱；「便當盒」只是形容它輕、沒有自己的 OS。

## 正式說明

### Container 的架構

由下而上：**硬體 → Host OS（通常是 Linux）→ Container Engine（例如 Docker Engine）→ 多個 Container**。

- **容器（container）**：把一個 App 與它需要的 **binaries 與 libraries（相依檔案）** 打包成軟體包。一般是一個 container 一個 App。
- 與 VM 的最大差別：**Container 裡沒有自己的 OS**，大家共用 Host OS；VM 每台都要跑自己的 OS。下面所有優缺點都由這點而來。
- **容器編排工具（container orchestrator）**：自動化部署、管理、擴縮大量 container 的軟體平台，例如 **Kubernetes**（最流行）、Docker Swarm。
- **微服務（microservices）**：把一個大型應用拆成很多小服務（可達數百個），各自跑在 container 裡；大型系統的 container 數量可達上千個，無法手動管理，所以需要 orchestrator。
- **容器引擎（container engine）**：讓 container 跑起來的軟體，例如 Docker Engine（最常見）。Docker Engine 是 engine，**不是** orchestrator。

### VM vs Container

| 比較項目 | VM | Container |
|---|---|---|
| 作業系統 | 每個 VM 都有自己的 guest OS | 共用 Host OS |
| 啟動時間 | 數分鐘 | 毫秒級 |
| 磁碟大小 | 常為數十 GB | 通常數十 MB |
| CPU / RAM 用量 | 較多 | 較少 |
| 可攜性 | 好（同 hypervisor 間搬移） | 更好（Docker container 幾乎能在任何容器服務執行） |
| 隔離與安全 | **較強**（OS 分開） | 較弱（OS 掛了全部受影響） |

趨勢：隨著微服務、自動化與 **DevOps（software development 與 IT operations 的結合）** 興起，container 越來越流行，但 VM 仍廣泛使用，不會消失。容器內的 binaries 與 libraries 是 App 所需的軟體函式庫與服務；VM 裡也有，兩者差別在 VM 還多帶一整套 guest OS。

## 考試會怎麼考

1. **Container 跑在哪些東西上？** 硬體 → OS → Container engine → Containers。
2. **哪些是 container orchestrator？（選兩個）** Kubernetes、Docker Swarm；Docker Engine 是 container engine，Hyper-V 是 Type 1 hypervisor。
3. **VM 與 container 比較**：VM 較耗資源、較隔離；container 較輕快。
4. **陷阱**：說 container 「比較安全隔離」是錯的，隔離度較高的是 VM。Container 的堆疊是 hardware → host OS → container engine → containers，沒有 hypervisor 這一層（註：實務上也常把 container 跑在雲端 VM 裡面，但就概念架構而言 container 本身不需 hypervisor）。Hyper-V 是 Microsoft 的 Type 1 hypervisor，與 container 無關。

## Exam Keywords

| English term | 中文 | 一句英文定義（考試措辭） |
|---|---|---|
| container | 容器 | A software package that contains an application and all of its dependencies (binaries and libraries) needed to run. |
| container engine | 容器引擎 | Software on which containers run, installed on top of the host OS (for example Docker Engine). |
| container orchestrator | 容器編排工具 | A software platform for automating the deployment, management and scaling of containers (for example Kubernetes, Docker Swarm). |
| microservices | 微服務 | An architecture that divides a larger solution into many smaller parts, each typically running in its own container. |
| host OS | 主機作業系統 | The operating system running directly on the hardware, shared by all containers on that host. |
| DevOps | 開發與維運整合 | The combination of software development and IT operations. |

## 記憶口訣

**「VM 帶 OS，Container 不帶 OS」**；VM 重、慢、隔離好；Container 輕、快、共用廚房。

## Check-in

**Q1.** What is the fundamental architectural difference between a container and a virtual machine (VM)?
A. A container includes its own full guest OS, while a VM shares the host OS
B. A container shares the host OS kernel and packages only the application and its dependencies, while each VM runs its own guest OS
C. Containers require a Type 1 hypervisor, while VMs do not
D. Containers take several minutes to boot, while VMs boot in milliseconds

**Q2.** Which category does Kubernetes belong to?
A. Type 1 hypervisor
B. Container engine
C. Container orchestrator
D. Layer 2 virtual switch

**Q3.** Between a traditional VM and a container, which provides stronger OS-level isolation?
A. Container, because it shares the host kernel
B. VM, because each VM runs its own separate guest operating system
C. Both provide identical hardware isolation
D. Neither provides any isolation

<!-- AI-ONLY -->
**Q1 答案：B。** 中文大意：Container 與 VM 最根本的架構差別是什麼？Container 不含獨立作業系統，共用 Host OS 核心，只打包應用程式與 binaries／libraries；每個 VM 則各自擁有完整的 guest OS。
**Q2 答案：C。** 中文大意：Kubernetes 屬於哪一類工具？Kubernetes（以及 Docker Swarm）是 **container orchestrator**（容器編排工具）；Docker Engine 才是 container engine。
**Q3 答案：B。** 中文大意：VM 與 container 哪個隔離性較強？**VM** 隔離性較強，因為各 VM 擁有獨立的 guest OS；container 共用同一個 Host OS 核心，一旦 Host OS 出問題會影響上面所有 container。
<!-- /AI-ONLY -->

## 來源

- CCNA 200-301 v1.1 考綱 1.12（Explain virtualization fundamentals: server virtualization, containers, and VRFs）— https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）
- Docker Engine、Kubernetes 與 VM vs Container 架構比較 — 業界容器技術標準文件（https://docs.docker.com/ 、https://kubernetes.io/docs/ ，經 WebSearch 摘要確認，原文未直接開啟）。
