```
╔═ 第 5 章 · VLAN 住宅區 ═╗
```

# 第 5 章：VLAN 住宅區（VLAN District）

## 故事開場

封包城新蓋的住宅區，工程部、人資部、業務部全擠在同一條走廊。工程部有人喊一聲「誰是 10.0.0.5？」，整棟樓的電腦全被吵醒，連薪資系統都卡了。Rooty 看著機房，淡淡一句：「他們共用同一個廣播域，什麼都聽得到。」叮！Switchy 舉手：「那我們幫每個部門砌一道看不見的牆吧！不過牆砌好之後……他們要怎麼串門子？」Rooty：「路徑，永遠要先問下一跳在哪。」

## 學習目標

學完這章，你能：

1. 說明 VLAN 與 broadcast domain 的關係，並判斷一張圖裡有幾個 broadcast domain。
2. 建立 VLAN、設定 access 埠，用 `show vlan brief` 驗證（含預設 VLAN 1 與 1002–1005）。
3. 設定 802.1Q trunk：allowed VLAN、native VLAN，並用 `show interfaces trunk` 排錯。
4. 用 router-on-a-stick（子介面）與 Layer 3 switch 的 SVI 做 inter-VLAN routing。
5. 用 CDP 與 LLDP 探索鄰居、畫出網路圖，並比較兩者的預設值與指令。
6. 知道 DTP 與 VTP 是什麼、為什麼出事（背景知識，非 v1.1 考綱明列範圍）。

## 對應 CCNA 200-301 考綱（v1.1 編號）

- 2.1 Configure and verify VLANs (normal range) spanning multiple switches（含 access ports、default VLAN、InterVLAN connectivity）
- 2.2 Configure and verify interswitch connectivity（trunk ports、802.1Q、native VLAN）
- 2.3 Configure and verify Layer 2 discovery protocols (Cisco Discovery Protocol and LLDP)
- 1.13 Describe switching concepts（lesson 01 的 flooding 與 broadcast domain，輕度相關）
- 背景：DTP（lesson 07）與 VTP（lesson 08）**不在** v1.1 考綱明列範圍，列為實務與排錯背景。

> 注意：Cisco 公告 CCNA 200-301 將由 v1.1 改版為 v2.0（參考資料指出約 2027 年初生效，確切日期請以 Cisco Learning Network 公告為準），條目編號與措辭可能改變；本章的 VLAN、trunk、router-on-a-stick、CDP／LLDP 概念不受影響。

## 章節內容

| 類型 | 檔案 |
|---|---|
| Lessons（10） | `01-why-vlan`、`02-access-ports`、`03-trunk-dot1q`、`04-trunk-config`、`05-router-on-a-stick`、`06-layer3-switch-svi`、`07-dtp`（背景）、`08-vtp`（背景）、`09-cdp`、`10-lldp` |
| Challenges（6） | `01-three-departments`（cli-sim）、`02-trunk-roas`（cli-sim）、`03-svi-upgrade`（cli-sim）、`04-dtp-vtp-detective`（troubleshoot，背景）、`05-neighbor-map`（scenario）、`06-packet-tracer-vlan-lab`（pt-lab） |
| 測驗與 Boss | `quiz.md`（15 題）、`boss.md`（4 關）、`cheatsheet.md` |

## 來源影片

| Day | 影片 | YouTube ID | 長度 |
|---|---|---|---|
| Day 16 | VLANs (Part 1) | `cjFzOnm6u1g` | 23 分 |
| Day 16 Lab | VLANs (Part 1) | `-tq7f3xtyLQ` | 11 分 |
| Day 17 | VLANs (Part 2) | `Jl9OOzNaBDU` | 40 分 |
| Day 17 Lab | VLANs (Part 2) | `iRkFE_lpYgc` | 23 分 |
| Day 18 | VLANs (Part 3) | `OkPB028l2eE` | 32 分 |
| Day 18 Lab | VLANs (Part 3) | `MQcCr3QW1vE` | 25 分 |
| Day 19 | DTP/VTP | `JtQV_0Sjszg` | 37 分 |
| Day 19 Lab | DTP/VTP | `ngTns2vF_44` | 18 分 |
| Day 36 | CDP & LLDP | `_hnMZBzXRRk` | 39 分 |
| Day 36 Lab | CDP & LLDP | `4s8qqL7R9W8` | 24 分 |

## 預估時間與前置

- 原影片合計約 4 小時 32 分；含閱讀、Check-in、挑戰（含 Packet Tracer 實作）與 Boss，約 8～12 小時。
- 前置章節：ch01（設備、線材、IOS CLI）、ch02（乙太網路、MAC、ARP、介面設定）、ch03（路由表、gateway）、ch04（子網計算，本章 IP 規劃大量用到 /26 與 /30）。
- 建議安裝 Cisco Packet Tracer，挑戰 06 與多數 Lab 需要；沒有的話可由 AI 以 cli-sim 方式陪練（XP 減半）。

## 事實查核紀錄

查核方式：本環境無法直接開啟 cisco.com／rfc-editor.org，外部事實都是用 WebSearch 取得的**搜尋摘要或第二手來源**（Cisco Community、Cisco Press／O'Reilly 目錄、Wireshark wiki、課程教材轉載、Packet Tracer 教材轉載）；逐字稿不在本環境。所有 IP 規劃以 `python3 -I` 與 `ipaddress` 驗算。各 lesson 的 `## 來源` 列出細節。

| 宣稱 | 依據 |
|---|---|
| CCNA v1.1 考綱：2.1 VLAN、2.2 trunk／802.1Q／native VLAN、2.3 CDP 與 LLDP；DTP／VTP 未列 | 搜尋摘要與第二手考綱轉載；官方 Exam Topics 頁面無法直接開啟，開考前請再核對（lesson 07／08 已加考綱註記） |
| 廣播域、flooding、VLAN 的目的（效能、安全）、VLAN 間要 Layer 3 | 標準 Layer 2 概念；Cisco 官方認證指南章節目錄 |
| VLAN 1 預設、normal 1–1005、extended 1006–4094、可用 ID 1–4094 | Cisco VLAN 設定文件摘要（Catalyst 時代）；0 與 4095 保留來自 IEEE 802.1Q 說明（Wikipedia 整理） |
| `switchport access vlan` 對不存在的 VLAN 自動建立 | Cisco Press 文章（僅確認行為，提示訊息措辭為常見輸出） |
| 802.1Q tag：4 bytes、TPID `0x8100`、PCP 3／DEI 1／VID 12 bits | IEEE 802.1Q 說明（Wikipedia 整理，標準原文未取得） |
| native VLAN 預設 1、untagged、兩端須一致 | Catalyst 2960 軟體設定指南摘要與鏡像頁 |
| 2960 沒有 `switchport trunk encapsulation`；3560 有 | Cisco Community 回覆（二手） |
| `allowed vlan` 的 add／remove／all／except 與預設全部 | 2960 軟體設定指南鏡像頁；`none` 來自 O'Reilly 摘錄 |
| ROAS：`encapsulation dot1Q`、先設 encapsulation 才能設 IP、native 兩種做法 | Cisco「Configure InterVLAN Routing」摘要與 Community 文件 |
| SVI up 條件（VLAN 存在、有 up 埠、不可 shutdown）；建 SVI 不自動建 VLAN；`ip routing`、`no switchport` | Cisco Catalyst 6500 autostate 文件（較大型平台，視為通則）；Cisco Inter-VLAN routing 文件摘要 |
| CDP：預設開、60／180 秒、v2、`show cdp neighbors` 欄位、`detail` 才有 IP | Cisco IOS 設定文件與指令說明（搜尋摘要） |
| LLDP：IEEE 802.1AB、預設關、`lldp run`、`lldp transmit`／`lldp receive`、reinit 2 秒 | Cisco Multivendor Network Configuration 摘要；reinit 來自 IOS XR 文件 |
| DTP：Cisco 私有、2960 預設 dynamic auto、模式結果表、`nonegotiate` 限制 | Cisco Networking Academy 教材與 Community 討論（二手） |
| VTP：模式、revision 覆蓋、v1／v2 只傳 normal range | Cisco VTP 文件摘要（背景知識） |
| 本章全部 IP 規劃、子網、gateway、broadcast | `python3 -I` + `ipaddress` 驗算（lesson、challenge、boss、pt-lab） |

**審稿修正與調整**

- quiz：舊草稿未經查核。修正：Q14 的 CDP 輸出（Capability 與 Platform 欄）改為與 lesson 09 一致（`R B S I`、`WS-C2960-`）；舊 Q15 選項「LLDP 需分別啟用」改為「以獨立的 `lldp transmit`／`lldp receive` 控制」（依 Cisco 文件，`lldp run` 後介面預設即收送）；舊 Q13（VTP revision）移除，DTP 只留一題並標示背景；新增 native VLAN mismatch 情境題。其餘題目的 VLAN、trunk、ROAS、SVI 答案與 lesson 一致，**沒有發現答案本身錯誤**。
- 影片與 Cisco 文件的差異：LLDP 在 `lldp run` 後是否還要手動 `lldp transmit`／`lldp receive`，lesson 10 已記錄，做法是以 `show lldp interface` 確認。

**仍未能驗證的項目**（正文已標示「以官方文件為準」或「以實機為準」）

1. `show interfaces trunk` 的確切欄位排版（本章為依常見輸出整理的示意）。
2. VLAN 1002–1005 在 Catalyst 2960 上不可刪除（原文出自較大型平台文件，視為通則）。
3. `% Access VLAN does not exist. Creating vlan N` 的逐字措辭。
4. LLDP 的 `lldp timer` 預設 30 秒、`lldp holdtime` 預設 120 秒在 IOS 上的官方逐字依據（只在 Cisco Community 的指令說明輸出與第二手教材看到）。
5. CDP 目的 MAC `0100.0CCC.CCCC` 與 LLDP 目的 MAC `0180.C200.000E`（Wireshark wiki 等第二手來源）。
6. Packet Tracer 是否支援 `switchport nonegotiate`、`show lldp neighbors`，以及各版本的 L3 交換器指令；PT 輸出排版與真機不同。
7. VTP 預設執行 v1（由「v2、v3 預設關閉」推得）。
8. native VLAN 不一致時 `%CDP-4-NATIVE_VLAN_MISMATCH` 的逐字訊息（只見於 Cisco Community 知識庫）；`%CDP-4-DUPLEX_MISMATCH` 格式未能查證。

## 來源

- CCNA 200-301 考綱（v1.0／v1.1 PDF）：https://learningcontent.cisco.com/documents/200-301-CCNA-v1.0.pdf （經 WebSearch 摘要確認，頁面未能直接開啟）
- CCNA v2.0 改版時程：WebSearch 結果中的第二手說法（約 2027 年 2 月），以 Cisco Learning Network 公告為準。
- 其餘來源見各 lesson 與 challenge 的 `## 來源`。
