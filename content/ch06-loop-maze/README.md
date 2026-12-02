```
╔═ 第 6 章 · 迴圈迷宮 ═╗
```

# 第 6 章：迴圈迷宮（Loop Maze）

## 故事開場

凌晨三點，封包城全城的交換器燈號一起瘋狂閃爍，沒有人能上網。Rooty 用紅筆圈出三台交換器圍成的那個三角形：「為了保險多拉的備援線，反過來把全城拖下水。」叮！小交 Switchy 小聲問：「那我們把備援線拔掉？」Rooty 搖頭：「備援要留，但每一圈只准留一條路通。你要學會選市長、擺路障、替門口請保全，最後把兩條線綁成一條。」他把碼表按下：「先從五十秒開始。」

## 學習目標

學完這章，你能：

1. 解釋 Layer 2 loop 如何造成 broadcast storm 與 MAC flapping，以及 STP 如何用 blocking 解決。
2. 依 Bridge ID（priority + VLAN ID + MAC）選出 root bridge，並用 cost 表算出 root path cost，標出 root／designated／alternate（backup）埠。
3. 背出 STP 狀態與預設計時器（2／15／20）、30 秒與 50 秒的來源，並比較 802.1D 與 Rapid PVST+（三態、四角色、握手、3 個 hello）。
4. 設定 PVST+／Rapid PVST+（`root primary`／`secondary`、per-VLAN load balancing），並用 `show spanning-tree` 驗證。
5. 使用 PortFast、BPDU Guard、BPDU Filter、Root Guard、Loop Guard，說出各自的觸發條件、結果與恢復方式。
6. 設定並排錯 EtherChannel（LACP／PAgP／on），讀懂 `show etherchannel summary`。

## 對應 CCNA 200-301 考綱（v1.1 編號）

- 2.4 Configure and verify (Layer 2/Layer 3) EtherChannel (LACP)（lesson 10；Layer 3 EtherChannel 僅簡述）
- 2.5 Interpret basic operations of Rapid PVST+ Spanning Tree Protocol
  - 2.5.a Root port, root bridge (primary/secondary) and other port names（lesson 02、03、05、08、09）
  - 2.5.b Port states (forwarding/blocking)（lesson 04、08）
  - 2.5.c PortFast（lesson 06、09）
  - 2.5.d Root guard, loop guard, BPDU filter, BPDU guard（lesson 06、07）
- 背景：lesson 01 的 Layer 2 loop／broadcast storm 是 2.5 的前提；classic 802.1D（PVST+）是理解 Rapid PVST+ 的基礎，考綱以 Rapid PVST+ 為主。

> 注意：Cisco 公告 CCNA 200-301 將由 v1.1 改版為 v2.0（參考資料指出約 2027 年初生效，確切日期請以 Cisco Learning Network 公告為準），條目編號與措辭可能改變；本章的 STP／Rapid PVST+／EtherChannel 概念不受影響。

## 章節內容

| 類型 | 檔案 |
|---|---|
| Lessons（10） | `01-broadcast-storm`、`02-root-bridge-election`、`03-root-port-designated`、`04-states-timers`、`05-pvst-config`、`06-portfast-bpduguard`、`07-bpdufilter-rootguard-loopguard`、`08-rstp-vs-stp`、`09-rapid-pvst-roles-linktypes`、`10-etherchannel` |
| Challenges（6） | `01-root-election`（calc）、`02-port-roles`（calc）、`03-timers-and-states`（scenario）、`04-portfast-bpduguard`（troubleshoot）、`05-etherchannel-mismatch`（troubleshoot）、`06-packet-tracer-stp-etherchannel-lab`（pt-lab） |
| 測驗與 Boss | `quiz.md`（15 題）、`boss.md`（4 關）、`cheatsheet.md` |

## 來源影片

| Day | 影片 | YouTube ID | 長度 |
|---|---|---|---|
| Day 20 | Spanning Tree Protocol (Part 1) | `j-bK-EFt9cY` | 38 分 |
| Day 20 Lab | Analyzing STP | `Ev9gy7B5hx0` | 18 分 |
| Day 21 | Spanning Tree Protocol (Part 2) | `nWpldCc8msY` | 42 分 |
| Day 21 | PortFast (STP Toolkit) | `zqzppl4LOwk` | 17 分 |
| Day 21 | BPDU Guard & BPDU Filter (STP Toolkit) | `jfC_AeJnuhY` | 24 分 |
| Day 21 | Root Guard (STP Toolkit) | `2XE_PgkvSic` | 19 分 |
| Day 21 | Loop Guard (STP Toolkit) | `uJ5_Klha0ig` | 18 分 |
| Day 21 Lab | Configuring STP (PVST+) | `5rpaeJNig2o` | 17 分 |
| Day 22 | Rapid Spanning Tree Protocol | `EpazNsLlPps` | 43 分 |
| Day 22 Lab | Rapid STP | `YG7r4XHy2JU` | 19 分 |
| Day 23 | EtherChannel | `xuo69Joy_Nc` | 41 分 |
| Day 23 Lab | Configuring EtherChannel | `8gKF2fMMjA8` | 25 分 |

## 預估時間與前置

- 原影片合計約 5 小時 21 分（321 分鐘）；含閱讀、Check-in、挑戰（含 Packet Tracer 實作）與 Boss，約 9～13 小時。
- 前置章節：ch01（設備、線材、IOS CLI）、ch02（乙太網路、MAC、交換器 flooding、MAC table）、ch03（路由與 gateway 基本觀念）、ch04（子網計算，PT 實作的 IP 規劃用到 /24）、ch05（VLAN、trunk、native／allowed VLAN；EtherChannel 的 trunk 與成員一致性會用到）。
- 建議安裝 Cisco Packet Tracer，挑戰 06 需要；沒有的話可由 AI 以 cli-sim 方式陪練（XP 減半）。

## 事實查核紀錄

查核方式：本環境**無法直接開啟** cisco.com、rfc-editor.org 與 IEEE 標準原文，外部事實都是用 WebSearch 取得的**搜尋摘要或第二手來源**（Cisco Community、Cisco Press／O'Reilly 目錄與摘錄、NetAcad Packet Tracer 教材轉載、手冊鏡像頁、第三方課程網站）；影片逐字稿不在本環境。所有計算（Bridge ID 比較、root path cost、port role、IP 規劃、計時器時間軸、EtherChannel 配對表）以 `python3 -I` 腳本驗算，腳本未放入專案。各 lesson 與 challenge 的 `## 來源` 列出細節。

| 宣稱 | 依據 |
|---|---|
| CCNA v1.1 考綱：2.4 EtherChannel（LACP）；2.5 Rapid PVST+（2.5.a root port／root bridge／port names、2.5.b port states、2.5.c PortFast、2.5.d root guard／loop guard／BPDU filter／BPDU guard） | 搜尋摘要與官方認證指南（O'Reilly 目錄）的章節標題；官方 Exam Topics 頁面無法直接開啟，開考前請再核對 |
| Ethernet frame 無 TTL、L2 loop 造成 broadcast storm 與 MAC flapping | 標準 Layer 2 概念；MACFLAP log 格式為示意（未取得官方原文） |
| STP 狀態與 Rapid 對照（disabled／blocking／listening → discarding）、proposal／agreement、3 個 hello 失聯判斷、UplinkFast／BackboneFast 等被 RSTP 取代 | Cisco「Understanding Rapid Spanning Tree Protocol (802.1w)」的搜尋摘要 |
| Root 選舉：priority 再 MAC，小者勝；priority 為 4096 的倍數；顯示值 = priority + VLAN ID | 官方認證指南章節、第三方課程摘要；4 bit + 12 bit 欄位分配依 IEEE 802.1t／業界通則，**未取得原文** |
| Root port／designated port 的 tiebreaker 順序（root path cost → 對面 Bridge ID → 對面 Port ID）；cost 在收到 BPDU 的埠加上 | NetworkAcademy、Cisco Community 等的搜尋摘要；lesson 03、05、09 的範例拓樸已用腳本重算，結果一致 |
| Short cost 100／19／4／2；long cost 2,000,000／200,000／20,000／2,000（含 100 Gbps／1 Tbps 的延伸值） | Network Lessons、Cisco Community（次要來源）；10 Gbps = 2 與 long 公式（20 Tbps ÷ 速度）**未見官方原文** |
| 預設 timer：hello 2、forward delay 15、max age 20；30 秒與 50 秒的來源；blocking 收 BPDU 不學 MAC | NetworkAcademy、Cisco Community（社群說明實機不一定等滿 20 秒）；官方／IEEE 原文**未能開啟** |
| 預設 STP 模式依平台而異：2960 為 PVST+、Catalyst 9000 文件提到 rapid-PVST | Catalyst 2960 軟體設定指南鏡像頁、Cisco「Troubleshoot Layer 2 Loops on Catalyst 9000」搜尋摘要 |
| `root primary` = 24576、`root secondary` = 28672、macro 在寫入 priority | Cisco Community、Network Lessons（非官方頁面）；「已有更低 priority 時再低一格」的確切演算法**未在官方頁面逐字查到**（lesson 05 已標註，挑戰與 Boss 只在其他交換器皆為預設時使用 macro） |
| PortFast／BPDU Guard 行為、警告訊息、全域 `portfast default`（access 埠）與 `portfast bpduguard default`（PortFast 埠）的範圍；err-disabled 與 ErrDisable Recovery（預設關閉，啟用後預設 300 秒） | Cisco「Spanning Tree PortFast BPDU Guard Enhancement」與「Errdisable Port State Recovery」的搜尋摘要；300 秒的逐字依據為 Cisco Community 與 4500 參考頁 |
| Root Guard（superior BPDU、root-inconsistent、自動恢復）、Loop Guard（單向鏈路、BPDU 消失、自動恢復、不可用於 PortFast 埠）與兩者互斥 | Cisco 對應文件的搜尋摘要與 Catalyst 設定指南鏡像頁；互相覆蓋或拒絕的行為**未查到官方逐字** |
| Rapid PVST+ 角色（Root／Designated／Alternate／Backup）、link type 由雙工與 PortFast 決定、只有 edge 與 point-to-point 可快速轉換 | Cisco 802.1w 文件搜尋摘要；`P2p Edge`／`Shr Edge` 的顯示字樣為示意 |
| EtherChannel：LACP（IEEE 802.3ad → 802.1AX）與 PAgP（Cisco 專有）、模式配對表（7 格成功）、成員一致性、`show etherchannel summary` 旗標 | Cisco EtherChannel 文件、Catalyst 3850 指令參考、Wikipedia 整理的搜尋摘要；配對表已用腳本逐格比對 |
| Packet Tracer 2960 支援 `spanning-tree mode`、`channel-group` 的各種 mode | Cisco NetAcad 的 Packet Tracer 教學實驗（Configuring Rapid PVST+、Configuring EtherChannel）轉載；其他指令的 PT 支援情況**未實測** |
| 本章所有計算題與 Boss 的 Bridge ID、root path cost、port role、時間軸、IP 規劃 | `python3 -I` 腳本驗算（含用 lesson 03、05、09 的範例拓樸做回歸比對；Po1 cost 敏感度測試；MAC 排列敏感度測試） |

**審稿修正與調整**

- 撰寫 challenge／quiz／boss 時再讀過全部 10 篇 lesson，**沒有發現 lesson 之間或與題目之間的矛盾**；以腳本重算 lesson 03（兩個範例與 check-in）、lesson 05（實驗拓樸）、lesson 09（hub 拓樸）的角色，全部與 lesson 原文一致。
- 對 lesson 做了三處最小修正（只增加 hedge，不改結論）：lesson 02 把 extended system ID 的敘述改為「12 bit 欄位；可用 VLAN 編號為 1–4094」（原文寫 1–4095）；lesson 05 的 `## 來源` 補上 `port-priority` 範圍與單位未取得官方逐字；lesson 08 的 `## 來源` 補上 802.1w／802.1s 併入 802.1D-2004／802.1Q-2003 的說法未取得 IEEE 原文。
- Packet Tracer 實作（challenge 06）刻意選用不依賴 MAC 與 Port-channel cost 的拓樸：SW1 priority 24576、SW2 28672、SW3 預設，已用腳本在多種 Po1 cost（4、9、12、19）與兩組 MAC 排列下驗證 `SW3 Fa0/4` 皆為 Altn。
- 各 challenge、quiz、Boss 中的 `show` 輸出與 syslog，除非 lesson 已標示來源，皆為依 lesson 整理的**示意**，已在內文標註「以實機為準」。

**仍未能驗證的項目**（取自各 lesson `## 來源` 的「未能逐條查證」，正文已標示「以官方文件為準」或「以實機為準」）

1. lesson 01：MACFLAP log 的精確格式；「Cisco 交換器預設啟用 STP」的官方原文；blocking 埠是否送出 BPDU。
2. lesson 02：priority 4 bit + sys-id 12 bit 的位元分配（IEEE 原文）；`show spanning-tree` 輸出逐字排版；IOS 拒絕非 4096 倍數的訊息逐字；各平台預設 STP 模式。
3. lesson 03：short 值中 10 Gbps = 2 的官方原文；long 值公式（20 Tbps ÷ 速度）；`show spanning-tree`／`detail` 逐字排版；2960 的 `128.25` port 編號。
4. lesson 04：hello 2／forward delay 15／max age 20 預設與 802.1D 狀態表的 Cisco／IEEE 原文；blocking 是否送 BPDU；Port ID 欄位位元分配；`show spanning-tree summary` 設定摘要逐字。
5. lesson 05：`root primary` 在已有更低 priority 時的確切演算法；`extend system-id` 的顯示；PT 2960 對每個 STP 指令的支援；`port-priority` 範圍 0–240、16 為單位；實驗拓樸的 MAC 大小順序（課堂給定）。
6. lesson 06：介面層級 PortFast 收到 BPDU 的確切行為；`show spanning-tree interface detail` 與 `show errdisable recovery` 的逐字排版；PT 是否支援 `portfast edge`。
7. lesson 07：全域 BPDU Filter 連線剛啟用時送出的 BPDU 數量；全域 filter 與 BPDU Guard 並用的細節；`guard root`／`guard loop` 互相覆蓋或拒絕的行為；syslog／`show` 輸出逐字格式；`loopguard default` 的適用條件。
8. lesson 08：BPDU protocol version 0／2 與 type 數值；flags 欄位 bit 用法；各速度 cost 表逐格對頁；`pathcost method long` 的預設與平台差異；1 Tbps 以上的 cost；802.1w／802.1s 併入 802.1D-2004／802.1Q-2003。
9. lesson 09：`P2p Edge`／`Shr Edge` 逐字輸出；PT 的 2960 是否顯示 Edge 或支援 `spanning-tree link-type`；hub 介面是否一定協商為半雙工。
10. lesson 10：LACP 16 成員／8 active 的數字；`channel-protocol lacp` 的拒絕行為；Port-channel 的 BW 與 STP cost；PT 對各模式與 Layer 3 EtherChannel 的支援；`show etherchannel summary` 逐字排版。
11. challenge／Boss：PT 對 `spanning-tree bpduguard enable` 的 err-disabled 模擬；`show etherchannel summary` 在 `on`／LACP 混用時各端的確切旗標（challenge 05 分店 D 已標為最不確定的示意）；Po1 的 STP cost（Boss 第 4 關只假設它不高於單一 Gigabit 的 4）。

## 來源

- CCNA 200-301 考綱（v1.0／v1.1 PDF）：https://learningcontent.cisco.com/documents/200-301-CCNA-v1.0.pdf （經 WebSearch 摘要確認，頁面未能直接開啟）
- CCNA v2.0 改版時程：WebSearch 結果中的第二手說法（約 2027 年 2 月），以 Cisco Learning Network 公告為準。
- 其餘來源見各 lesson 與 challenge 的 `## 來源`。
