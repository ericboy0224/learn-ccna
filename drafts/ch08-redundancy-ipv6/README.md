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

## 前置章節

- **ch02 乙太街**：MAC 位址、ARP 與二進位基礎。
- **ch03 路由十字路口**：IPv4 靜態路由與預設路由概念。
- **ch04 子網道場**：遮罩與前綴思維。

## 事實查核紀錄

**獨立查核日期**：2026-12-04（以 WebSearch 對照 Cisco 官方文件、IETF RFC、IANA 註冊表與 CCNA 200-301 v1.1 考綱，並以 `python3 -I` 腳本驗算所有 IPv6 縮寫／展開／前綴、Modified EUI-64、Solicited-Node Multicast、HSRP/VRRP 虛擬 MAC 十六進位與 40-byte 標頭長度）。

### 查核發現並修正之事實錯誤與精準度強化（共 6 處實質修正）

| # | 位置 | 原草稿問題 | 修正後內容與依據 |
|---|---|---|---|
| 1 | `lessons/14-ipv6-static-routes.md` | 誤稱 `show ipv6 route` 裡的 `L FF00::/8 [0/0] via Null0, receive` 是「把 multicast 範圍丟棄」 | 經 `site:cisco.com` 確認修正：`via Null0, receive` 的 **`receive`** 代表路由器交由本機控制平面接收並處理群播流量（例如 NDP 訊息），**並非丟棄** |
| 2 | `lessons/01-fhrp-concept.md` 與 `02-hsrp-vrrp-glbp.md` | `l01` 籠統宣稱 FHRP 預設不搶佔（未區分 VRRP 預設啟用搶佔）；`l02` 缺三協定群組範圍且 GLBP MAC 僅列 `0007.b400.XXYY` | 修正區分 **HSRP 預設不搶佔** vs **VRRP 預設啟用搶佔（RFC 5798 / RFC 9568）**；補齊群組範圍（HSRPv1 `0–255`、HSRPv2 `0–4095`、VRRP VRID **`1–255`**、GLBP `0–1023`）與 GLBP MAC 擴充格式 `0007.b4xx.xxyy` |
| 3 | `lessons/04-tcp.md` | 僅以簡化範例說「收到 Seq=27 → 回 Ack=28」，未說明真實 TCP 序號以資料位元組（octets）計數 | 依 RFC 9293 補充：SYN/FIN 各消耗 1 個序號，真實資料傳輸按 **payload 位元組數** 遞增（例如 `Seq=100` 帶 1460 bytes → `Ack=1560`），避免與 Wireshark 實務矛盾 |
| 4 | `lessons/13-ndp-slaac-dad.md` | DAD 說明漏掉送出 NS 時的來源位址為未指定位址 `::` | 依 RFC 4862 補上：DAD 階段位址處於 tentative 狀態，NS 的來源位址為 **`::`**（目的為自己的 solicited-node multicast） |
| 5 | `lessons/03`、`05`、`06`、`09`、`10`、`11`、`12` | 殘留「逐字稿」、「影片說」、「Boson 題型」、「未另行查官方頁面」及重複行（`l03` 行 40/45 重複說明 group 0） | 全面清理並以 RFC / IANA / Cisco 官方來源替換 |
| 6 | 全章補齊規格 | 14 課 Check-in 均為中文、部分課缺 `## 來源`、5 個挑戰缺英文任務/驗收句，整章缺 `README.md`、`pt-lab`、`quiz.md`、`boss.md`、`cheatsheet.md` | 依 `engine/content-spec.md` 全數補齊 |

### 核心查核通過項目（官方文件／標準對照）

| # | 主題 | 驗證結果與依據 |
|---|---|---|
| 1 | FHRP（HSRPv1 `224.0.0.2` / `0000.0c07.acXX`、HSRPv2 `224.0.0.102` / `0000.0c9f.fXXX`、VRRP `224.0.0.18` / `0000.5e00.01XX`、GLBP `224.0.0.102` / `0007.b400.XXYY`、Hello 3s / Hold 10s、Priority 預設 100） | 相符（Cisco IOS XE FHRP Guides、RFC 9568） |
| 2 | TCP / UDP 與 Port（RFC 9293、RFC 768、RFC 6335 / IANA Well-known `0–1023` / Registered `1024–49151` / Ephemeral `49152–65535`） | 相符 |
| 3 | IPv6 定址、RFC 5952 縮寫、Modified EUI-64（`FFFE` + U/L bit 反轉）、ULA（RFC 4193 `FC00::/7` / `FD00::/8`）、Multicast（`FF02::1/2/5/6/9/A`）與 40-byte 固定標頭（RFC 8200） | 相符（RFC 4291 / 4193 / 5952 / 8200、IANA IPv6 Multicast Registry） |
| 4 | NDP / SLAAC / DAD（RS 133 / RA 134 / NS 135 / NA 136、Solicited-Node `FF02::1:FFXX:XXXX`、M/O flags）與 IPv6 靜態／浮動路由 | 相符（RFC 4861 / 4862、Cisco IPv6 Configuration Guides） |
| 5 | Packet Tracer 2911 支援：`standby version 2`、`ipv6 unicast-routing`、`ipv6 address ... eui-64`、`ipv6 route` | 經 WebSearch 確認支援 |

### 未能直接驗證之項目（誠實註記）

- **官方網頁原文抓取限制**：本環境僅能透過 WebSearch 摘要查核 Cisco 官方文件、RFC 與 IANA 規範，無法直接以瀏覽器開啟逐行核對。
- **未於實機 IOS 或 Packet Tracer GUI 實際執行**：所有 `show standby brief`、`show ipv6 interface brief`、`show ipv6 neighbors`、`show ipv6 route` 輸出與 `challenges/06` Packet Tracer Lab 均依 Cisco IOS 15.x / Packet Tracer 2911 已知格式設計，未在實機或 Packet Tracer 視窗現場執行驗證。
- **所有數值驗算**：IPv6 縮寫／展開、`/32`–`/93` 前綴計算、Modified EUI-64（含 `XOR 0x02`）、Solicited-Node Multicast、HSRP/VRRP 虛擬 MAC 十六進位、IPv6 40-byte 標頭位元加總與 `challenges/06` 雙協定 IP 規劃皆已以 `python3 -I` 驗算無誤。
