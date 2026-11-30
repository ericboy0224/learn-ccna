---
id: ch11-l01
title: 資安基本功：CIA 三角與四個關鍵詞
days: [48]
videos: [VvFuieyTTSw]
exam: [5.1]
xp: 10
---

# 資安基本功：CIA 三角與四個關鍵詞

╔═ 第 11 章 · 駭客攻防戰 ═╗

## 故事鉤子

清晨，封包城 NOC 的大螢幕突然跳出一行字：`I was here. — Hex`。沒有任何設備當機，沒有任何警報，只有這一行字，彷彿在說「我進來過了，你們卻沒發現」。Rooty 把咖啡杯放下，只說了一句：「先別慌，防守之前，先學會『講資安的話』。」

## 比喻

叮！把公司想成一間便利商店。

- 店裡的**後門鎖壞了**＝弱點（vulnerability）。
- 小偷手上的**一支鐵撬**＝可以利用弱點的工具（exploit）。
- 真的想闖進來的**那個小偷**＝威脅（threat）。
- 你**換新鎖、裝監視器、請保全**＝緩解措施（mitigation technique）。

鎖壞了但沒人想進來，不算出事；鐵撬放在工具箱，也不算出事。三者湊在一起才危險。（比喻在此為止：真實世界裡一個弱點常有很多種 exploit，threat 也不一定是「一個人」，可以是一種可能性。）

## 正式說明

**為什麼要資安？看 CIA 三角（CIA Triad）。** 這裡的 CIA 不是美國情報局：

| 字母 | 全名 | 意思 | 被打破的例子 |
|---|---|---|---|
| C | Confidentiality（機密性） | 只有被授權的人看得到資料 | 客戶名單被偷看 |
| I | Integrity（完整性） | 資料沒被未授權者竄改，是正確可信的 | 轉帳金額被偷改 |
| A | Availability（可用性） | 系統與網路在需要時能正常使用 | 官網被灌爆打不開 |

**四個關鍵詞（考綱 5.1 直接點名）：**

- **Vulnerability（弱點）**：任何可能危害 CIA 的潛在缺口。弱點本身不等於出事（房子有窗戶，窗戶就是弱點）。
- **Exploit（利用手段／漏洞利用）**：可以用來攻擊弱點的東西（程式、手法）。
- **Threat（威脅）**：弱點「有可能被利用」的潛在風險；例如想利用漏洞的駭客。
- **Mitigation technique（緩解措施）**：降低威脅的做法。要放在「所有可能被利用的地方」：PC、伺服器、交換器、路由器、防火牆，也包含實體：機櫃上鎖、機房門禁。

重點觀念：**沒有任何系統是 100% 安全**。你只能讓它更安全，不能保證不會出事；就算有最好的防毒，PC 中毒的機率也不是零。

```
   弱點 (vulnerability) + 利用手段 (exploit)
        │   threat = 弱點「可能被利用」的潛在性
        ▼ 若真的被利用
      CIA 受損
        ▲
        └── 緩解措施 (mitigation) 降低被利用的機率與傷害
```

## 考試會怎麼考

1. 給一段描述，問你它屬於 CIA 的哪一個。例如「官網打不開」是 **A**；「報價單被改」是 **I**。
2. 四個詞辨別：**threat** 是「弱點被利用的可能性」，不是弱點本身，也不是工具。
3. 陷阱：CIA 的 A 是 Availability，**不是** AAA 裡的 Authentication / Authorization / Accounting，兩個縮寫別混。
4. 「完全防止所有攻擊」的選項通常是錯的，因為沒有絕對安全。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| Confidentiality | 機密性 | Only authorized users can access the data. |
| Integrity | 完整性 | Data is not modified by unauthorized users; it is correct and authentic. |
| Availability | 可用性 | Systems and networks are operational and accessible to authorized users. |
| Vulnerability | 弱點 | A potential weakness that can compromise the CIA of a system or its information. |
| Exploit | 利用手段 | Something that can potentially be used to take advantage of a vulnerability. |
| Threat | 威脅 | The potential for a vulnerability to be exploited. |
| Mitigation technique | 緩解措施 | Something that protects against threats; it should be implemented everywhere a vulnerability can be exploited. |
| CIA triad | CIA 三角 | Confidentiality, Integrity and Availability: the foundation of security (not the Central Intelligence Agency). |

## 記憶口訣

「**機完可**」：機密性、完整性、可用性。
「**弱、利、威、緩**」：Vulnerability、Exploit、Threat、Mitigation，一個弱點、一把鐵撬、一個小偷、一把新鎖。

## Check-in

**Q1.** 客服系統被人灌爆，員工整天無法登入，這主要傷害了 CIA 的哪一項？

**Q2.** 「某個舊版軟體存在可被遠端執行程式碼的缺陷」，這句話描述的是 vulnerability、exploit 還是 threat？

**Q3.** 真假題：只要買了最好的防毒軟體，PC 被感染的機率就是零。

<!-- AI-ONLY -->
**Q1 答案**：Availability（可用性）。服務無法使用就是 A 被打破。
**Q2 答案**：vulnerability（弱點）。它是潛在缺陷；能利用它的程式才是 exploit；想利用它的人或可能性才是 threat。
**Q3 答案**：假。沒有系統是絕對安全，防毒只能降低機率。
<!-- /AI-ONLY -->
