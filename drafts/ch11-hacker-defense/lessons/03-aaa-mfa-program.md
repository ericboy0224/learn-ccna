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

**強密碼原則**：至少 8 字元（越長越好）、大小寫混用、字母加數字、包含特殊字元，並定期更換。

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

企業通常用 **AAA 伺服器**（Cisco 的產品叫 **ISE**，Identity Services Engine）來集中處理，常見協定：

| 協定 | 標準 | 傳輸層與埠 |
|---|---|---|
| **RADIUS** | 開放標準 | UDP 1812 與 1813 |
| **TACACS+** | Cisco 專有 | TCP 49 |

**資安計畫（Security Program）三要素**：
- **User awareness（使用者認知）**：讓員工知道有哪些威脅，例如公司寄出無害的假釣魚信，點了的人會收到提醒。
- **User training（使用者訓練）**：比較正式，例如新人訓練、定期課程，教資安政策與如何設強密碼。
- **Physical access control（實體存取控制）**：只讓授權者進機房、網路機櫃，例如刷卡 + 指紋的門禁（have + are）。門禁卡可集中撤銷權限。

## 考試會怎麼考

1. 把行為分類成 authentication / authorization / accounting：指派角色與限制能開哪個檔是 **authorization**；記錄登入時間是 **accounting**。
2. MFA 陷阱：必須是**不同類別**。
3. RADIUS（UDP 1812/1813、開放標準）vs TACACS+（TCP 49、Cisco 專有）。
4. 區分 awareness（讓人知道）與 training（正式教學）。
5. 門禁卡 + 密碼鎖 = physical access control，也是 MFA（have + know）。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| Multifactor authentication (MFA) | 多因素認證 | Authentication that uses at least two different categories: something you know, have or are. |
| Authentication | 認證 | The process of verifying a user's identity. |
| Authorization | 授權 | The process of controlling what an authenticated user is allowed to do. |
| Accounting | 記帳／稽核 | The process of recording the user's activities on the system. |
| RADIUS | RADIUS | An open-standard AAA protocol that uses UDP ports 1812 and 1813. |
| TACACS+ | TACACS+ | A Cisco-proprietary AAA protocol that uses TCP port 49. |
| Digital certificate | 數位憑證 | Proves the identity of its holder; issued and signed by a CA after the holder sends a CSR. |
| User awareness program | 使用者認知計畫 | Makes employees aware of potential security threats and risks. |
| User training program | 使用者訓練計畫 | A more formal program that teaches security policies, strong passwords and how to avoid threats. |
| Physical access control | 實體存取控制 | Allows only authorized users into protected areas such as network closets and data centers. |

## 記憶口訣

「**你是誰（認證）→ 你能幹嘛（授權）→ 你幹了啥（記帳）**」。
**T**ACACS+ 用 **T**CP 49、Cisco 專有；RADIUS 則是開放標準、用 UDP 1812／1813。

## Check-in

**Q1.** 「依角色決定員工只能讀、不能改某份報表」屬於 AAA 的哪一個 A？

**Q2.** 指紋加臉部辨識算 MFA 嗎？為什麼？

**Q3.** 哪個 AAA 協定是 Cisco 專有、使用 TCP 49？

<!-- AI-ONLY -->
**Q1**：Authorization。
**Q2**：不算。兩者都是 something you are，必須來自至少兩個不同類別（例如指紋 + PIN）。
**Q3**：TACACS+。
<!-- /AI-ONLY -->
