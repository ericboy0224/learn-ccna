---
id: ch11-l03
title: 密碼、MFA、AAA 與資安計畫
days: [48]
videos: [VvFuieyTTSw]
exam: [5.2, 5.4, 5.8]
xp: 10
---

# 密碼、MFA、AAA 與資安計畫

## 故事鉤子

Hex 留下的字條裡夾了一行亂碼，Switchy 一眼看出：「這是 NOC 值班帳號的密碼雜湊！」原來有人密碼用了 `password123`。Rooty 難得嘆氣：「最強的防火牆，擋不住一個把密碼貼在螢幕邊的人。」

## 比喻

叮！進大樓像搭國際班機。**Authentication** 是在櫃檯驗護照（你是誰）；**Authorization** 是登機證決定你能進哪個艙等（你能做什麼）；**Accounting** 是機場監視器與出入境紀錄（你做了什麼）。比喻在此為止：真實網路裡這三件事由 AAA 伺服器以協定（RADIUS / TACACS+）處理，不是三個實體櫃檯。

## 正式說明

**強密碼原則**：長度（至少 8 字元，實務越長越好）、複雜度（大小寫混用、字母加數字、特殊字元），以及密碼管理（禁止重複使用歷史密碼、妥善保存，傳統政策亦包含定期更換；註：現代 NIST SP 800-63B 較強調長密碼與 MFA 而非頻繁強制改密，但傳統管理要素仍為考綱 5.4 常見考點）。

**MFA（Multi-Factor Authentication，多因素認證）**：從三類因素中挑**至少兩類**（兩個因素就叫 2FA）：

| 類別 | 例子 |
|---|---|
| Something you **know**（你知道的） | 密碼、PIN |
| Something you **have**（你擁有的） | 手機通知、authenticator app、門禁卡 |
| Something you **are**（你本身的） | 指紋、臉、掌紋、視網膜（biometrics 生物辨識） |

**陷阱**：視網膜掃描 + 指紋掃描雖然做了兩次，但**都屬於 you are**，所以不是 MFA。

**數位憑證（digital certificate）**：用來證明持有者身分，最常見於網站。申請者送 **CSR**（Certificate Signing Request）給 **CA**（Certificate Authority，憑證授權中心），CA 簽發憑證；瀏覽器看到有效憑證，才能確認連到的是該網域的正牌網站（而不是冒牌網站）。

**AAA（Authentication、Authorization、Accounting）**：

| A | 做什麼 | 例子 |
|---|---|---|
| Authentication 認證 | 驗證身分 | 輸入密碼、掃指紋 |
| Authorization 授權 | 決定能存取什麼 | 只能讀某檔案、被指派角色 |
| Accounting 記帳／稽核 | 記錄行為 | 記下登入、登出時間、改了什麼 |

企業通常用 **AAA 伺服器**（Cisco 的產品叫 **ISE**，Identity Services Engine）來集中處理，常見協定比較（CCNA 必背）：

| 比較項目 | **RADIUS**（RFC 2865 / 2866） | **TACACS+**（Cisco 開發，後由 IETF 文件化於 RFC 8907） |
|---|---|---|
| 標準屬性 | 開放標準 | 最初為 Cisco 專有（現有 RFC 8907 資訊性文件） |
| 傳輸層與埠 | **UDP 1812**（認證／授權）與 **UDP 1813**（記帳）；舊版為 UDP 1645／1646 | **TCP 49** |
| **加密範圍** | **只加密密碼（password only）**，其餘封包內容明文（實務可外加 RadSec／TLS） | **加密整個封包本文（entire packet body）**（不含標準標頭） |
| **AAA 拆分** | 將 **Authentication 與 Authorization 合併**在同一次交換 | **完全分離** Authentication、Authorization、Accounting |
| 授權細度與典型用途 | 偏重連線層級（如 802.1X Wi-Fi、VPN、指定 VLAN／ACL） | 支援**逐條指令授權（per-command authorization）**，最適合**網路設備管理（SSH／Console）** |

**資安計畫（Security Program）三要素**：
- **User awareness（使用者認知）**：讓員工知道有哪些威脅，例如公司寄出無害的假釣魚信，點了的人會收到提醒。
- **User training（使用者訓練）**：比較正式，例如新人訓練、定期課程，教資安政策與如何設強密碼。
- **Physical access control（實體存取控制）**：只讓授權者進機房、網路機櫃，例如刷卡 + 指紋的門禁（have + are）。門禁卡可集中撤銷權限。

## 考試會怎麼考

1. 把行為分類成 authentication / authorization / accounting：指派角色與限制能開哪個檔是 **authorization**；記錄登入時間是 **accounting**。
2. MFA 陷阱：必須是**不同類別**。
3. **RADIUS vs TACACS+**：RADIUS（開放標準、**UDP 1812/1813**、**只加密密碼**、合併 Auth+Authz、常用於 802.1X 網路存取）vs TACACS+（Cisco 開發／RFC 8907、**TCP 49**、**加密整個封包本文**、分離三個 A、支援**逐條指令授權**，常用於設備管理）。
4. 區分 awareness（讓人知道）與 training（正式教學）。
5. 門禁卡 + 密碼鎖 = physical access control，也是 MFA（have + know）。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| Multifactor authentication (MFA) | 多因素認證 | Authentication that uses at least two different categories: something you know, have or are. |
| Authentication | 認證 | The process of verifying a user's identity. |
| Authorization | 授權 | The process of controlling what an authenticated user is allowed to do. |
| Accounting | 記帳／稽核 | The process of recording the user's activities on the system. |
| RADIUS | RADIUS | An open-standard AAA protocol (UDP 1812/1813) that encrypts only the password and combines authentication and authorization. |
| TACACS+ | TACACS+ | A Cisco-developed AAA protocol (TCP 49, RFC 8907) that encrypts the entire packet body and separates AAA for per-command authorization. |
| Digital certificate | 數位憑證 | Proves the identity of its holder; issued and signed by a CA after the holder sends a CSR. |
| User awareness program | 使用者認知計畫 | Makes employees aware of potential security threats and risks. |
| User training program | 使用者訓練計畫 | A more formal program that teaches security policies, strong passwords and how to avoid threats. |
| Physical access control | 實體存取控制 | Allows only authorized users into protected areas such as network closets and data centers. |

## 記憶口訣

「**你是誰（認證）→ 你能幹嘛（授權）→ 你幹了啥（記帳）**」。
**T**ACACS+ 用 **T**CP 49、Cisco 專有；RADIUS 則是開放標準、用 UDP 1812／1813。

## Check-in

**Q1.** Assigning a role that allows an employee to read a report but prohibits modifying it belongs to which component of AAA?
A. Authentication　B. Authorization　C. Accounting　D. Availability

**Q2.** A data center door requires both a fingerprint scan and facial recognition to enter. Does this qualify as multifactor authentication (MFA)?
A. Yes, because two separate biometric scanners are used
B. No, because both factors belong to the same category ("something you are"); MFA requires at least two different categories
C. Yes, because biometrics automatically include "something you know"
D. No, because physical access control cannot use MFA

**Q3.** Which two statements accurately describe **TACACS+** compared to RADIUS? (Choose two.)
A. TACACS+ uses TCP port 49, whereas RADIUS uses UDP ports 1812 and 1813
B. TACACS+ encrypts only the password, whereas RADIUS encrypts the entire packet body
C. TACACS+ encrypts the entire packet body and separates Authentication, Authorization, and Accounting (enabling per-command authorization)
D. TACACS+ combines Authentication and Authorization into one exchange

<!-- AI-ONLY -->
**Q1 答案：B。** 中文大意：「依角色決定員工只能讀、不能改報表」屬 AAA 哪一項？控制已認證使用者「能做什麼」是 **Authorization（授權）**；驗證身分是 Authentication；記錄行為是 Accounting。
**Q2 答案：B。** 中文大意：門禁同時驗指紋與人臉算 MFA 嗎？不算；兩者都屬於 **something you are（生物辨識）**，MFA 必須從 know／have／are 三類中至少選兩類（例如門禁卡 have + 指紋 are）。
**Q3 答案：A、C。** 中文大意：比較 TACACS+ 與 RADIUS，哪兩項正確？（選兩個）TACACS+ 使用 **TCP 49**、**加密整個封包本文**並**分離三個 A** 以支援逐條指令授權（A、C 正確）；只加密密碼與合併 Auth+Authz 是 RADIUS 的特徵（B、D 講反了）。
<!-- /AI-ONLY -->

## 來源

- CCNA 200-301 v1.1 考綱 5.2（Security program elements）、5.4（Password policies & alternatives）、5.8（Differentiate authentication, authorization, and accounting concepts）— https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）
- Cisco RADIUS vs TACACS+ 比較（TCP 49 vs UDP 1812/1813、封包加密範圍、AAA 拆分與逐條指令授權）— https://www.cisco.com/c/en/us/support/docs/security-protocols/tacacs/1648-tacacsplus-vs-radius.html ；IETF RFC 8907（TACACS+）— https://www.rfc-editor.org/rfc/rfc8907 ；RFC 2865（RADIUS）— https://www.rfc-editor.org/rfc/rfc2865 （皆經 WebSearch 摘要確認，原文未直接開啟）。
