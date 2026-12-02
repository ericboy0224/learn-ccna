```
╔═ 第 1 章 · 新手村：機房 ═╗
```

# 第 1 章：新手村：機房（First Contact）

## 故事開場

早上 9:00，你拿著新的識別證走進封包城網路維運部。整層樓的人都在喊「網路斷了！」，Rooty 只丟下一句：「路徑，永遠要先問下一跳在哪。」叮！Switchy 從機櫃縫裡探出頭：「歡迎來到機房！先認人、再認線、最後學會跟設備說話。」機櫃門上貼著一張便利貼，只簽了一個字母：H。

## 學習目標

學完這章，你能：

1. 說出 Router、Switch、Firewall、Server、Client 各自的工作，並判斷一個情境該用哪一種設備。
2. 依距離與成本選擇銅線（straight-through／crossover）或光纖（multimode／single-mode）。
3. 用 TCP/IP 五層模型說明資料如何 encapsulation／decapsulation，並說出各層 PDU 名稱（segment／datagram、packet、frame）。
4. 用 console 連上 Cisco 設備，在 User EXEC、Privileged EXEC、Global configuration 之間切換。
5. 設定 hostname 與 enable secret，了解 running-config 與 startup-config 的差別並存檔。

## 對應 CCNA 200-301 考綱

- 1.1 Explain the role and function of network components（Router、Switch、Firewall、endpoint、server；TCP/IP 與 OSI 分層是理解這些元件的基礎）
- 1.3 Compare physical interface and cabling types（copper、fiber、straight-through／crossover）
- 1.4 Identify interface and cable issues（本章只涉及線材選錯造成的問題，介面計數器在 ch02）
- 5.3 Configure and verify device access control using local passwords（enable password／enable secret）

> 考綱條目編號依 Cisco 官方 CCNA 200-301 exam topics；詳見下方查核紀錄的來源。

## 章節內容

| 類型 | 檔案 |
|---|---|
| Lessons（7） | `lessons/01-network-devices`、`02-copper-cables`、`03-fiber-and-choosing-cables`、`04-tcpip-five-layers`、`05-encapsulation-pdu-osi`、`06-ios-cli-basics`、`07-config-files-and-passwords` |
| Challenges（5） | `01-build-the-map`（scenario）、`02-cable-doctor`（scenario）、`03-packet-detective`（matching）、`04-lock-the-router`（cli-sim）、`05-expired-sticky-note`（troubleshoot） |
| 測驗與 Boss | `quiz.md`（15 題）、`boss.md`（4 關）、`cheatsheet.md` |

## 來源影片

| Day | 影片 | YouTube ID |
|---|---|---|
| Day 1 | Network Devices | `H8W9oMNSuwo` |
| Day 1 Extra | Anki Flashcards | `6Atw8oMtVTA` |
| Day 1 Lab | Packet Tracer Introduction | `a1Im6GYaSno` |
| Day 2 | Interfaces and Cables | `ieTH5lVhNaY` |
| Day 2 Lab | Connecting Devices | `K6Qt23sY68Y` |
| Day 3 | How the TCP/IP Model Actually Works | `yM-XNq9ADlI` |
| Day 3 Lab | OSI Model | `7nmYoL0t2tU` |
| Day 4 | Intro to the CLI | `IYbtai7Nu2g` |
| Day 4 Lab | Basic Device Security | `SDocmq1c05s` |

## 學習小技巧：間隔重複（Anki）

原課程用 Anki 閃卡（Spaced Repetition Software，間隔重複軟體）幫助記憶：越熟的卡片，下次複習的間隔越長。本遊戲內建同樣的邏輯：Check-in、quiz 與「複習弱點」會優先出你答錯的題目。想另外使用 Anki 的人可以自己做卡片，不是必須。

## 預估時間與前置

- 原影片約 3 小時 10 分；含閱讀、Check-in、挑戰與 Boss，約 6～8 小時。
- 前置章節：無（完全小白的起點）。

## 事實查核紀錄

逐字稿標示對照影片 ID；**外部**表示逐字稿沒有、由 web search 查官方文件補上。

| # | 宣稱 | 依據 |
|---|---|---|
| 1 | Switch 通常有 24 個以上介面，只負責 LAN 內轉送；Router 介面較少，負責 LAN 之間 | 逐字稿 `H8W9oMNSuwo` |
| 2 | Client 是使用服務的裝置、Server 是提供服務的裝置，角色視情境而定 | `H8W9oMNSuwo` |
| 3 | 網路防火牆 vs host-based firewall；next-generation firewall 含 IPS | `H8W9oMNSuwo` |
| 4 | 銅線標準最長 100 m；10/100 Mbps 用 2 對、1000BASE-T 與 10GBASE-T 用 4 對（且每對雙向） | `ieTH5lVhNaY` |
| 5 | PC／Router／Firewall 在 pin 1、2 傳送，Switch 在 pin 1、2 接收；同類設備用 crossover；Auto MDI-X 自動調整 | `ieTH5lVhNaY`、`K6Qt23sY68Y` |
| 6 | 光纖：MMF 核心較寬、LED、較便宜；SMF 核心較窄、雷射、較貴；1000BASE-LX MMF 550 m／SMF 5 km；10GBASE-SR 400 m、LR 10 km、ER 30 km | `ieTH5lVhNaY` |
| 7 | 1 byte＝8 bits；網速用 bits 計；1 Kbps＝1,000 bps 逐級乘 1,000 | `ieTH5lVhNaY`；傳輸時間以 `python3 -I` 驗算（250 MB／1 Gbps＝2 s；500 MB／1 Gbps＝4 s） |
| 8 | 五層模型的名稱、工作與識別資訊（port／IP／MAC）；Switch 不算一跳 | `yM-XNq9ADlI` |
| 9 | Layer 4 PDU：TCP＝segment、UDP＝datagram；Layer 3＝packet；Layer 2＝frame（含 trailer）；ARPANET 1983/1/1 改用 TCP/IP | `yM-XNq9ADlI` |
| 10 | Packet Tracer Simulation 中 STP 只有 L1/L2、OSPF 到 L3、DHCP 到 L7（無 L5/L6）；PT 把 UDP 叫 segment | `7nmYoL0t2tU`（與標準名稱 datagram 的差異已在 lesson 05 註記） |
| 11 | RJ-45 console 用 rollover（1↔8、2↔7、3↔6、4↔5）；預設 9600／8／1／none／none | `IYbtai7Nu2g` |
| 12 | `en`、`conf t` 縮寫與 `e` 的 ambiguous；`?` 有無空格差異；`do`；`no` | `IYbtai7Nu2g`、`SDocmq1c05s` |
| 13 | running-config／startup-config；三種存檔指令；type 7（service password-encryption）與 type 5（enable secret）；secret 優先；`no service password-encryption` 不還原已加密密碼；連錯三次 `% Bad secrets` | `IYbtai7Nu2g`、`SDocmq1c05s` |
| 14 | type 7 `08026F6028` 即 `CCNA`；`enable secret Cisco`＋salt `Qt5x` 得 `$1$Qt5x$MLCeHCHotXZEUHAcq8D0W0` | 逐字稿 `IYbtai7Nu2g` 顯示 `08026F6028`；本機用 `python3 -I` 解碼與 `openssl passwd -1` 驗算 |
| 15 | 輸入未知指令時 IOS 會去做 DNS 查詢（`Translating ...`），可用 `no ip domain-lookup` 關閉 | **外部**：Cisco 官方文件 https://www.cisco.com/c/en/us/support/docs/routers/10000-series-routers/46253-ipdomain-lookup.html |
| 16 | `show startup-config` 顯示 NVRAM 內容，真實 IOS 輸出含 `Using X out of Y bytes` | **外部**：https://cisco.com/E-Learning/bulk/public/tac/cim/cib/using_cisco_ios_software/cmdrefs/show_startup-config.htm |
| 17 | 考綱條目 1.1／1.3／1.4／5.3 | **外部**：https://learningcontent.cisco.com/documents/200-301-CCNA-v1.0.pdf |
| 18 | 新增 pt-lab（c06）：2960 的 Gi0/1 上行埠、2911 的 Gi0/0、Router 介面預設 shutdown | 逐字稿 `K6Qt23sY68Y`、`SDocmq1c05s`；介面預設 shutdown 為 IOS 行為，以官方文件為準；**未在 Packet Tracer 實機驗證**（本環境無法執行） |

**審稿備註**

- 原逐字稿 Day 1 以 AirDrop 為例，但 AirDrop 只能由寄件者推送，不適合當「client 向他人索取檔案」的例子；本章改用「同事的筆電開共用資料夾」說明角色視情境而定。
- 逐字稿把 `do` 的指令名稱在總結處誤說成 `run`（影片自己已標 ERRATA），本章一律寫 `do`。
- Packet Tracer 顯示的 `Using 505 bytes` 與真實 IOS 的 `Using X out of Y bytes` 格式不同，已在 lesson 07 註明。
- 錯誤訊息中 `^` 標記的精確欄位位置未逐一驗證，故教材只引用訊息文字，不渲染 caret 位置。
- 2026-12-02：Check-in 全部改為英文題目（解析繁中附中文大意）；challenges 加英文任務句；新增 pt-lab c06。
