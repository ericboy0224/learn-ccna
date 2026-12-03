```
╔═ 第 14 章 · 最終 Boss 與模擬考 ═╗
```

# 第 14 章：最終 Boss 與模擬考（Final Boss & Mock Exam）

## 故事開場

封包城的鐘敲了十三下，Rooty 把一疊從沒見過的故障單拍在桌上：「前面十三章是單科考試，這一章是**全校會考**。」Switchy 的筆掉在地上：「叮……VLAN、OSPF、ACL、NAT 全部同時壞？」Rooty 難得點頭：「Hex 就是這樣出手的。先打一場五關的 Boss 戰，再用模擬考確認你真的能去考 CCNA。別怕，每一章你都帶著鑰匙了。」

## 學習目標

學完這章，你能：

1. 在同一張拓樸裡同時排除 VLAN／trunk、STP／EtherChannel、OSPF、DHCP、NAT、ACL 與 Layer 2 security 的故障，並說出診斷順序。
2. 用 VLSM 規劃一份不重疊的 IP 計畫，並驗算 mask、wildcard 與可用主機數。
3. 在 Packet Tracer 從零整合 VLAN + Router-on-a-Stick + OSPF + DHCP + ACL + PAT，並用 show／ping 證明成果。
4. 在限時的英文模擬考中維持答題節奏，並依領域弱點報告回到正確章節補強。
5. 判斷自己是否已準備好報考 CCNA 200-301（以模擬考百分比為參考，不等於官方分數）。

## 對應 CCNA 200-301 考綱條目（v1.1 編號）

本章不新增新知識，而是整合 ch01–ch13 全部考點。考試共六大領域與權重如下：

| 領域（Domain） | 考試權重 | 主要來源章節 | 模擬考抽題數（50 題） |
|---|---|---|---|
| 1.0 Network Fundamentals | 20% | ch01、ch02、ch04、ch08（TCP／UDP、IPv6）、ch12（架構、無線、虛擬化） | 10 |
| 2.0 Network Access | 20% | ch05、ch06、ch12（WLAN、AP） | 10 |
| 3.0 IP Connectivity | 25% | ch03、ch07、ch08（FHRP、IPv6 路由） | 13 |
| 4.0 IP Services | 10% | ch10 | 5 |
| 5.0 Security Fundamentals | 15% | ch09、ch11、ch12（VPN、無線安全）、ch01（裝置存取） | 7 |
| 6.0 Automation and Programmability | 10% | ch13 | 5 |

> 50 題換算：Fundamentals 10、Network Access 10、IP Connectivity 12.5、IP Services 5、Security 7.5、Automation 5。兩個半題進位規則：IP Connectivity 進位為 13、Security 取 7，合計 50。

### 考綱覆蓋對照

| 考綱條目群（v1.1） | 章節 | 本章覆蓋方式 |
|---|---|---|
| 1.1–1.4 網路元件、拓樸架構、介面與線材 | ch01、ch02、ch12 | 題庫 Fundamentals、Boss 關卡 1 |
| 1.5–1.7 TCP／UDP、IPv4 定址與 subnetting、私有位址 | ch04、ch08 | 題庫、Boss 關卡 2、PT Lab |
| 1.8–1.9 IPv6 定址與型態 | ch08 | 題庫、Boss 關卡 2 |
| 1.10–1.13 用戶端 IP 參數、無線原理、虛擬化、switching 概念 | ch02、ch12 | 題庫、Boss 關卡 1、5 |
| 2.1–2.5 VLAN、trunk、CDP／LLDP、EtherChannel、Rapid PVST+ | ch05、ch06 | Boss 關卡 1、PT Lab |
| 2.6–2.9 無線架構、AP 模式、管理存取、WLAN GUI | ch12 | 題庫、Boss 關卡 5 |
| 3.1–3.3 路由表、轉送決策、靜態路由 | ch03、ch07 | Boss 關卡 2、PT Lab |
| 3.4 OSPFv2 | ch07 | Boss 關卡 2、PT Lab |
| 3.5 FHRP | ch08 | 題庫、Boss 關卡 5 |
| 4.1–4.9 NAT、NTP、DHCP／DNS、SNMP、Syslog、QoS、SSH、TFTP／FTP | ch10 | Boss 關卡 3、PT Lab |
| 5.1–5.10 安全概念、ACL、Layer 2 security、AAA、VPN、無線安全 | ch09、ch11、ch12 | Boss 關卡 4、PT Lab |
| 6.1–6.7 自動化、controller、AI／ML、REST、Ansible／Terraform、JSON | ch13 | Boss 關卡 5、題庫 |

> 注意：Cisco 公告 CCNA 200-301 將由 v1.1 改版為 v2.0（v1.1 最後考試日 2027-02-02、v2.0 自 2027-02-03 起，無重疊期；v2.0 領域由六個減為五個、條目縮減，權重與編號會變動）。報考前請以 Cisco Learning Network 公告為準。本章沿用 v1.1 的六大領域與編號。

## 章節內容

| 類型 | 檔案 |
|---|---|
| Boss（5 關） | `boss.md`：整合 ch01–ch13 的最終戰役 |
| Challenge（1） | `challenges/01-pt-final-lab.md`（pt-lab） |
| 模擬考題庫 | `exam-a.md`、`exam-b.md`（各 55 題，合計 110 題） |
| 速查 | `cheatsheet.md`：全課程一頁總表，連回各章速查表 |

## 模擬考怎麼玩

玩家說「模擬考」即啟動。AI 依下列規則進行（題庫與解答為 AI-ONLY，不主動公開）：

1. **抽題**：從 `exam-a.md` 與 `exam-b.md` 合併後依權重抽 **50 題**：Fundamentals 10、Network Access 10、IP Connectivity 13、IP Services 5、Security 7、Automation 5。兩個題庫在每個領域盡量各取一半，不重複；題號順序依領域打散，模擬真實考試的混合出題。
2. **題型**：題幹、選項、CLI 輸出為英文；「Choose two.」題全對才算對。同一場不重複出題；重考時優先抽上次答錯與沒抽過的題。
3. **作答方式**：一次出一題，玩家答完才出下一題；答題當下不給解析，不給提示（考試模式）。玩家可說「標記」稍後回頭檢查，全部作答完再統一公布。
4. **計時與節奏**：真實 CCNA 為 120 分鐘，實際題數會變動。本遊戲 50 題縮小版**預設 90 分鐘**（與 `engine/validation.md`、題庫 `time_limit_min: 90` 一致）；想貼近真考節奏（約每題 70 秒）可自選 **60 分鐘**。節奏建議：
   - 第一輪：每題最多 75 秒，卡住就標記跳過；CLI 輸出題先看 `show` 指令與最關鍵的一行再讀選項。
   - 第二輪：回頭處理標記題，保留最後 5 分鐘檢查「Choose two.」題是否選滿兩個。
   - 真考的 simlet／拖曳等互動題型佔時間較多，真考時要多留緩衝。
   - 玩家若主動要求限時，AI 以對話時間差為準提醒（AI 沒有精確計時器，只能約略估計，這是限制）。
5. **評分與通過指引**：以百分比計。遊戲內判定 **≥ 82% 為「可以去考了」**，70–81% 為「再補強後重考」，< 70% 為「回到弱點章節」。Cisco 正式分數為 300–1000 分制，**約 825/1000 為常被引用的通過分數，但 Cisco 不公開、會隨題庫版本調整（varies，check Cisco）**，所以本遊戲的百分比只是準備度參考，不能直接換算。

## 領域弱點報告規則

考完後 AI 產出一張報告：每個領域的答對題數與百分比、答錯題的 `topic tag`、建議回頭的章節，並把弱項寫入 `weak_topics`。

| 領域 | 弱點門檻 | 回頭複習章節（依 tag 對應） |
|---|---|---|
| Fundamentals | 該領域 < 70% | ch01（元件、cable、OSI／TCP-IP）、ch02（Ethernet、MAC table）、ch04（subnetting）、ch08（TCP／UDP、IPv6）、ch12（架構、無線、虛擬化） |
| Network Access | 該領域 < 70% | ch05（VLAN、trunk、CDP／LLDP）、ch06（STP、RSTP、EtherChannel）、ch12（WLC、AP 模式） |
| IP Connectivity | 該領域 < 70% | ch03（路由表、靜態路由）、ch07（OSPF、AD、floating static）、ch08（HSRP、IPv6 路由） |
| IP Services | 該領域 < 70% | ch10（NAT、DHCP、DNS、NTP、SNMP、Syslog、SSH、QoS、TFTP） |
| Security | 該領域 < 70% | ch09（ACL）、ch11（port security、DHCP snooping、DAI、AAA）、ch12（VPN、WPA） |
| Automation | 該領域 < 70% | ch13（planes、SDN、REST、JSON、Ansible／Terraform） |

補充規則：

- 同一個 tag 錯 2 題以上，即使領域總分及格也列為「單點弱項」，並指到該章 lesson。
- 任一領域 < 50%：先回頭重做該章 quiz 與 Boss，再重考；不要直接重抽模擬考。
- IP Connectivity 權重最高（25%），因此該領域 < 70% 時優先處理。
- 全部領域 ≥ 70% 且總分 ≥ 82%：恭喜，建議預約考試，並在考前一週只看各章 `cheatsheet.md`。

## 通關判定

- Boss：5 關全部達成才算通關；失敗可重試，重試前先回顧弱點。
- PT Lab：玩家貼回指定 `show` 與 `ping` 輸出，逐項比對關鍵行。
- 模擬考：見上方評分；沒有 Packet Tracer 時，PT Lab 改由 AI 扮演設備做 `cli-sim`（XP 減半）。

## 來源教材

本章為整合章，不新增主題，內容整合 ch01–ch13（見 `content/CHAPTER-MAP.md`）。

## 預估時間與前置

- Boss 約 1.5～2.5 小時；PT Lab 約 1～2 小時；模擬考一場約 90 分鐘（或自選 60 分鐘）加報告 20 分鐘；建議留足時間做至少 2 場模擬考。
- **前置章節：ch01–ch13 全部**。建議安裝 Cisco Packet Tracer 8.0 以上。

## 事實查核紀錄

本章為整合章，不引入新技術概念。本輪（第二次，獨立複查）查核結果：

| 項目 | 依據 | 狀態 |
|---|---|---|
| 六大領域權重 20／20／25／10／15／10 | `content/CHAPTER-MAP.md` 與 Cisco 考綱（v1.1） | 沿用既有章節查核結果 |
| 抽題 50 題的進位（10＋10＋13＋5＋7＋5） | 純算術（12.5、7.5），`python3 -I` 驗算合計 50 | 已驗算 |
| 真考 120 分鐘（v1.1 與 v2.0 皆同）、v1.1 最後考試日 2027-02-02、v2.0 自 2027-02-03 起、v2.0 領域減為五個 | Cisco Learning Network 考綱頁（搜尋結果引述） | 已查證 |
| 約 825／1000 通過分數 | 常見二手說法；Cisco 不公開、會變動 | 標示 varies，check Cisco，未驗證 |
| 模擬考時間與通過線 | `engine/validation.md`：90 分鐘、約 50 題、≥ 82% | 本檔已改為預設 90 分鐘（可自選 60），與之一致 |
| `boss.md`、PT Lab 的 IP 計畫（VLSM、mask、wildcard、DHCP 可發數 116／52／57、EUI-64、solicited-node） | `python3 -I`（`ipaddress`）重新驗算，無重疊、位址皆在範圍內 | 已驗算（腳本在暫存區，未放入專案） |
| Port security 三種 violation mode（protect 不記 log、不加計數） | Cisco Catalyst port security 設定指南 | 已查證 |
| PAgP／LACP 不互通；`SD`＋`(I)` 為協定不合的典型徵兆 | Cisco EtherChannel 設定指南與教學文章 | 已查證 |
| CAPWAP UDP 5246／5247 | RFC 5415 | 已查證 |
| IPv6 縮寫：`::` 不縮單一 0 欄位（RFC 5952 建議，與 IOS／考試的最短形式不同） | RFC 5952 | 已查證，答案兩種寫法都接受 |
| OSPF default 為 `O*E2 [110/1]`；PT 不支援 `default-information originate always` | 教學文章與社群，非 Cisco 官方頁 | 部分查證 |
| IOS 輸出與 PT 指令支援 | 依既有知識與前面章節 PT Lab 的做法；**未在實機或 Packet Tracer 執行** | 未能驗證 |
| 題庫 `exam-a.md`、`exam-b.md` 的事實 | 另行查核，本輪未編輯 | 不在本次範圍 |

本輪修正：boss 4-4 提示符（hostname 尚為 Switch）、2-3 路由表 subnet 數量與列出行數不符、3-2 exhibit 的 section regex 會多帶出 G0/1 卻未顯示、1-4 root port 比較說明、2-4 IPv6 寫法說明、PT Lab 的 OSPF neighbor 狀態（Ethernet 預設為 `FULL/DR`）、README 計時與 `engine/validation.md` 的差異、移除 YouTube 字樣。

## 來源

- Cisco Learning Network, CCNA 200-301 Exam Topics（v1.1／v2.0 日期、120 分鐘）：https://learningnetwork.cisco.com/s/ccna-exam-topics
- Cisco, Catalyst 2960-L Port Security：https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst2960l/software/15-2_7_e/configuration_guide/sec/b_1527e_security_2960l_cg/port_security.html
- Cisco, EtherChannels（Catalyst 6500 15.4SY）：https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst6500/ios/15-4SY/config_guide/sup6T/15_3_sy_swcg_6T/etherchannel.pdf
- IETF RFC 5415（CAPWAP）：https://www.rfc-editor.org/rfc/rfc5415 ；RFC 5952（IPv6 文字表示法）：https://www.rfc-editor.org/rfc/rfc5952
- 各章 README「事實查核紀錄」與 `## 來源`；`boss.md`、`cheatsheet.md`、PT Lab 各有自己的 `## 來源`／查核段。
