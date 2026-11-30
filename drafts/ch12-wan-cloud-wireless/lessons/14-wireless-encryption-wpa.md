---
id: ch12-l14
title: 鎖頭升級史：TKIP、CCMP、GCMP 與 WPA / WPA2 / WPA3
days: [57]
videos: [wHXKo9So5y8]
exam: [1.11, 5.9]
xp: 10
---

# 鎖頭升級史：加密與 WPA 認證

## 故事鉤子

叮！Rooty 把一支舊的 Wi-Fi 設備丟在桌上：「這台只支援 WEP/TKIP，兩者都已被視為不安全。給我挑一組現在該用的加密，然後說服老闆汰換設備。」你需要搞懂：**WEP → TKIP → CCMP → GCMP** 是怎麼一路升級的。

## 比喻

叮！加密像**門鎖**：WEP 是輕易能被萬能鑰匙打開的老鎖；TKIP 是在舊門框上緊急加裝的**臨時門閂**；CCMP 是換上**新型 AES 電子鎖**；GCMP 是**更快更堅固的新一代電子鎖**。**WPA（Wi-Fi Protected Access）** 家族則是「**整套保全方案**」，把鎖、監視器、登記簿打包成標準套餐。

> **比喻在此為止**：門鎖只對應「加密」；防止資料被竄改要靠 MIC（完整性），確認你是誰要靠認證，三件事各自獨立，WPA 是把它們組合並經過認證的套餐，不是「更厚的鎖」。也不要以為 TKIP 只是「門閂」就能隨便用，它與 WEP 一樣已不建議使用於新部署（以官方文件為準）。

## 正式說明

### 加密／完整性方法（由舊到新）

| 協定 | 加密 | 完整性（MIC） | 重點 | 用於 |
|---|---|---|---|---|
| **WEP**（Wired Equivalent Privacy） | RC4 | 無 | 不安全 | 原始 802.11 |
| **TKIP**（Temporal Key Integrity Protocol） | 以 WEP 為基礎的改良版 | 有 MIC | 暫時方案：能在舊硬體上跑 | **WPA** |
| **CCMP**（Counter/CBC-MAC Protocol） | **AES（Advanced Encryption Standard）counter mode** | **CBC-MAC**（Cipher Block Chaining Message Authentication Code） | 較安全；**硬體要支援**，只支援 WEP/TKIP 的舊設備不能用 | **WPA2** |
| **GCMP**（Galois/Counter Mode Protocol） | **AES counter mode** | **GMAC**（Galois Message Authentication Code） | **最安全、效率最高**，吞吐量比 CCMP 好 | **WPA3** |

TKIP 做了哪些強化（知道大意即可）：加入 **MIC**；用 key mixing 讓**每個 frame 的 key 都不同**；**IV 從 24 bits 加倍到 48 bits**；MIC 含發送者 MAC；加入**時間戳記**與 **sequence number** 防止**重放攻擊（replay attack，重送已送過的舊 frame）**。

AES 是目前最安全且全球通用的加密演算法；CCMP 用「counter mode」因為速度快。

### WPA 認證（Wi-Fi Alliance 的安全套餐）

由 Wi-Fi Alliance 測試、認證，有三代：**WPA、WPA2、WPA3**（第一代只叫 WPA，不叫 WPA1）。

| | WPA | WPA2 | WPA3 |
|---|---|---|---|
| 加密 + 完整性 | **TKIP** | **CCMP** | **GCMP** |
| 發佈 | | | 2018 |
| Personal mode（PSK） | ✓ | ✓ | ✓（影片說法：以 SAE 保護 4-way handshake） |
| Enterprise mode（802.1X） | ✓ | ✓ | ✓ |

兩種模式（三代都有）：

- **個人模式（Personal mode）**：用 **PSK（Pre-Shared Key，預先共用金鑰）**，就是家用 Wi-Fi 密碼。PSK **不會**在空中傳送；用**四向交握（4-way handshake）**與 PSK 產生加密金鑰。常見於 SOHO（Small Office／Home Office）。
- **企業模式（Enterprise mode）**：用 **802.1X + 認證伺服器（authentication server，RADIUS）**，可搭配任何 EAP 方法（PEAP、EAP-TLS …）。

WPA3 的新增安全功能：

| 功能 | 作用 |
|---|---|
| **PMF**（Protected Management Frames，受保護的管理訊框） | 保護 802.11 management frame 不被竊聽或偽造；WPA2 是選配，**WPA3 強制** |
| **SAE**（Simultaneous Authentication of Equals，對等同步認證） | 保護 Personal mode 的 **4-way handshake** |
| **前向保密（forward secrecy）** | 攻擊者即使先錄下空中的 frame，之後也無法解密 |

> **與官方文件的差異（以官方為準）**：Wi-Fi Alliance 的 WPA3 技術概述說明，WPA3-Personal 是用 **SAE 取代 WPA2-Personal 的 PSK 驗證方式**（密碼仍是共用的），並更能抵抗離線猜密碼；影片的說法是「SAE 保護 Personal mode 的 4-way handshake」。考試題目採影片說法即可：看到 Personal mode 的 handshake 保護，答 SAE。

### 預告：WLC GUI 會看到什麼

無線設定細節放在下一課。這裡先記一件事：示範用的 WLC 只提供 **WPA+WPA2**（不支援 WPA3）；設定 WPA2-PSK 時，勾選 **WPA2 Policy**、加密保留 **AES**（即 CCMP），認證方式選 **PSK**（Personal）或 **802.1X**（Enterprise）。新版 WLC 才有 WPA3 選項，細節以官方文件為準。

## 考試會怎麼考

1. **GMAC 的作用？** 提供 MIC（完整性檢查），屬於 GCMP（WPA3）。
2. **最安全的加密／完整性方法？** GCMP；順序：WEP → TKIP → CCMP → GCMP。
3. **WPA3 哪個功能保護 Personal mode 的 4-way handshake？** SAE。
4. **WPA / WPA2 / WPA3 分別用什麼？** TKIP / CCMP / GCMP。
5. **陷阱**：PSK 不會直接在空中傳送；PMF 在 WPA2 是選配、WPA3 才強制；EAP-TLS 與 PEAP 的憑證要求不同（見上一課）。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| TKIP | 暫時金鑰完整性協定 | A temporary, WEP-based encryption and integrity solution used in WPA that adds a MIC and per-frame keys. |
| CCMP | CCMP | An AES counter mode encryption protocol with CBC-MAC integrity, used in WPA2 and requiring hardware support. |
| GCMP | GCMP | An AES counter mode encryption protocol with GMAC integrity, more secure and efficient than CCMP, used in WPA3. |
| GMAC | 伽羅瓦訊息驗證碼 | The message integrity check (MIC) algorithm used by GCMP. |
| Personal mode | 個人模式 | A WPA mode that authenticates with a pre-shared key (PSK). |
| Enterprise mode | 企業模式 | A WPA mode that authenticates with 802.1X and an authentication server, using any EAP method. |
| SAE | 對等同步認證 | A WPA3 feature that protects the 4-way handshake in Personal mode. |
| PMF | 受保護的管理訊框 | A feature that protects 802.11 management frames from eavesdropping and forging; optional in WPA2, mandatory in WPA3. |

## 記憶口訣

- **WPA 1、2、3 ＝ TKIP、CCMP、GCMP**，「**T → C → G**」就是由舊到新的時間順序（注意：不是字母順序）。
- WPA3 三招：**PMF、SAE、前向保密（Forward secrecy）**。

## Check-in

1. 舊設備只支援 TKIP，它最多能達到哪一代 WPA 認證？
2. 家裡 Wi-Fi 用密碼連線屬於哪種模式？公司 RADIUS 登入呢？
3. 為什麼說 TKIP 是「暫時方案」？

<!-- AI-ONLY -->
1. WPA（第一代，用 TKIP）。CCMP 需要硬體支援，只支援 WEP/TKIP 的舊硬體無法使用 CCMP，所以到不了 WPA2。
2. Personal mode（PSK）；Enterprise mode（802.1X）。
3. WEP 被破解後，硬體仍是為 WEP 設計，所以需要一個以 WEP 為基礎、能在舊硬體上跑的過渡方案，直到新標準與新硬體出現。
<!-- /AI-ONLY -->

## 來源

- Wi-Fi Alliance, Wi-Fi CERTIFIED WPA3 Technology Overview（WPA3-Personal 以 SAE 取代 PSK） — https://www.wi-fi.org/system/files/Wi-Fi_CERTIFIED_WPA3_Technology_Overview_202101.pdf
- Cisco, Configure and Verify Wi-Fi 6E WLAN Layer 2 Security（6 GHz 要求 WPA3） — https://www.cisco.com/c/en/us/support/docs/wireless/catalyst-9800-series-wireless-controllers/220712-configure-and-verify-wi-fi-6e-wlan-layer.html
