---
id: ch12-l09
title: 看不見的電線：RF、頻段、通道與 Wi-Fi 標準
days: [55]
videos: [zuYiktLqNYQ]
exam: [1.1, 1.11]
xp: 10
---

# 看不見的電線：無線電波基礎

## 故事鉤子

叮！封包城的新辦公室不拉網路線了，老闆說：「全部用 Wi-Fi！」Rooty 冷冷地問：「你知道你的訊號會被牆吸收、被電梯反射、被鄰居干擾嗎？」歡迎來到**無線區域網路（WLAN，Wireless LAN）**：沒有線的世界，問題反而更多。

## 比喻

叮！有線網路（現在常見的 switch 環境）像**一對一講電話**：只有對方聽得到。無線網路像在**擁擠的市場大聲喊話**：範圍內所有人都聽得到（隱私問題）、兩個人同時喊就聽不清（碰撞），所以大家要先**聽一下旁邊有沒有人在講話**才開口（這就是 CSMA/CA，全名見下方）。

> **比喻在此為止**：真實的 CSMA/CA 在通道忙碌時還會**隨機等待**再聽，不是單純「等對方講完」；有線網路用 hub 時其實也像市場，只是現在幾乎都用 switch；而「聽得到」不等於「讀得懂」，frame 加密後旁人收到的只是亂碼。

## 正式說明

### 無線 LAN 的基本問題

- 標準：**IEEE（Institute of Electrical and Electronics Engineers）802.11**（有線 Ethernet 是 802.3）。**Wi-Fi** 是 **Wi-Fi Alliance** 的商標，該組織測試並認證設備符合 802.11 且可互通；日常大家把 802.11 無線 LAN 都叫 Wi-Fi。
- 範圍內**所有設備都收得到所有 frame**（像 Ethernet hub）→ 資料隱私很重要，所以無線網路**即使在 LAN 內也要加密**。
- 無線採**半雙工（half-duplex）**，用 **CSMA/CA（Carrier Sense Multiple Access with Collision **Avoidance**）** 先聽再傳，避免碰撞；有線的舊式碰撞偵測是 CSMA/**CD**（Collision Detection）。
  流程：組好 frame → 聽通道是否空閒 → 不空閒就隨機等待再聽 → 空閒才送。
- 各國對可用頻率有法規，802.11 規定可用範圍。
- **訊號傳播的干擾因素**：

| 現象 | 意思 | 例子 |
|---|---|---|
| 吸收（absorption） | 穿過材質時被轉成熱，變弱 | 牆壁 |
| 反射（reflection） | 打到材質彈回去 | 金屬、電梯 |
| 折射（refraction） | 進入不同介質速度改變而彎折 | 玻璃、水 |
| 繞射（diffraction） | 繞過障礙物，後方有死角 | 擋在前面的物體 |
| 散射（scattering） | 打到粗糙表面或灰塵往四面八方散 | 灰塵、霧霾、不平的表面 |

另外：**同頻道的其他設備**（如鄰居的 Wi-Fi）會造成**干擾（interference）**。

### 無線電頻率（RF，Radio Frequency）基礎

- 電磁波：送端把交流電送到天線，產生向外傳播的電磁波。
- **振幅（amplitude）**：訊號強度（波有多「高」）。
- **頻率（frequency）**：每秒上下循環數，單位 **Hz**（kHz、MHz、GHz、THz）。**週期（period）= 1 / 頻率**；4 Hz 的週期是 0.25 秒。
- Wi-Fi 使用 **UHF（Ultra High Frequency）／SHF（Super High Frequency）** 範圍內的兩個主要**頻段（band）**：
  - **2.4 GHz**（2.4–2.4835 GHz）：傳得較遠、穿牆較好，但使用的設備多、干擾較嚴重。
  - **5 GHz**（約 5.150–5.825 GHz）：標準 **20 MHz 通道彼此不互相重疊**（若啟用 40／80／160 MHz 頻道綁定則會合併相鄰通道），較容易避免干擾。
  - **Wi-Fi 6（802.11ax）** 的擴充版 **Wi-Fi 6E** 另外支援 **6 GHz** 頻段（Cisco 文件指出 6 GHz 要求使用 WPA3）。
  - 範圍細節不必背，記得 2.4 GHz 與 5 GHz 兩個主要頻段即可。

### 通道（channel）與 1-6-11

- 每個頻段切成多個**通道（channel）**。在 2.4 GHz 頻段中，相鄰通道的中心頻率只隔 **5 MHz**；傳統 802.11 / 802.11b（DSSS）通道寬 **22 MHz**，現代 802.11g/n/ax（OFDM）標準通道寬 **20 MHz**，無論 20 或 22 MHz，**相鄰通道都會重疊**（例：channel 1 與 2~5 距離小於 22 MHz）。
- **相鄰 AP（Access Point，無線存取點）不要用重疊通道**，否則同頻／鄰頻干擾會讓效能大幅下降。
- **2.4 GHz 要選不重疊（non-overlapping）通道時用 1、6、11**（北美；中心相隔 25 MHz，無論 20 或 22 MHz 模型都不重疊；其他地區可用 1、5、9、13 等，但考試記 1-6-11）。
- AP 以**蜂巢狀（honeycomb）**排列，覆蓋範圍有重疊但頻道不重疊，就能無縫覆蓋大範圍。

```
   [1]   [6]
 [11]  [1]  [6]      ← 相鄰的格子，頻道都不同
   [6]  [11]
```

### 802.11 標準一覽（建議背）

| 標準 | 年份 | 頻段 | 理論最高速率 | 別名 |
|---|---|---|---|---|
| 802.11（原版） | 1997 | 2.4 GHz | 2 Mbps | |
| 802.11b | 1999 | 2.4 GHz | 11 Mbps | |
| 802.11a | 1999 | 5 GHz | 54 Mbps | |
| 802.11g | 2003 | 2.4 GHz | 54 Mbps | |
| 802.11n | 2009 | 2.4 / 5 GHz | 600 Mbps | **Wi-Fi 4** |
| 802.11ac | 2013 | 5 GHz | 6.9 Gbps | **Wi-Fi 5** |
| 802.11ax | 2021 正式核准（2019 啟動 Wi-Fi 6 認證） | 2.4 / 5 GHz（Wi-Fi 6E 含 6 GHz） | 9.6 Gbps | **Wi-Fi 6** |

> 說明：不同資料來源的理論最高速率略有差異（例如 Cisco Wi-Fi 6 白皮書列 802.11ac 約 6.8 Gbps、802.11ax 約 10 Gbps；表列為常見 CCNA 參考值 6.9 / 9.6 Gbps）。這些都是**理論最大值**，實際吞吐量受干擾、距離與天線空間串流影響會低很多。Wi-Fi Alliance 沒有官方命名 Wi-Fi 1、2、3。

## 考試會怎麼考

1. **2.4 GHz 的三個不重疊通道？** 1、6、11。
2. **無線網路用什麼避免碰撞？** CSMA/CA（有線舊式用 CSMA/CD）。
3. **無線 LAN 常用哪兩個頻段？（選兩個）** 2.4 GHz 與 5 GHz。
4. **2.4 GHz vs 5 GHz**：2.4 傳得遠、穿牆好、較擠；5 GHz 較不擁擠、通道不重疊。
5. **陷阱**：Wi-Fi 4/5/6 對應 n/ac/ax；Wi-Fi 6 不是只能 5 GHz。AP 的主要角色是把無線裝置接到**有線網路（802.11 稱 DS，Distribution System）**。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| CSMA/CA | 載波偵聽多重存取／碰撞避免 | Carrier Sense Multiple Access with Collision Avoidance; a wireless device listens and waits for a free channel before it transmits. |
| Access point (AP) | 無線存取點 | A device that connects wireless clients to the wired network, called the distribution system (DS) in 802.11. |
| Wi-Fi Alliance | Wi-Fi 聯盟 | The organization that tests and certifies equipment for 802.11 compliance and interoperability. |
| 2.4 GHz band | 2.4 GHz 頻段 | A band with longer reach and better wall penetration, but more devices and more interference. |
| 5 GHz band | 5 GHz 頻段 | A band with non-overlapping channels, so interference is easier to avoid. |
| Non-overlapping channels | 不重疊通道 | Channels that do not share frequency range; in the 2.4 GHz band they are 1, 6 and 11. |
| Reflection | 反射 | A signal bounces off a material such as metal, so little of it passes through (for example in an elevator). |
| Wi-Fi 6 (802.11ax) | Wi-Fi 6 | The 802.11ax standard (Wi-Fi 6 certification launched in 2019; IEEE ratified in 2021) supporting 2.4 and 5 GHz, extended to 6 GHz by Wi-Fi 6E. |

## 記憶口訣

- 通道：**「一六十一」**（1、6、11）。
- Wi-Fi 4/5/6 = **n / ac / ax**，「**四 n、五 ac、六 ax**」。
- 距離遠、穿牆好 → 低頻（2.4）；較不擠 → 高頻（5）。

## Check-in

**Q1.** Three adjacent access points are deployed on the same floor using the 2.4 GHz band. Which three channels should be assigned to avoid channel overlap?
A. 1, 2, and 3　B. 1, 6, and 11　C. 2, 5, and 8　D. 3, 6, and 9

**Q2.** Why is encryption essential inside a wireless LAN (WLAN), whereas wired switched Ethernet LAN traffic is often unencrypted at Layer 2?
A. Wireless frames travel through the air and can be received by any device within RF range, whereas switches forward unicast frames only out the destination port
B. Wireless networks do not support IPv4 addresses
C. Ethernet switches encrypt all frames by default with AES
D. Wi-Fi uses full-duplex point-to-point cables

**Q3.** An AP is mounted next to a metal elevator shaft and users behind it experience very weak signal. Which RF propagation behavior is primarily responsible?
A. Absorption by air　B. Reflection off the metal surface　C. Full-duplex collision　D. CSMA/CD backoff

<!-- AI-ONLY -->
**Q1 答案：B。** 中文大意：同一樓層三台相鄰 AP 使用 2.4 GHz，應選哪三個頻道避免重疊？北美標準不重疊組合為 **1、6、11**（中心各間隔 25 MHz）。
**Q2 答案：A。** 中文大意：為什麼無線 LAN 內就必須加密，而有線交換器 LAN 常不特別在 L2 加密？無線電波向四面八方傳播，範圍內所有設備都收得到 frame；有線交換器只把單播 frame 轉送到目的埠。
**Q3 答案：B。** 中文大意：AP 裝在金屬電梯井旁導致後方訊號很差，主要是哪種 RF 現象？金屬表面會造成嚴重的 **Reflection（反射）**，讓訊號反彈而難以穿透。
<!-- /AI-ONLY -->

## 來源

- 802.11 各標準速率對照：Cisco, IEEE 802.11ax: The Sixth Generation of Wi-Fi — https://www.cisco.com/c/en/us/products/collateral/wireless/white-paper-c11-740788.html （經 WebSearch 摘要確認）
- Cisco Wi-Fi 6 whitepaper（各世代理論速率） — https://www.cisco.com/c/dam/en/us/products/collateral/about/wifi-6-whitepaper.pdf （經 WebSearch 摘要確認）
- Wi-Fi 6E 與 6 GHz：Cisco, Configure and Verify Wi-Fi 6E WLAN Layer 2 Security — https://www.cisco.com/c/en/us/support/docs/wireless/catalyst-9800-series-wireless-controllers/220712-configure-and-verify-wi-fi-6e-wlan-layer.html （經 WebSearch 摘要確認）
- IEEE 802.11ax-2021 正式核准年份（2021）與 Wi-Fi 6 認證推出年份（2019）、2.4 GHz 20 MHz (OFDM) vs 22 MHz (DSSS) 通道寬度 — 經 WebSearch 彙整 IEEE / Wi-Fi Alliance 公開摘要（原文未直接開啟）。
