---
id: ch12-l13
title: 先驗身分再開門：無線認證（Open、WEP、802.1X、EAP）
days: [57]
videos: [wHXKo9So5y8]
exam: [1.11, 5.9]
xp: 10
---

# 先驗身分再開門：無線認證

## 故事鉤子

叮！Hex 在咖啡廳架了一台「假 AP」，名稱跟公司的 Wi-Fi 一模一樣。員工不疑有他地連上去，帳密就這樣送進 Hex 的口袋。Rooty 冷冷地說：「無線網路的第一道防線，是**認證**，而且雙方都要驗。」

## 比喻

叮！把 AP 想成夜店門口的保鑣：

- **Open**：保鑣什麼都不問，直接放行（但裡面還有另一道櫃台要你登入，像咖啡廳 Wi-Fi 的網頁登入）。
- **WEP**：保鑣出一道題、要你用大家共用的暗號加密後回答；但這套暗號機制本身設計有漏洞，**很容易被破解**，不管暗號多長都一樣。
- **802.1X + EAP**：保鑣不自己決定，打電話給後面的**身分審查員（RADIUS server）**；不同的 EAP 方法就是不同的審查流程，例如有的只有審查員要出示證件（PEAP），有的雙方都要出示證件（EAP-TLS）。

> **比喻在此為止**：真實的 AP 不是「什麼都不問」或「自己決定」這麼簡單，Open 之後 client 仍已 associate、只是被限制；802.1X 裡 authenticator 負責轉送並擋住流量，真正決定放行的是 authentication server。

## 正式說明

### 三個核心概念

| 概念 | 在無線的意思 |
|---|---|
| **認證（authentication）** | 確認使用者／設備身分。client 必須先認證才能 associate；理想上 client 也要驗 AP，避免連到惡意 AP（會被 man-in-the-middle） |
| **加密（encryption）** | 把 client 與 AP 之間的流量打亂，只有雙方讀得懂。每個 client 用**自己獨有的金鑰**，AP 另有 **group key** 加密廣播給所有 client |
| **完整性（integrity）** | 用 **MIC（Message Integrity Check，訊息完整性檢查）** 確認訊息沒被竄改 |

MIC 流程：送端算 MIC 附上 → 一起加密送出 → 收端解密後**自己重算 MIC** → 比對，不同就丟棄。

### 802.11 原本的兩種認證

1. **開放式認證（open authentication）**：client 送認證請求，AP 一律接受，**完全不安全**。但可以搭配其他方式（例：咖啡廳 Wi-Fi 先連上，再透過網頁登入）。
2. **WEP（Wired Equivalent Privacy，有線等效保密）**
   - 同時提供**加密**與認證，用 **RC4** 演算法（只需記得名稱），是**共用金鑰（shared-key）**協定。
   - 金鑰 40 或 104 bits，再加 24-bit IV（Initialization Vector）→ 64 或 128 bits。
   - **不安全，很容易被破解**，不論金鑰多長，現在不應該使用。
   - 認證過程：AP 送 challenge phrase → client 用 WEP key 加密後回傳 → AP 比對。（若不用 WEP 認證，就是 open authentication 加上 WEP 加密。）

### 802.1X 與 EAP

**EAP（Extensible Authentication Protocol，可延伸認證協定）** 是一個**認證框架（framework）**，不是單一協定；LEAP、EAP-FAST、PEAP、EAP-TLS 都是 **EAP method**。EAP 與 **802.1X**（以連接埠為基礎的網路存取控制，port-based network access control）整合：client 認證通過前，只能傳認證所需的流量。

802.1X 三角色（有線、無線都適用）：

| 角色 | 無線網路中的對象 |
|---|---|
| **請求者（supplicant）** | 想連網的 client（筆電） |
| **認證者（authenticator）** | 提供網路存取的設備：AP；**在 split-MAC 架構中其實是 WLC** |
| **認證伺服器（authentication server，AS）** | 驗證憑證的伺服器，通常是 **RADIUS（Remote Authentication Dial-In User Service）** server |

流程：先以 open authentication 完成 association → client 取得有限存取（只能走 EAP）→ AS 檢查憑證後決定放行或拒絕。WLC 是中間人。

### 四種 EAP 方法比較

| 方法 | 開發者 | 重點 | 安全性 |
|---|---|---|---|
| **LEAP**（Lightweight EAP） | Cisco | 帳密 + **雙方互送 challenge phrase（雙向認證，mutual authentication）**，用動態 WEP key | **脆弱**，已不建議使用 |
| **EAP-FAST**（Flexible Authentication via Secure Tunneling） | Cisco | 三階段：① 伺服器產生並傳遞 **PAC**（Protected Access Credential，受保護的存取憑證）② 用 PAC 建立 **TLS（Transport Layer Security）隧道** ③ 在隧道內認證 client | 安全 |
| **PEAP**（Protected EAP） | | 伺服器出示**數位憑證**、建立 TLS 隧道；client 在隧道內用 **MS-CHAPv2**（Microsoft Challenge Handshake Authentication Protocol v2）等方式認證 | 安全；只要 AS 有憑證 |
| **EAP-TLS** | | **AS 與每台 client 都要有憑證**，互相驗證，不用在隧道內再驗 client | **最安全**，但佈署最麻煩 |

重點對照：EAP-FAST 用 **PAC**，PEAP 用**憑證**；EAP-TLS 是**雙邊憑證**。很多企業選 PEAP 因為好佈署。

## 考試會怎麼考

1. **802.1X 三角色？（選三個）** Supplicant、Authenticator、Authentication Server。
2. **哪個 EAP 方法 supplicant 與 AS 都需要憑證？** EAP-TLS（PEAP 只需 AS 有）。
3. **WEP 安全嗎？** 不，RC4 且可輕易破解。
4. **Open authentication 後就能上網了嗎？** 不一定：可再搭配 802.1X/網頁認證。
5. **陷阱**：authenticator 在選項裡常寫成「AP or WLC」；在 split-MAC 架構中實際負責管理認證的是 **WLC**。LEAP 與 WEP 都被視為不安全。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| Open authentication | 開放式認證 | The client sends an authentication request and the AP accepts it with no credentials, so it is not secure on its own. |
| WEP | 有線等效保密 | An RC4-based shared-key protocol that provides encryption and authentication but is easily cracked and should not be used. |
| 802.1X | 802.1X | A port-based network access control protocol that limits client access until the client authenticates. |
| Supplicant / Authenticator / Authentication server | 請求者／認證者／認證伺服器 | The client that wants access, the device that provides network access (AP or WLC), and the server (usually RADIUS) that permits or denies access. |
| EAP-FAST | EAP-FAST | A Cisco EAP method that uses a PAC to build a TLS tunnel, then authenticates the client inside the tunnel. |
| PEAP | 受保護的 EAP | An EAP method in which only the authentication server needs a certificate; the client is authenticated inside the TLS tunnel. |
| EAP-TLS | EAP-TLS | An EAP method that requires a certificate on both the authentication server and every client; the most secure and hardest to deploy. |
| MIC | 訊息完整性檢查 | A value calculated by both sender and receiver to detect whether a message was modified in transit. |

## 記憶口訣

- 802.1X：**「S-A-A」**＝Supplicant 請求、Authenticator 守門、Authentication server 審判。
- EAP 安全度：LEAP 已不建議使用；FAST 與 PEAP 都先建 TLS 隧道（FAST 用 **PAC**、PEAP 用**伺服器憑證**）；**EAP-TLS 最安全但最難佈署**；「**TLS 兩邊都出示證件**」。

## Check-in

**Q1.** An enterprise deploys 802.1X wireless authentication using **EAP-TLS**. Where must digital certificates be installed?
A. Only on the RADIUS authentication server
B. On both the RADIUS authentication server and every wireless client (supplicant)
C. Only on the access point
D. Neither side requires certificates; it uses a PAC instead

**Q2.** In an 802.1X wireless network using lightweight APs and a WLC, what are the roles of the laptop, the WLC/AP, and the RADIUS server respectively?
A. Authenticator; Supplicant; Authentication Server
B. Supplicant; Authenticator; Authentication Server
C. Authentication Server; Supplicant; Authenticator
D. Supplicant; Authentication Server; Authenticator

**Q3.** Between Open Authentication and WEP, which provides encryption (even though it is cryptographically broken and deprecated)?
A. Open Authentication provides AES encryption
B. WEP provides RC4 encryption, while Open Authentication provides no encryption or credential check on its own
C. Both provide AES-CCMP encryption
D. Neither provides any form of encryption

<!-- AI-ONLY -->
**Q1 答案：B。** 中文大意：企業採用 EAP-TLS 時，哪些地方必須安裝數位憑證？**EAP-TLS** 要求認證伺服器（AS）與每一台 client（supplicant）都安裝憑證進行雙向驗證，因此最安全但佈署最麻煩（只需伺服器憑證的是 PEAP；用 PAC 的是 EAP-FAST）。
**Q2 答案：B。** 中文大意：在 802.1X 無線網路中，筆電、WLC/AP、RADIUS 伺服器各扮演什麼角色？依序為 **Supplicant（請求者）**、**Authenticator（認證者，split-MAC 中由 WLC 實質負責）**、**Authentication Server（認證伺服器）**。
**Q3 答案：B。** 中文大意：Open 認證與 WEP 哪個有加密功能？WEP 使用 RC4 提供加密（但已可輕易破解，絕不該使用）；Open Authentication 本身不加密也不驗證憑證，僅常搭配後續 802.1X 或網頁登入使用。
<!-- /AI-ONLY -->

## 來源

- CCNA 200-301 v1.1 考綱 1.11（Wireless principles）、5.9（Wireless security protocols）— https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）
- IEEE 802.1X（Supplicant／Authenticator／Authentication Server）與 EAP 方法比較（LEAP、EAP-FAST、PEAP-MSCHAPv2、EAP-TLS）— https://www.cisco.com/ （經 WebSearch 摘要確認，原文未直接開啟）。
