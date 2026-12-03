---
id: ch11-l02
title: 常見攻擊類型地圖
days: [48]
videos: [VvFuieyTTSw]
exam: [5.1]
xp: 10
---

# 常見攻擊類型地圖

## 故事鉤子

Rooty 在白板上寫了一排詞：DoS、spoofing、MITM、phishing……Switchy 縮了縮脖子：「這麼多，我記不住啦！」Rooty：「不用背細節。先知道每種攻擊『打的是 CIA 的哪一塊』，剩下的本章後半會一個個擋掉。」

## 比喻

叮！想像城裡的郵局。

- **DoS**：有人用一萬封空白信塞滿櫃檯，真正的客人進不來。
- **Spoofing**：寄信人亂填別人的名字與地址。
- **MITM**：有人在你和朋友之間偷拆信，看完再封好送出，甚至改字。
- **Social engineering**：不撬鎖，直接打電話騙櫃員「我是局長，把鑰匙給我」。

（比喻在此為止：SYN flood 塞的是目標的 TCP 連線表，不是真的「信封」；ARP spoofing 也是改 ARP 表，不是拆信。）

## 正式說明

**1. DoS / DDoS（打可用性 A）**
- **DoS（Denial of Service，阻斷服務）**：讓合法使用者用不了服務。
- 例：**TCP SYN flood**。攻擊者狂送 SYN，目標回 SYN-ACK 後苦等最後的 ACK，卻永遠等不到，半開連線塞滿連線表，正常連線就進不來。攻擊者常會**偽造來源 IP**，所以 SYN-ACK 不會回到他自己身上。
- **DDoS（Distributed DoS，分散式）**：用大量被惡意程式感染的電腦（**botnet 殭屍網路**）同時發動攻擊，威力更大。

**2. Spoofing（偽造來源位址）**
- 偽造 IP 或 MAC。它是一大類手法，不是單一攻擊。
- 例：**DHCP exhaustion（耗盡）攻擊**。用大量偽造的來源 MAC 送 DHCP Discover，把 DHCP 位址池耗光，其他裝置就拿不到 IP，同時是 spoofing 也是 DoS。（第 11 章 DHCP snooping 會擋它。）

**3. Reflection / Amplification（反射與放大）**
- 攻擊者把封包的來源 IP 偽造成「受害者」，送給第三方「反射器」（例如 DNS、NTP 伺服器），反射器的回應就灌向受害者。
- 若攻擊者送出很小的請求、卻讓反射器回很大的回應，就叫 **amplification（放大）攻擊**。

**4. MITM（Man-in-the-Middle，中間人）—— 打 C 與 I**
- 攻擊者把自己塞在通訊雙方之間，偷看或修改資料。
- 例：**ARP spoofing / ARP poisoning**。受害者問「10.0.1.1 的 MAC 是誰？」，攻擊者稍等一下，在正牌回應**之後**也送一個 ARP Reply；若攻擊者的 Reply 最後到達，就會覆蓋受害者 ARP 表裡的條目，換成攻擊者的 MAC，流量就改道經過攻擊者。（Day 51 的 DAI 專門擋這個。）

**5. Reconnaissance（偵察）**
- 本身不算攻擊，是為攻擊蒐集情報：`nslookup` 查 IP、掃描開放埠、`whois` 查聯絡資訊。資訊多半是公開的。

**6. Malware（惡意軟體）**
| 類型 | 特徵 |
|---|---|
| Virus | 需要依附在「宿主程式」上，靠使用者分享／下載散播 |
| Worm | 不需宿主、不需使用者操作就能自己擴散，擴散本身就可能讓網路壅塞 |
| Trojan horse | 偽裝成正常軟體，靠使用者自己打開附件／下載 |

分類依據是**怎麼感染與散播**，不是感染後做什麼。

**7. Social engineering（社交工程，攻擊「人」）**
- **Phishing**：假冒銀行、電商的詐騙信，連到仿冒登入頁。
- **Spear phishing**：針對特定公司或人。**Whaling**：針對高階主管（捕鯨）。
- **Vishing**：用電話。**Smishing**：用簡訊。
- **Watering hole**：攻陷目標常去的網站，利用「信任」。
- **Tailgating**：跟在有權限的人後面溜進管制區。

**8. 密碼攻擊**
- 直接猜；**dictionary attack**（用常見字詞清單試）；**brute force**（窮舉所有組合，密碼越長越久）。

## 考試會怎麼考

1. 配對題：攻擊名稱 ↔ 描述（SYN flood、ARP spoofing、vishing、tailgating 等）。
2. 陷阱：**worm 不需要宿主程式，virus 需要**；Trojan 是偽裝。
3. 陷阱：spoofing 不一定是 DoS；ARP spoofing 打的是 C 和 I，**不是** A。
4. DHCP exhaustion 同時屬於 spoofing 與 DoS。
5. 情境：員工接到「我是 IT 部門，請告訴我密碼」的電話，是 vishing（社交工程）。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| DoS (Denial of Service) | 阻斷服務 | An attack that threatens the availability of a system. |
| DDoS (Distributed DoS) | 分散式阻斷服務 | A DoS launched from many infected hosts (a botnet) at the same time. |
| TCP SYN flood | SYN 洪水 | The attacker sends many SYN messages and never sends the final ACK, filling the target's TCP connection table. |
| Spoofing | 偽造來源 | Using a fake source address, such as a fake IP or MAC address; it is not a single kind of attack. |
| Amplification attack | 放大攻擊 | A reflection attack in which a small amount of attacker traffic triggers a large amount of traffic from the reflector to the target. |
| Man-in-the-middle (MITM) | 中間人攻擊 | The attacker sits between source and destination to eavesdrop on or modify traffic (C and I). |
| ARP spoofing / ARP poisoning | ARP 欺騙／中毒 | A spoofing attack that overwrites a victim's ARP entry with the attacker's MAC address. |
| Worm vs. virus | 蠕蟲與病毒 | A virus needs a host program; a worm is standalone and spreads on its own. |
| Trojan horse | 特洛伊木馬 | Harmful software disguised as legitimate software; it spreads through user interaction. |
| Social engineering | 社交工程 | Attacks that use psychological manipulation to make people reveal information or take an action. |

## 記憶口訣

「**D 打可用，M 打機完**」：DoS 打 Availability，MITM 打 Confidentiality + Integrity。
釣魚家族：**P**hishing 信、**V**ishing 電話、**S**mishing 簡訊、**W**haling 大魚。

## Check-in

**Q1.** An attacker infects thousands of hosts to form a botnet and directs them all to send TCP SYN packets simultaneously to a single web server. Which attack is this?
A. ARP poisoning　B. DDoS (Distributed Denial of Service)　C. Watering hole　D. Tailgating

**Q2.** Which two pillars of the CIA triad are primarily threatened by an ARP spoofing / man-in-the-middle (MITM) attack? (Choose two.)
A. Confidentiality　B. Integrity　C. Availability　D. Authentication

**Q3.** An attacker sends a spoofed bank email specifically targeted at the finance department of Company A. What is the most accurate term for this social engineering attack?
A. Vishing　B. Smishing　C. Spear phishing　D. Tailgating

<!-- AI-ONLY -->
**Q1 答案：B。** 中文大意：攻擊者感染大量主機組成殭屍網路，同時向單一網站發送 SYN 封包，這是什麼攻擊？由多台受感染主機（botnet）同時發動阻斷服務攻擊稱為 **DDoS**（打的是 Availability）。
**Q2 答案：A、B。** 中文大意：ARP spoofing／MITM 攻擊主要威脅 CIA 的哪兩項？（選兩個）中間人可竊聽（破壞 **Confidentiality**）與竄改封包內容（破壞 **Integrity**）。
**Q3 答案：C。** 中文大意：專門針對 A 公司財務部員工寄送的偽造銀行詐騙信，最精確的名稱是？針對特定組織或群體的釣魚信稱為 **Spear phishing**（若鎖定高階主管則是 whaling；電話是 vishing；簡訊是 smishing）。
<!-- /AI-ONLY -->

## 來源

- CCNA 200-301 v1.1 考綱 5.1（Threats, vulnerabilities, exploits, and mitigation techniques）— https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）
- 常見網路攻擊分類（DoS／DDoS、SYN flood、Spoofing、Reflection/Amplification、ARP poisoning MITM、Virus／Worm／Trojan、Social engineering）— 經 WebSearch 查詢 Cisco 資安文件摘要確認。
