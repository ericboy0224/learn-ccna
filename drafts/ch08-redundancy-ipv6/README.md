# 第 8 章 · 備援與 IPv6 新城（FHRP · TCP/UDP · IPv6）

```
╔═ 第 8 章 · 備援與 IPv6 新城 ═╗
   HSRP / VRRP / GLBP · TCP / UDP & Ports · IPv6 定址 / EUI-64 / NDP / SLAAC / 靜態路由
```

## 故事開場

叮！封包城的商業區因為唯一閘道斷電而停擺，同時地政局發出警報：「IPv4 地址快見底了！」Rooty 遞給你三張通行證：「這一章要學會三件事：用 **FHRP** 幫閘道準備替身、搞懂傳輸層 **TCP/UDP 與 Port 號**，然後帶著全城正式踏進 **IPv6 新城**。」

Switchy 眨眼：「叮！別怕 128 bit 的冒號和十六進位，跟我練完口訣，縮寫、EUI-64 和 NDP 都能秒解！」

## 學習目標

學完這一章，你能夠：

1. 說明 **FHRP** 的運作機制（VIP、Virtual MAC、gratuitous ARP），比較 **HSRP（v1/v2）、VRRP、GLBP** 的角色、multicast 位址、虛擬 MAC 與搶佔預設值，並設定驗證 HSRP。
2. 比較 **TCP**（三向交握、位元組序號與前向確認、Window Size 流量控制、重傳、四次揮手）與 **UDP**（無連線、低延遲），並熟背常見應用層 **Port 號**與 IANA 三大範圍。
3. 熟練 **IPv6** 十六進位換算、**RFC 5952** 縮寫與展開、網路前綴計算，以及 **Modified EUI-64** 介面 ID 推算。
4. 辨識 IPv6 位址類型（**Global Unicast**、**Unique Local**、**Link-Local**、**Multicast** 與 Scope、**Anycast**、`::`、`::1`）與 40-byte 固定標頭結構。
5. 說明 **NDP**（NS/NA、RS/RA、Solicited-Node Multicast）、**SLAAC**、**DAD** 與 DHCPv6 M/O 旗標，並設定與驗證 **IPv6 靜態與浮動備援路由**。

## 對應 CCNA 200-301 v1.1 考綱

> **考綱版本說明**：本章對齊現行 **CCNA 200-301 v1.1** 編號；Cisco 已公告 CCNA 200-301 **v2.0** 預計於 **2027 年 2 月**上線，考試前請至 Cisco 官方確認最新考綱變動。

| 考綱 | 內容 | 對應 lesson |
|---|---|---|
| 1.5 | Compare TCP to UDP | 04–05 |
| 1.8 | Configure and verify IPv6 addressing and prefix | 06–09, 12–13 |
| 1.9 | Describe IPv6 address types (Unicast, Anycast, Multicast, Modified EUI 64) | 09–11, 13 |
| 3.3 | Configure and verify IPv4 and IPv6 static routing | 14 |
| 3.5 | Describe the purpose, functions, and concepts of first hop redundancy protocols | 01–03 |

## 內容地圖

| 類型 | 檔案 |
|---|---|
| 教學 | `lessons/` 01 到 14（每課含英文 Check-in、Exam Keywords、官方來源） |
| 挑戰 | `challenges/01-hsrp-failover`（cli-sim）、`02-tcp-udp-matching`（matching）、`03-ipv6-abbrev-prefix`（calc）、`04-eui64-solicited-node`（calc）、`05-ipv6-static-slaac-backup`（cli-sim）、`06-packet-tracer-hsrp-ipv6-lab`（**pt-lab**，40 XP） |
| 測驗 | `quiz.md`（15 題，全英文題幹選項＋繁中解析與中文大意） |
| Boss | `boss.md`（4 關 6 小題連續情境） |
| 速查 | `cheatsheet.md` |

## 預估時間

- 只看教材（14 課 + 測驗）：約 3.5–4.5 小時
- 加上六個挑戰（含 Packet Tracer 實作）與 Boss：約 7–9 小時

## 來源影片

見 `content/CHAPTER-MAP.md` 的 ch08：Day 29（`43WnpwQMolo`、`uho5Z2nFhb8`）、Day 30（`LIEACBqlntY`、`pJKFahkqMU8`）、Day 31（`ZNuXyOXae5U`、`BdsIahtrWIA`）、Day 32（`BrTMMOXFhDU`、`Zfhpd7dl6QI`）、Day 33（`rwkHfsWQwy8`、`WSBEVFANMmc`）。內容為改寫與再創作，外部補充事實見各檔 `## 來源`。

## 前置章節

- **ch02 乙太街**：MAC 位址、ARP 與二進位基礎。
- **ch03 路由十字路口**：IPv4 靜態路由與預設路由概念。
- **ch04 子網道場**：遮罩與前綴思維。
- **ch07 動態路由**：AD、OSPF／EIGRP 名詞（lesson 14 的浮動靜態路由與 lesson 11 的 multicast 對照會提到）。

## 事實查核紀錄

**獨立查核日期**：2026-12-03。方法：以 WebSearch 對照 Cisco 官方文件、IETF RFC、IANA、Cisco Learning Network；所有計算以 `python3 -I`（`ipaddress` 模組）重新驗算。本環境無法直接開啟 cisco.com／rfc-editor.org 全文，只能讀搜尋摘要。

### 已修正的錯誤（共 11 處）

| # | 位置 | 問題 | 修正 |
|---|---|---|---|
| 1 | l14、quiz Q14、cheatsheet | 斷言 `L FF00::/8 via Null0, receive` 「代表交由控制平面處理 NDP、並非丟棄」，查不到官方依據（社群文章甚至把它描述為 multicast 的 Null0 捕捉路由） | 刪除該斷言，改為「IOS 內建項目、語意依平台而異、考綱不要求」；Q14 換成可驗證的 `L /128 receive` 路由代碼判讀題 |
| 2 | l06 | 「LACNIC 2020 年 8 月完成最後一批配發、五大 RIR 均已枯竭」；AFRINIC 仍在 soft-landing 階段，且 LACNIC 細節查不到 | 改為僅保留 ARIN 2015 年 9 月，AFRINIC 註明尚非完全枯竭 |
| 3 | l02、cheatsheet | GLBP 預設搶佔寫「關閉」過於籠統 | 改為「AVG 預設關閉、AVF 預設啟用」（Cisco GLBP 文件）；group 數補「最多 1024 個」 |
| 4 | l03、c01、boss | 稱 HSRP v1/v2 不一致會出現 `%IP-4-DUPADDR` 之類訊息，無依據 | 改為可驗證的現象：兩台都顯示 Active、v2 封包被 v1 忽略 |
| 5 | l04 | 「視窗遇丟包就縮小」把流量控制與壅塞控制混為一談 | 區分 Window Size（流量控制）與 congestion control |
| 6 | l11 | `show ipv6 interface` 範例少了 anycast 位址對應的 solicited-node 群組 `FF02::1:FF00:99` | 補上並說明共用規則 |
| 7 | l12 | Q2 解析語句亂碼（「不可省略前導零失敗」） | 重寫 |
| 8 | l14 | 「實作觀察」段落介面名稱（g0/1 vs g0/0）與設定不一致，且 traceroute 敘述含糊 | 重寫並與指令一致；directly attached 於 Ethernet 補上原因（無 proxy-ND） |
| 9 | c04 | L2 提示「第 7 bit 加 2」錯：2→0，加 2 會變 4 | 改為 XOR 2 並附對照 |
| 10 | c05 | 故障表兩列文字不通順／推測性描述 | 重寫；補 PT 2911 序列埠需 HWIC-2T |
| 11 | c06（pt-lab） | 違反規格：步驟直接貼完整指令、缺 `## 目標`、AI-ONLY 無完整設定與預期輸出；IPv6 浮動備援經 R2 時 R2 在 LAN 上沒有 IPv6 位址，路徑實際不通；線材種類錯（路由器對路由器應為交叉線） | 全面重寫：步驟只給目標、R2 補 `2001:db8:1::2/64` 與 IPv6 路由、AI-ONLY 補完整設定／預期輸出／常見錯誤與 PT 版本備案 |

另：quiz 補 `[topic] [難度]` 標籤與 `## 來源`；boss、cheatsheet 補 `## 來源`；README 補來源影片；l08、l11 去除「下一天／Day 33」等影片導向措辭；原 README 的查核日期（2026-12-04）與部分「經 site:cisco.com 確認」等未實際執行的說法已刪除。

### 已查證（來源）

- HSRP：v1 `224.0.0.2` / `0000.0c07.acXX` / group 0–255；v2 `224.0.0.102` / `0000.0c9f.fXXX` / group 0–4095；v1 為預設；v1 與 v2 不相容、切換版本會重新初始化 group（Cisco HSRP 設定指南）。
- GLBP：`224.0.0.102`（UDP 3222）、MAC `0007.b400.XXYY`、最多 4 個 AVF、AVG 搶佔預設關閉、AVF 搶佔預設啟用（Cisco GLBP 文件與社群指南）。
- CCNA v1.1 最後測驗日 2027-02-02、v2.0 首日 2027-02-03（多個訓練業者引述，Cisco 官方公告頁未能直接開啟）。
- Packet Tracer 7.2.1 以上支援 `standby version <1-2>`、`preempt`（第三方教學，非 Cisco 官方）。
- IPv6 靜態路由：僅寫 Ethernet exit interface 不可靠（無 proxy ND）；link-local next hop 必須指定介面（Cisco／課程教材）。
- ICMPv6 type 133–136（RFC 4861）；DAD 的 NS 以 `::` 為來源（二手說明，RFC 4862 原文未直接開啟）。
- Cisco 路由器預設 M=0、O=0；`ipv6 nd other-config-flag` 設 O 旗標（Cisco 故障排除文件）。
- 全部計算已驗算：縮寫／展開 15 例、prefix 9 例（含 `/52`、`/56`、`/60`、`/50`、`/93`）、EUI-64 與 link-local 與 solicited-node 9 例、quiz Q7／Q8／Q9／Q13、boss Stage 3、HSRP group 10 / 15 / 200 的 hex（`00a`、`00f`、`c8`）、IPv6 header 320 bit = 40 bytes、`2^96`、pt-lab IP 規劃（`/30` 內主機位址、位址皆在各自網段）。

### 仍未能直接驗證（誠實註記）

- VRRP `224.0.0.18`／`0000.5e00.01XX`／VRID 1–255／預設搶佔：搜尋未回傳 RFC 9568 條文，僅憑既有知識與 RFC 簡介頁，建議人工對照 RFC 9568 §5。
- GLBP group 範圍 `0–1023`：僅確認「最多 1024 個 group」。
- HSRP 預設 timers（Hello 3 s／Hold 10 s）、HSRP 預設 priority 100、新 Active 發 gratuitous ARP：屬廣為人知的 Cisco 預設，但本次搜尋未取得摘要原文。
- RFC 4862 DAD 細節、RFC 4193 ULA（`FC00::/7`、40-bit 隨機 Global ID）、RFC 5952 規則、RFC 8200（40 bytes、無 checksum、僅來源分段）、IANA port 分區：憑標準知識，未逐條對照原文。
- ARIN 2015-09 池耗盡、DNS 512 bytes（RFC 1035）：憑公開知識。
- 所有 `show` 輸出格式（`show standby brief`、`show ipv6 interface brief`、`show ipv6 neighbors`、`show ipv6 route`）、`%IPV6_ND-4-DUPLICATE` 訊息皆依 IOS 15.x 已知格式撰寫，未在實機或 Packet Tracer 執行；`challenges/06` 的 pt-lab 亦未實際在 PT 中跑過。
- l08 Q3 的假設（未開 `ipv6 unicast-routing` 時 PC 仍能 ping 通路由器另一個介面位址）未實測。
