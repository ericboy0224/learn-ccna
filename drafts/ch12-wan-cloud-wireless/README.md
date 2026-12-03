```
╔═ 第 12 章 · 城際與雲端 ═╗
```

# 第 12 章：城際與雲端（WAN、Cloud 與 Wireless）

## 故事開場

封包城要在隔壁城市開分公司，老闆一口氣丟來三個要求：「兩地要連起來、伺服器要上雲、辦公室不拉線了全用 Wi-Fi。」Switchy：「叮！我只會插線，不會插空氣……」Rooty 把規劃圖攤開：「路徑，永遠要先問下一跳在哪；今天這一跳，可能在 ISP、在雲端，也可能在空氣裡。」遠處，Hex 已經在咖啡廳架好了一台同名的假 AP。

## 學習目標

學完這章，你能：

1. 說出 two-tier（collapsed core）、three-tier、spine-leaf 的差別，指出 L2/L3 分界與各層職責，並解釋為何 STP Root 要和 HSRP Active 對齊。
2. 比較 WAN 選項（leased line、MPLS、Internet）與 ISP 接法（single / dual / multihomed），並分辨 site-to-site（IPsec）、remote-access（TLS）VPN 與 GRE、DMVPN 的角色。
3. 解釋 virtualization：Type 1 / Type 2 hypervisor、container 與 VM 的差別、VRF 的用途；並用 NIST SP 800-145 的五特性、三服務、四部署描述 cloud。
4. 說明 RF 基礎、2.4 GHz 的 1-6-11、SSID / BSSID / BSS / ESS，以及 Autonomous、Cloud-based、Lightweight（WLC + CAPWAP）三種 AP 架構與 AP 模式。
5. 比較無線認證與加密（Open、WEP、802.1X + EAP、TKIP / CCMP / GCMP、WPA / WPA2 / WPA3）。
6. 看懂 WLC 的 port 與 interface，並在 Packet Tracer 的 WLC GUI 上建立與驗證 WPA2-PSK 的 WLAN。

## 對應 CCNA 200-301 考綱（v1.1 編號）

- 1.1 Explain the role and function of network components（1.1.d Access points、1.1.e Controllers、1.1.h PoE）
- 1.2 Describe characteristics of network topology architectures（1.2.a Two-tier、1.2.b Three-tier、1.2.c Spine-leaf、1.2.d WAN、1.2.e SOHO、1.2.f On-premise and cloud）
- 1.11 Describe wireless principles（1.11.a Nonoverlapping Wi-Fi channels、1.11.b SSID、1.11.c RF、1.11.d Encryption）
- 1.12 Explain virtualization fundamentals (server virtualization, containers, and VRFs)
- 2.5 Interpret basic operations of Rapid PVST+ Spanning Tree Protocol（STP Root 與 FHRP 對齊觀念）
- 2.6 Describe Cisco wireless architectures and AP modes
- 2.7 Describe physical infrastructure connections of WLAN components (AP, WLC, access/trunk ports, and LAG)
- 2.8 Describe network device management access (Telnet, SSH, HTTP, HTTPS, console, TACACS+/RADIUS, and cloud managed)
- 2.9 Interpret the wireless LAN GUI configuration for client connectivity, such as WLAN creation, security settings, QoS profiles, and advanced settings
- 3.5 Describe the purpose, functions, and concepts of first hop redundancy protocols
- 5.5 Describe IPsec remote access and site-to-site VPNs
- 5.9 Describe wireless security protocols (WPA, WPA2, and WPA3)
- 5.10 Configure and verify WLAN within the GUI using WPA2 PSK

> 注意：Cisco 公告 CCNA 200-301 將由 v1.1 改版為 v2.0（預計 2027 年 2 月生效，確切日期與條目請以 Cisco Learning Network 公告為準），條目編號與措辭可能變動；本章沿用現有 v1.1 編號。

## 章節內容

| 類型 | 檔案 |
|---|---|
| Lessons（16） | `01-lan-architectures`、`02-stp-fhrp-sync`、`03-wan-options`、`04-vpn-gre`、`05-virtualization`、`06-cloud`、`07-containers`、`08-vrf`、`09-wireless-rf`、`10-wireless-service-sets`、`11-wireless-frames-autonomous`、`12-wlc-capwap`、`13-wireless-authentication`、`14-wireless-encryption-wpa`、`15-wlc-setup-ports-interfaces`、`16-wlan-gui-wpa2-psk` |
| Challenges（5） | `01-gre-tunnel`（cli-sim）、`02-stp-hsrp-alignment`（troubleshoot）、`03-wlan-gui-readout`（scenario）、`04-channel-calc`（calc）、`05-packet-tracer-wlc-wlan-lab`（pt-lab） |
| 測驗與 Boss | `quiz.md`（15 題）、`boss.md`（4 關）、`cheatsheet.md` |

## 來源影片

| Day | 影片 | YouTube ID | 長度 |
|---|---|---|---|
| 52 | LAN Architectures | `PvyEcLhmNBk` | 28 分 |
| 52 Lab | STP & FHRP Synchronization | `BgIEhyoETgU` | 19 分 |
| 53 | WAN Architectures | `BW3fQgdf4-w` | 37 分 |
| 53 Lab | GRE Tunnels | `_MMuU5viinM` | 22 分 |
| 54（part 1） | Virtualization & Cloud | `_S3greGajJA` | 38 分 |
| 54（part 2） | Containers | `K731pAS22Aw` | 13 分 |
| 54（part 3） | VRF | `Ge4644KUvh4` | 18 分 |
| 54 Lab | Oracle VirtualBox | `swqADfQk2jM` | 8 分 |
| 55 | Wireless Fundamentals | `zuYiktLqNYQ` | 35 分 |
| 56 | Wireless Architectures | `uX1h0F6wpBY` | 38 分 |
| 57 | Wireless Security | `wHXKo9So5y8` | 33 分 |
| 58 | Wireless Configuration | `r9o6GFI87go` | 46 分 |
| 58 Lab | Wireless LANs | `Il8ev78fcqw` | 17 分 |

## 預估時間與前置

- 原影片合計約 5 小時 52 分（352 分鐘）；含閱讀、英文 Check-in、挑戰（含 Packet Tracer WLC 實作）與 Boss，約 8～11 小時。
- 前置章節：ch05（VLAN、trunk）、ch06（STP、EtherChannel）、ch07（OSPF）、ch08（HSRP）、ch10（DHCP、QoS、NAT）、ch11（安全基礎）。
- 建議安裝 **Cisco Packet Tracer**（挑戰 05 使用內建 WLC-2504 與 LAP-PT）；沒有的話可改由 AI 以 `cli-sim` 與 GUI 步驟問答陪練（XP 減半）。

## 事實查核紀錄

查核方式：本環境**無法直接開啟** cisco.com、rfc-editor.org、nist.gov、wi-fi.org 與 IEEE 原文，所有外部事實皆透過 WebSearch 查詢官方文件摘要、RFC 摘要與權威資料進行獨立驗證；本機無影片逐字稿。所有 IP 規劃（GRE 實驗、WLC PT Lab）、OSPF Tunnel cost 與 2.4 GHz 頻道重疊／週期計算皆以 `python3 -I` 腳本驗算（腳本未放入專案）。

| 宣稱 | 依據 |
|---|---|
| CCNA 200-301 v1.1 考綱條目（1.1、1.2、1.11、1.12、2.6–2.9、5.5、5.9–5.10） | WebSearch 查詢 Cisco Learning Network 與 CCNA v1.1 考綱摘要（官方頁面未直接開啟） |
| HSRP 預設 priority 100、合法範圍 **0–255**、`preempt` 與 v1／v2；STP `root primary`（24576）／`secondary`（28672） | WebSearch 查詢 Cisco IOS HSRP 與 Catalyst STP 官方文件摘要 |
| GRE Tunnel `up/down` 原因、預設頻寬（舊 IOS 9 Kbps → OSPF cost 11111；新 IOS 15.x/IOS-XE 100 Kbps → cost 1000）與 Cisco Secure Client（前 AnyConnect） | WebSearch 查詢 Cisco GRE Technote 與 OSPF cost 文件摘要，並以 `python3 -I` 驗算 |
| NIST SP 800-145 雲端定義（5 特性、3 服務模型、4 部署模型）與 PaaS 範例（AWS Elastic Beanstalk、Google App Engine） | WebSearch 查詢 NIST SP 800-145 摘要 |
| VRF-lite 語法（傳統 `ip vrf` vs 新版 `vrf definition`）、獨立路由表與重疊 IP、VLAN 獨立學習（IVL）之差異 | WebSearch 查詢 Cisco Catalyst 9200/9500 VRF-lite 設定指南摘要 |
| IEEE 802.11ax 正式核准年份（2021）vs Wi-Fi 6 認證推出年份（2019）；2.4 GHz 22 MHz (DSSS) vs 20 MHz (OFDM) 與 1-6-11 不重疊；5 GHz 20 MHz 不重疊 | WebSearch 查詢 IEEE / Wi-Fi Alliance / Cisco Wi-Fi 6 白皮書摘要；頻道算式以 `python3 -I` `Fraction` 驗算 |
| CAPWAP（RFC 5415）UDP 5246 Control（預設 DTLS 加密）、UDP 5247 Data（預設不加密，可選 DTLS）與 Cisco WLC 四種部署容量（6000/3000/200/100） | WebSearch 查詢 RFC 5415 與 Cisco WLC 部署指南摘要 |
| WEP（RC4 + 弱 CRC-32 ICV）、TKIP（RC4 + 64-bit Michael MIC + 48-bit IV/TSC）、CCMP（AES + CBC-MAC）、GCMP（AES + GMAC）；WPA3-Personal（SAE + 強制 PMF + CCMP-128）與 Enterprise 192-bit（GCMP-256） | WebSearch 查詢 Wi-Fi Alliance WPA3 Technology Overview 與無線安全規範摘要 |
| 傳統 Cisco AireOS WLC（2504/5520）僅支援 static LAG（`mode on`），新版 Catalyst 9800 IOS-XE WLC 支援 LACP；WPA2-PSK 長度（8–63 ASCII 或 64 Hex）；WLC QoS 四級與 CPU ACL | WebSearch 查詢 Cisco AireOS / Catalyst 9800 官方文件摘要 |
| Packet Tracer WLC-2504 + LAP-PT + 2960 + 2911 WPA2-PSK 實驗與 IP 規劃（`192.168.10.0/24`、`192.168.20.0/24`） | WebSearch 查詢 Cisco NetAcad PT WLC 教學摘要；IP 規劃以 `python3 -I` `ipaddress` 驗算 |

**本次查核修正摘要（共修正 11 處事實、洩漏與規格錯誤）**

1. `lesson 02`：HSRP priority 範圍原稿誤寫為 `1–255`，已修正為 Cisco IOS 正確範圍 **`0–255`**。
2. `challenge 01`：原稿將 GRE Tunnel 預設頻寬寫死為 `100 Kbps`（OSPF cost 1000），已補充傳統舊版 IOS 預設為 `9 Kbps`（cost 11111），依 IOS 版本而異。
3. `lesson 04` & `quiz Q6`：補充 Cisco AnyConnect 已更名為 **Cisco Secure Client**。
4. `lesson 06` & `quiz Q10`：原稿將 `AWS Lambda`（Serverless/FaaS）當成主要 PaaS 範例，已補上典型 PaaS 範例 **AWS Elastic Beanstalk** 與 Google App Engine。
5. `lesson 08`：原稿籠統稱「VLAN 不會建立獨立的 MAC address table」，已修正為準確表述（CAM 表以 VLAN+MAC 區分，VLAN 核心隔離的是 Layer 2 broadcast domain，VRF 則是獨立 Layer 3 routing table）。
6. `lesson 09` & `challenge 04`：原稿將 2.4 GHz 寬度一律寫為 `22 MHz`、802.11ax 寫成 `2019`、且未限定 5 GHz 不重疊是指 20 MHz 通道；已修正區分 22 MHz（802.11b DSSS）與 20 MHz（802.11g/n/ax OFDM）、區分 2019 Wi-Fi 6 認證與 2021 IEEE 802.11ax 正式核准，並標明 5 GHz 20 MHz 條件。
7. `challenge 04` 第 63 行：**移除個人本機暫存路徑洩漏**（原稿誤列本機 `/private/tmp/...` 暫存腳本路徑）。
8. `lesson 14` & `quiz Q11`：修正三處無線安全錯誤——WEP 完整性並非「無」，而是脆弱非密碼學的 **CRC-32 ICV**；TKIP 補上 **Michael 64-bit MIC** 與 48-bit **TSC**；WPA3 釐清 **WPA3-Personal 預設採 CCMP-128 + SAE + 強制 PMF**，而 **GCMP-256** 強制用於 **WPA3-Enterprise 192-bit 模式**（同時保留 CCNA 演進對應）。
9. `lesson 15` & `challenge 03`：原稿無條件稱「WLC 只支援 static LAG」，已修正限定為**傳統 Cisco AireOS WLC**（如 2504／5520），並註明新版 **Catalyst 9800 IOS-XE WLC 支援 LACP**；另為 `lesson 15`、`lesson 16` 補齊原本缺失的 `## Exam Keywords` 表與 `比喻在此為止`，並在 `lesson 16` 補上 PSK 長度上限（**8–63 ASCII**／**64 Hex**）。
10. `README.md`：更新考綱 2.8 為 v1.1 措辭；原稿目錄列了不存在的 `challenge 05`、`boss.md`、`cheatsheet.md`，現已實際補齊全套缺檔（新增 `05-packet-tracer-wlc-wlan-lab.md`、`boss.md`、`cheatsheet.md`，並將 `quiz.md` 擴充至 15 題涵蓋 EAP／AireOS LAG）。
11. 全章英文考試模式補齊：將 16 課 Check-in 全部改為英文題目選項 + 繁中解析附中文大意；所有 challenge 補齊英文任務句與英文驗收詞；清除玩家可見文本中的「逐字稿」「影片說法」字樣。

**仍未能直接開啟官方原文驗證的項目**

1. Cisco 官方文件頁面（HSRP、STP、GRE、VRF-lite、AireOS／Catalyst 9800 WLC、Wi-Fi 6/6E）、NIST SP 800-145、RFC 5415（CAPWAP）、Wi-Fi Alliance WPA3 PDF 與 IEEE 802.11 原文均無法直接開啟，僅透過 WebSearch 摘要查核。
2. `lesson 02`、`08`、`challenge 01`、`03`、`05` 的 IOS `show` 輸出排版與錯誤訊息字串未在真實 IOS／Packet Tracer 實機執行驗證，實際排版以實機為準。
3. Packet Tracer WLC-2504 + `LAP-PT` 實作（`challenges/05`）：未在實機 Packet Tracer 執行，各 PT 版本對 WLC Management VLAN 0（untagged）搭配 `native vlan 10` 及 DHCP 分配的模擬細節可能略有差異。
4. Cisco WLC 各部署模式 AP 上限（6000／3000／200／100）隨硬體型號與 IOS-XE 版本持續更新，請以最新型錄為準。

### 第二輪獨立複審（跨模型）

方法：逐檔列出可驗證宣稱（約 120 條），以 WebSearch 抽查約 40%（優先數值、預設值、IOS 語法／輸出、標準編號），IP／頻道／cost／週期以 `python3 -I`（`ipaddress`、`Fraction`、窮舉子集）重算，腳本放在 scratchpad，不在專案內。

**已查核且確認無誤**：HSRP priority 預設 100、範圍 0–255、預設 v1；`root primary` 24576／`secondary` 28672 與 Priority 24586 顯示；GRE Tunnel 預設頻寬隨 IOS 而異（舊版 9 Kbps → cost 11111、15.x 實測 100 Kbps → cost 1000，Cisco Community 實測貼文）；OSPF 在 GRE Tunnel 為 point-to-point（`FULL/  -`）；AireOS WLC LAG 只支援 `mode on`（Cisco WLC 7.6 設定指南引文，Cisco Community）；CAPWAP 5246／5247；WLC 容量 6000／3000／200／100（多個 CCNA 教材一致，各型號以型錄為準）；WEP 40／104 + 24-bit IV；WPA 2003／WPA2 2004／WPA3 2018；WLAN QoS 四級與預設 Silver；PSK 8–63 ASCII／64 Hex；VRF 錯誤訊息 `% 192.168.1.0 overlaps with GigabitEthernet0/0` 與 `ip vrf forwarding` 清除 IP 的訊息；頻道中心 `2407+5n`、重疊 MHz、最大不重疊集合、週期與全部 IP 規劃（腳本重算：c01 的 /30 與 router-id、c04 全部 16 例、c05 的 `.1–.30` 排除範圍涵蓋所有靜態位址、兩個 /24 無重疊）。

**本輪修正（6 處）**

1. `lesson 01`／`cheatsheet`：「Cisco 建議超過 3 個 Distribution 區塊才加 Core」找不到官方出處（搜尋只得到 Core 的用途與 collapsed core 適用小型園區），改為經驗法則並註明無官方硬性門檻。
2. `lesson 10`／`cheatsheet`：BSA 重疊「10–15%」僅出自 Cisco Networking Academy 教材，Cisco Community／其他來源多建議 15–20%（語音更高），改為「教材常寫 10–15%，實務以設計指南為準」。
3. `lesson 08`：「Packet Tracer 不支援 VRF」缺官方依據（僅社群回報指令報 `Invalid input`），改為「支援情況不明，本章不安排 PT 實作」。
4. `lesson 11`：流程圖寫「Authentication（例如送密碼）」與同課「802.11 authentication 只是 Open System 形式步驟，密碼驗證在 association 後」自相矛盾，已改正。
5. `quiz Q11`：選項 A「WPA3 introduces GCMP」不精確（GCMP 早於 WPA3 存在），改為「WPA3 adds SAE，Enterprise 192-bit 模式要求 GCMP-256」，答案仍為 A、B，解析補述。
6. 一致性與洩漏：`lesson 10` 移除影片講者名字（`Jeremy's Wi-Fi` → `Corp Wi-Fi`）；`challenge 04` 移除「影片原例／影片：」字樣；`$T = 1/f$` LaTeX 改純文字（本專案其他章不渲染 LaTeX）。另以 `grep` 確認章內無個人路徑、email、Boson、逐字稿字眼。

**答案鍵複核**：quiz Q1–Q15 與 boss 4 關（含 1-1 的 `priority 120 + preempt`、3-1 重疊 7 MHz、4-1 六處錯誤）逐題重推，答案唯一且正確；格式（frontmatter、`## Exam Keywords`、`AI-ONLY`、L1/L2/L3、英文題目＋中文大意、5 個 challenges 含 1 個 pt-lab、quiz 15 題）符合 content-spec。

**仍未驗證（誠實揭露）**

1. 所有 cisco.com／rfc-editor.org／nist.gov／wi-fi.org／IEEE 原文皆無法直接開啟，僅靠搜尋摘要；802.11 各標準理論速率採常見 CCNA 參考值。
2. Packet Tracer 實機行為未驗：`c05` 的 WLC-2504 連接埠名稱（`GigabitEthernet1`／`Port 1`）、`LAP-PT` 需外接電源、Management VLAN 0 搭配 `native vlan 10`、AP 以廣播探索 WLC、Laptop 換 `WPC300N` 網卡、PT WLC GUI 欄位排版；`lesson 15` 的 `option 43 ip` 在 PT DHCP pool 是否支援。
3. 各 `show` 輸出排版（`show ip vrf`、`show standby brief`、`show etherchannel summary`）依真實 IOS 慣例撰寫，未在實機核對逐字元。
4. WLC 容量（Embedded ~200、Mobility Express ~100）僅有教材來源、無 Cisco 官方數字確認；Mobility Express 已逐步被 Embedded Wireless Controller 取代，考綱措辭以官方公告為準。
5. DMVPN／IPsec「僅支援 unicast」為 CCNA 層級簡化說法（現代 IPsec 搭配 VTI 等可承載 multicast），考試以此簡化為準。

## 來源

- Cisco Learning Network CCNA 200-301 v1.1 Exam Topics — https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）
- NIST SP 800-145（Cloud Computing）— https://csrc.nist.gov/pubs/sp/800/145/final （經 WebSearch 摘要確認）
- IETF RFC 5415（CAPWAP）— https://www.rfc-editor.org/rfc/rfc5415 （經 WebSearch 摘要確認）
- Wi-Fi Alliance WPA3 Technology Overview — https://www.wi-fi.org/system/files/Wi-Fi_CERTIFIED_WPA3_Technology_Overview_202101.pdf （經 WebSearch 摘要確認）
- Cisco 官方技術文件（HSRP、GRE、VRF-lite、Wi-Fi 6／6E、AireOS／Catalyst 9800 WLC）— https://www.cisco.com/ （詳見各 lesson 與 challenge 的 `## 來源`）。
