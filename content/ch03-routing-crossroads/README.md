```
╔═ 第 3 章 · 路由十字路口 ═╗
```

# 第 3 章：路由十字路口（Routing Crossroads）

## 故事開場

乙太街的信都送得出去了，但一出街口就是十字路口：封包東張西望，不知道下一步往哪走。Rooty 站在路口，手裡只有一本破破爛爛的「路線指南」。「路徑，永遠要先問下一跳在哪。」叮！Switchy 舉手：「今天我們學怎麼寫路線指南、怎麼讀它，還要跟著一個封包跑完全程！」

## 學習目標

學完這章，你能：

1. 說出 routing table 的來源（connected、local、static、dynamic），並解讀 `show ip route` 的每一欄。
2. 用 longest prefix match → AD → metric 的順序判斷路由器會選哪一條路由。
3. 設定 static route（next-hop、exit-interface、fully specified）、host route、default route 與 floating static route，並確認雙向可達。
4. 說出預設 AD 值（connected 0、static 1、EIGRP 90、OSPF 110、RIP 120 等）並解釋 AD 與 metric 的差別。
5. 描述封包從來源到目的的每一跳：L3 位址不變、L2 位址每跳重寫，以及 ARP 與 TTL 的角色。
6. 從 `show ip route`、`show ip interface brief`、`show ip arp` 診斷 static route 的常見錯誤。

## 對應 CCNA 200-301 考綱（v1.1 編號）

- 3.1 Interpret the components of a routing table（routing protocol code、prefix、network mask、next hop、AD、metric、gateway of last resort）
- 3.2 Determine how a router makes a forwarding decision by default（longest prefix match、administrative distance、routing protocol metric）
- 3.3 Configure and verify IPv4 and IPv6 static routing（default route、network route、host route、floating static；本章只涵蓋 IPv4）

> 注意：Cisco 公告 CCNA 200-301 將由 v1.1 改版為 v2.0（網路搜尋顯示預計 2027 年 2 月生效，確切日期請以 Cisco Learning Network 公告為準），條目編號與措辭可能改變；本章概念不受影響。

## 章節內容

| 類型 | 檔案 |
|---|---|
| Lessons（4） | `01-routing-basics`、`02-static-routes`、`03-default-route-ad`、`04-life-of-a-packet` |
| Challenges（6） | `01-first-static-routes`（cli-sim）、`02-fix-the-crossroads`（troubleshoot）、`03-longest-prefix-duel`（calc）、`04-half-open-crossroads`（troubleshoot）、`05-packet-relay-race`（scenario）、`06-static-default-floating-lab`（pt-lab，XP 40） |
| 測驗與 Boss | `quiz.md`（15 題）、`boss.md`（4 關）、`cheatsheet.md` |

## 來源影片

| Day | 影片 | YouTube ID |
|---|---|---|
| Day 11 | Routing Fundamentals | `aHwAm8GYbn8` |
| Day 11 | Static Routing | `YCv4-_sMvYE` |
| Day 11 Lab 1 | Configuring Static Routes | `XHxOtIav2k8` |
| Day 11 Lab 2 | Troubleshooting Static Routes | `3z8YGEVFTiA` |
| Day 12 | The Life of a Packet | `4YrYV2io3as` |
| Day 12 Lab | Life of a Packet | `bfsEqDeHbpI` |

## 預估時間與前置

- 原影片約 2 小時 4 分；含閱讀、Check-in、挑戰與 Boss，約 5～7 小時。
- 前置章節：ch02（MAC、ARP、IPv4 位址、介面設定）。

## 事實查核紀錄

查核方式：本次環境無法直接開啟 cisco.com／rfc-editor.org，改以 web search 對照官方文件摘要與標準；無法找到依據的宣稱已刪除或改成保守說法。**外部**＝web search 查得。

| # | 宣稱 | 結果 |
|---|---|---|
| 1 | 設定 IP 並啟用介面後自動出現 C（網路）與 L（/32）路由；介面 down 時兩者消失 | 通過（Cisco IOS 15.x／IOS XE `show ip route` 行為） |
| 2 | `show ip route` Codes 圖例與 `is variably subnetted` 標題行格式 | 通過；標題行已補在 quiz Q5（原稿漏掉，實機有） |
| 3 | 路由器無符合路由時 drop，不 flood | 通過 |
| 4 | 選路順序：longest prefix → AD → metric；AD 只在前綴相同時比 | 通過（**外部**：Cisco *Understand Administrative Distance*） |
| 5 | 預設 AD：connected 0、static 1、eBGP 20、EIGRP 90、OSPF 110、IS-IS 115、RIP 120、EIGRP external 170、iBGP 200；255 不安裝；AD 只在本機有意義 | 通過（**外部**，同上） |
| 6 | Static route 預設 AD 1；顯示 `[1/0]` | 通過 |
| 7 | `ip route` 要寫點分十進位遮罩；三種寫法；只指定出口介面時顯示 `is directly connected` 但代碼仍為 S | 通過 |
| 8 | Next hop 不在直連網段時 static route 不會進 routing table | 通過 |
| 9 | 兩條前綴與 AD 都相同的 static 會一起進表並負載平衡；`show ip route` 顯示第二行 `[1/0] via ...` | 通過 |
| 10 | 非 /24 的 static 顯示在 `192.168.3.0/25 is subnetted, 1 subnets` 標題下，只顯示網路位址 | 通過（Classful 網路內單一遮罩時的 IOS 顯示行為） |
| 11 | ARP request broadcast／reply unicast；ARP 問的是「下一跳」的 MAC | 通過（RFC 826） |
| 12 | IOS 預設 ARP timeout 14400 秒（4 小時） | 新增（**外部**：Cisco IP Addressing: ARP Configuration Guide） |
| 13 | TTL：Linux 64／Windows 128／Cisco 255，每過一台 router 減 1；範例 64−3＝61、128−3＝125 | 通過；`python3 -I` 驗算；TTL expired 迴圈模擬確認 R2 丟棄 |
| 14 | 「`show ip route <network>` 查不到時顯示 `% Network not in table`」 | 通過 |
| 15 | **修正**：lesson 01 的考綱標示 `3.3.a` 屬 default route，與本課內容不符 → 改為 3.1／3.2／3.2.a | 已修 |
| 16 | **修正**：lesson 04 `show interface g0/0` 的範例與同課的 `show ip arp` MAC 不一致（`0000.01aa.aaaa`）→ 改為 `0000.0000.aaaa` 並改用 g0/2；`Hardware is Gigabit Ethernet` 改為 `CN Gigabit Ethernet` | 已修 |
| 17 | **修正**：quiz Q5 的 `show ip route static` 缺 `is variably subnetted` 標題行 | 已修 |
| 18 | **刪除**：Packet Tracer 專屬警告／顯示行為（point-to-point 警告、up/down 顯示）無法由官方文件驗證 → 刪除或改為「以實際設備為準」 | 已修 |
| 19 | **刪除**：lesson 03 以「Day 24 逐字稿」為 AD 255 的依據 → 改引 Cisco 文件 | 已修 |
| 20 | 所有 LPM、C／L 計算、B 型／C 型範例表（challenge 03）、boss 關卡 1 | `python3 -I` + `ipaddress` 驗算通過 |
| 21 | 考綱條目編號 3.1／3.2／3.3 | 依 v1.1 考綱；官方頁面無法直接開啟，編號為搜尋摘要與既有知識，請以官方 PDF 為準 |
| 22 | **回補（英文考試模式＋Packet Tracer Lab）**：4 個 lesson 的 Check-in 改為英文題目與選項；5 個 challenge 的任務／驗收改為英文關鍵字並補 `English task:`；新增 `06-static-default-floating-lab`（pt-lab）。**修正**：lesson 02 Check-in Q2 原寫「PC1 能 ping 到 PC4，但 PC4 ping 不到 PC1」，ping 成功本身需要回程路由，題幹自相矛盾 → 改為「echo request 抵達 PC4 但 reply 沒回到 PC1」（答案仍是回程路由缺失）。Floating static（AD 大於主路由才安裝、AD 255 不安裝）來自 **外部**：Cisco *Floating Static Route* 技術文件；IP 規劃以 `python3 -I`＋`ipaddress` 驗算（無重疊、host 位址皆有效）；Packet Tracer 輸出行序與時間欄位以實機為準 | 已修 |

**審稿備註**

- Windows 與 Linux 的 ping 輸出格式不同，教材兩種都用並標註作業系統。
- 比喻（警衛／指路員、快遞貨運單、服務台）都已加註「比喻在此為止」。
- 本章不教 OSPF／EIGRP／RIP 的設定，AD 表只要求背誦。
