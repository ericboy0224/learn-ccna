---
id: ch13-l01
title: 一百台設備不能手動設定：自動化與三個 Plane
days: [59]
videos: [4tsBgMCPVuc]
exam: [6.1, 6.2]
xp: 10
---

## 故事鉤子

封包城 NOC 的警報響了：老闆要求「明天早上以前，一百台路由器全部加上同一個 Loopback 介面」。Rooty 把一杯冷掉的咖啡推給你：「你打算一台一台 SSH（Secure Shell，加密的遠端登入）進去敲嗎？」你看了看時鐘，再看了看那一百台設備……

## 比喻

叮！想像你是學校廣播員。傳統做法是「跑到每間教室，一間一間敲門講同一句話」，講到第 37 間你開始口誤、第 80 間你已經忘了自己講過什麼。自動化就是「按下廣播鈕，一百間教室同時聽到一模一樣的話」。

> 比喻在此為止：自動化工具其實仍是逐台連線去套設定，只是由程式代勞、速度快且內容一致，並不是真的把訊號「同時」送進每台設備；它的價值在於一致與可重複。

再叮一次！**三個 Plane** 像一間餐廳：
- 資料平面（**data plane**）= 送餐的服務生，真的把菜端到客人桌上。
- 控制平面（**control plane**）= 櫃檯的帶位表和路線圖，決定「哪一道菜要走哪條路」。
- 管理平面（**management plane**）= 老闆用對講機進來巡店、查帳、對時鐘，不直接端菜。

> 比喻在此為止：真實設備裡三個 plane 是「同一台機器上的邏輯分類」，不是三個人；control / management plane 的流量由 CPU 處理，data plane 則由專用硬體（ASIC）處理。

## 正式說明

### 傳統管理方式的痛點

傳統模式：工程師用 SSH（Secure Shell）、Telnet、Console 或 GUI，**一台一台**登入設備的命令列介面（CLI，Command-Line Interface）設定。缺點：

- **人為錯誤**：打錯 IP 這類 typo 很常見，找起來又特別花時間。
- **耗時、沒效率**：設備一多，重複動作吃掉大量工時。
- **設定漂移（configuration drift）**：組織本來有標準設定範本，但年復一年有人手動改，各台設備慢慢偏離標準，之後排錯更困難。

### 自動化的好處

- 減少人為錯誤（typo）
- 可擴充性（scalability）：新部署、全網變更、排錯都能大幅縮短時間
- 全網政策一致（policy compliance）：標準設定、軟體版本都能確保一致
- 降低 **OpEx**（Operating Expenses，營運費用）：每項工作花更少人時，工程師能做更重要的事

做法不只一種：SDN、Ansible、Puppet、Python script……（細節在後面課程）。

> 考綱提醒：CCNA 只要你「解釋、比較、描述、辨識、解讀」自動化概念，**不需要你真的寫自動化程式**。

### 為什麼設備做很多事，要分 Plane？

路由器不只轉送封包：它還跑 OSPF（Open Shortest Path First）建路由表、用 ARP（Address Resolution Protocol）建 ARP 表、寫 Syslog（系統日誌）、讓你 SSH 進來。交換器還有 STP（Spanning Tree Protocol）、MAC address table。這些功能可以**邏輯上**分成三群：

| Plane | 做什麼 | 例子 |
|---|---|---|
| 資料平面（**data plane**，又稱轉送平面 forwarding plane） | 把使用者資料從一個介面轉到另一個介面 | 查路由表轉送、重新封裝 L2 header、依 MAC table 轉送或 flood（泛洪）、加/拆 802.1Q（dot1q）VLAN tag、NAT（Network Address Translation）、ACL（Access Control List）/ port security 的允許或丟棄 |
| 控制平面（**control plane**） | 建立並維護「讓 data plane 做決定」所需的表格，屬於「額外負擔（overhead）」工作 | OSPF 建路由表、ARP 建 ARP 表、STP 決定哪些埠可用、學習 MAC address table |
| 管理平面（**management plane**） | 管理設備本身，不直接影響封包轉送 | SSH、Telnet、Syslog、SNMP（Simple Network Management Protocol）、NTP（Network Time Protocol） |

```
   工程師 ──SSH──▶ [Management plane] 設定 OSPF
                         │
   R1 ◀──OSPF──▶ R2  [Control plane] 建路由表
                         │ 表格告訴
                         ▼
   PC ─────────────▶ [Data plane] ─────────▶ 目的地
```

重點：
- **傳統網路中 data plane 與 control plane 都是「分散式（distributed）」**：每台設備各有自己的一套，不存在一個集中的大腦。
- Control plane 和 management plane 通常由 **CPU** 處理；data plane 為了速度，用專用晶片 **ASIC**（Application-Specific Integrated Circuit）處理，表格放在 **TCAM**（Ternary Content-Addressable Memory）這種超快查表記憶體。MAC address table 也常被叫做 **CAM table**（Content-Addressable Memory，內容定址記憶體）。
- 「要送給設備自己」的控制/管理流量由 CPU 處理；「要穿過設備」的資料流量由 ASIC 處理。（並非 100% 絕對，細節留給 CCNP。）

## 考試會怎麼考

1. **功能分類題**：給你 OSPF、ARP、NAT、NTP、STP、ACL、SSH，問各屬於哪個 plane。
   - 陷阱：**NAT 與 ACL 的「放行/丟棄」屬於 data plane**（它們是轉送過程的一部分），不是 control plane。
   - 陷阱：NTP 是 **management plane**（只負責校時，不影響轉送決策）。
2. **自動化好處（選兩個）**：減少人為錯誤、降低 OpEx 是標準答案；「讓設備不需要 CLI 就沒有 plane」之類的選項是干擾。
3. **傳統網路 data/control plane 的架構**：答案是 distributed（每台設備各自一套）。
4. 看到 **TCAM / CAM table / ASIC**：知道它們跟 data plane 的高速轉送有關。
5. 陷阱：自動化 ≠ 一定要用 SDN。Python script、Ansible 等也算自動化，傳統網路同樣能自動化。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| automation | 網路自動化 | The use of software, scripts or tools to perform network tasks with minimal manual CLI input. |
| configuration drift | 設定漂移 | The gradual deviation of device configurations from the organization's standard template. |
| OpEx (operating expenses) | 營運費用 | The ongoing cost of running the network, which automation reduces by saving man-hours. |
| data plane (forwarding plane) | 資料平面（轉送平面） | The plane that performs all tasks involved in forwarding user data from one interface to another. |
| control plane | 控制平面 | The plane that builds the tables (routing, ARP, MAC address) the data plane uses to make forwarding decisions. |
| management plane | 管理平面 | The plane made up of the protocols used to manage the device itself, such as SSH, SNMP, Syslog and NTP. |
| distributed control plane | 分散式控制平面 | In a traditional network, each device runs its own control plane and data plane. |
| ASIC / TCAM | 專用積體電路／三元內容定址記憶體 | Specialized hardware and fast lookup memory that process data plane traffic instead of the CPU. |

## 記憶口訣

**「資料送、控制算、管理管」**：Data 送貨、Control 算路、Management 管人（管設備）。

## Check-in

**Q1.** A router performs Network Address Translation (NAT) to change the source IP address of a user packet and forwards it out the WAN interface. Which logical plane does this action belong to?
A. Control plane　B. Management plane　C. Data plane　D. Application plane

**Q2.** Which two benefits are provided by network automation? (Choose two.)
A. Lower operating expenses (OpEx)
B. Eliminates the need for OSPF neighbors
C. Fewer human errors such as typos
D. Removes MAC address tables from switches

**Q3.** In a traditional (non-SDN) network, how is the control plane deployed, and which plane does NTP belong to?
A. Centralized; control plane
B. Distributed; management plane
C. Distributed; data plane
D. Centralized; management plane

<!-- AI-ONLY -->
**Q1 答案：C。** 中文大意：路由器執行 NAT 改寫來源 IP 並轉送封包，這屬於哪個平面？NAT 是封包轉送過程的一部分，屬於 data plane（forwarding plane）。A：control plane 負責建表（OSPF、ARP、STP 等）；B：management plane 負責管理設備本身（SSH、NTP、SNMP、Syslog）；D：不是網路設備三大平面之一。
**Q2 答案：A、C。** 中文大意：哪兩項是網路自動化的好處？（選兩個）自動化可節省人力工時降低 OpEx（A），並減少手動輸入 CLI 的人為錯誤（C）。B、D 是無關的捏造選項。
**Q3 答案：B。** 中文大意：傳統網路中 control plane 是如何部署的？NTP 屬於哪個平面？傳統網路中每台設備各自運行自己的 control plane 與 data plane（分散式，distributed）；NTP 只負責校準設備時間，不參與封包轉送或建表，屬於 management plane。
<!-- /AI-ONLY -->

## 來源

- CCNA 200-301 v1.1 考綱 6.1（Explain how automation impacts network management）與 6.2（Compare traditional networks with controller-based networking）— https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）
- Cisco 設備三大平面與 ASIC／TCAM 概念 — 經 WebSearch 彙整 Cisco 官方技術文件摘要與 Cisco Live 簡報（https://www.cisco.com/ ）
- 說明：MAC learning 在不同交換器平台上可由 ASIC 硬體輔助完成，但在 CCNA 邏輯分層觀念中歸類於建立轉送表的 control plane（依平台實作細節請以官方文件為準）。
