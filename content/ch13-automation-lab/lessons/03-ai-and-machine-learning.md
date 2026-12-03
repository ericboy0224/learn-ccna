---
id: ch13-l03
title: AI 與 Machine Learning：會預測的網管、會寫字的網管
days: [59]
videos: [Fn_kAv35W5A]
exam: [6.4]
xp: 10
---

## 故事鉤子

凌晨三點，封包城的流量曲線突然多了一根怪尖刺。Rooty 還沒醒，Catalyst Center 的畫面上卻跳出一行字：「這不在平常的範圍內。」Switchy 拍桌：「叮！連機器都比我們早發現！」你得搞懂：這個會預測、會寫文章的東西，到底是怎麼來的？

## 比喻

叮！把 AI 想成「很會學的實習生」：
- **有監督學習（supervised learning）**：老師給你一疊「已標好答案」的考古題，你練到會。
- **無監督學習（unsupervised learning）**：老師丟給你一箱沒標籤的照片，你自己分堆（這堆像貓、那堆像狗），再由人幫每堆取名字。
- **強化學習（reinforcement learning）**：玩遊戲，做對得獎勵、做錯被扣分，慢慢摸出怎麼玩。
- **深度學習（deep learning）**：實習生的腦袋是一座多層的神經網路。

> 比喻在此為止：實習生會「理解」，模型只是從資料中統計出模式；模型的輸出也可能出錯（見後面的 hallucination），不能當成有判斷力的真人。

## 正式說明

### AI 與 ML 的關係

- **人工智慧（AI，Artificial Intelligence）**：用電腦模擬智慧（辨識模式、學習、決策、解決問題）。範圍很廣也很老，例如語音助理、推薦系統、自駕車、聊天機器人、下棋 AI。
- **機器學習（ML，Machine Learning）**：AI 的子集。讓電腦「從資料學習並自己進步」，不靠人寫死每一條規則。流程：輸入資料 → 訓練模型 → 用模型對新資料做預測/決策。
- 範圍由大到小：**AI ⊃ ML ⊃ Deep learning**。並非所有 AI 都用 ML。

### 四種學習方式

| 類型 | 資料 | 運作 | 優點 | 缺點 |
|---|---|---|---|---|
| **Supervised** | 有標籤 | 從「輸入 + 正確答案」學對應關係，再分類/預測新資料 | 標籤齊全時很準；容易理解 | 需要大量標籤資料（貴又慢）；只能輸出訓練時見過的標籤（只學過貓狗就認不出鳥） |
| **Unsupervised** | 無標籤 | 自行找出分群、結構、關係 | 不需標籤；能挖出人沒注意到的模式 | 結果需要人解讀、命名；準確度可能不如 supervised |
| **Reinforcement** | 與環境互動 | Agent 採取行動，得到 reward/penalty，逐步最大化成果；例：自駕車、遊戲 AI、機器人 | 能學會難以手寫的複雜行為；適應動態環境 | 耗時耗運算；獎勵設計不好會只顧短期利益 |
| **Deep learning** | 大量資料，尤其非結構化（圖片、聲音、文字） | 多層人工神經網路（artificial neural network；輸入層、多個隱藏層、輸出層）模仿大腦；可用上面三種方式訓練 | 影像辨識、NLP（Natural Language Processing，自然語言處理）等表現頂尖 | 吃資源；像「黑盒子」，難解釋為何這樣判斷 |

補充：還有 **semi-supervised**（混合有標籤與無標籤資料），但 CCNA 重點是上面四種。

### Predictive AI vs Generative AI

| | 預測式 AI（Predictive AI） | 生成式 AI（Generative AI） |
|---|---|---|
| 做什麼 | 分析歷史資料，預測未來結果/趨勢 | 學習既有資料的模式，**創造新內容**（文字、圖片、音訊、影片） |
| 例子 | 異常偵測、天氣預報、預測病情 | ChatGPT、Gemini（文字，屬大型語言模型 **LLM**，Large Language Model）、Midjourney、DALL-E（圖片） |
| 風險/限制 | 需要大量高品質歷史資料；未來與過去差太多就會失準 | 濫用（deepfake、抄襲）、版權問題、輸出品質取決於訓練資料、**幻覺（hallucination）**：一本正經胡說 |

兩者最強大的版本多半靠 deep learning，但不是硬性條件（較簡單的模型可用其他 ML 方法）。

### 在網路上的應用

**Predictive AI**
- **流量預測**：預測壅塞，提醒你加頻寬（例如用 EtherChannel 把多條實體鏈路綁成一條邏輯鏈路來增加頻寬）或調整 QoS（Quality of Service）。
- **資安威脅偵測**：發現異常，預測攻擊正在發生。
- **預測性維護（predictive maintenance）**：事先預測硬體故障，先換再壞。

**Generative AI**
- 自動產生網路**文件**、依需求產生**設定**、提供**網路設計**建議、協助**排錯**（貼 log 問原因）、產生自動化 **script**（例如 Python）。
- 提醒：務必先驗證再套用，AI 會幻覺，不能盲目貼進正式網路。

### Cisco Catalyst Center 的 AI 功能

Catalyst Center 前身叫 **DNA Center**（Digital Network Architecture Center）。以下功能屬於 Cisco 產品的實務應用範例（考綱 6.4 著重 AI／ML 通用概念，了解這些功能有助連結實務）：

- **AI Network Analytics**：用雲端 ML 建立網路的動態**基準行為（baseline）**，知道什麼叫「正常」，也能與匿名同業基準比較（peer comparison），提供優化建議並偵測基準以外的**異常（anomaly）**。
- **機器推理引擎（Machine Reasoning Engine，MRE）**：內建於 Catalyst Center 的專家系統與自動化排錯工具，用 AI 做**根因分析（root-cause analysis）**，提供一鍵修復（remediation）流程，縮短當機時間。
- **AI Endpoint Analytics**：彙整多重遙測資料並用 ML 分群，辨識與分類連網的終端設備（endpoint，特別是 IoT 設備），可整合 Cisco ISE（Identity Services Engine）做自動 profiling、信任評分與群組安全政策分段。
- **AI 強化的無線電資源管理（AI-Enhanced RRM，Radio Resource Management）**：Wi-Fi 專用，以全網視角動態模擬並調整 AP 的無線設定：動態頻道分配（DCA）、傳輸功率控制（TPC）、平衡 AP 負載與覆蓋。

## 考試會怎麼考

1. **哪種 ML 模仿人腦？** Deep learning（人工神經網路）。
2. **分類配對**：有標籤 = supervised；無標籤找分群 = unsupervised；獎勵/懲罰 = reinforcement。
3. **Predictive vs Generative**：預測未來/異常偵測 = predictive；產生新文字/圖片/設定/script = generative。
4. **MRE 是做根因分析的**（不是做 baseline 的，baseline 是 AI Network Analytics）。
5. 陷阱：「predictive 或 generative AI 一定要用 deep learning」是錯的；「supervised 適合找隱藏模式」是錯的（那是 unsupervised）；「supervised 與 unsupervised 不能互補」是錯的（semi-supervised 就是結合）。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| AI / machine learning (ML) | 人工智慧／機器學習 | ML is a subset of AI that lets computers learn from data and improve without explicit programming. |
| supervised learning | 有監督學習 | A model is trained on labeled data to classify or predict new data. |
| unsupervised learning | 無監督學習 | A model is trained on unlabeled data to find patterns, relationships or groupings on its own. |
| reinforcement learning | 強化學習 | An agent learns by interacting with an environment and receiving rewards or penalties. |
| deep learning | 深度學習 | A subset of ML that uses multi-layered artificial neural networks inspired by the human brain. |
| predictive AI | 預測式 AI | AI that analyzes historical data to predict future outcomes or trends. |
| generative AI | 生成式 AI | AI that learns patterns from existing data to create new content; its output can contain hallucinations. |
| Machine Reasoning Engine (MRE) | 機器推理引擎 | A Catalyst Center feature that uses AI to perform root-cause analysis and suggest or take corrective actions. |

## 記憶口訣

**「師、無師、獎懲、深層」** → Supervised 有答案、Unsupervised 沒答案自己分、Reinforcement 看獎懲、Deep 看層數。
預測看**過去**，生成造**新的**。

## Check-in

**Q1.** A machine learning model is given a large set of unlabeled network traffic logs and automatically groups similar traffic patterns into clusters for engineers to inspect. Which type of machine learning is this?
A. Supervised learning
B. Unsupervised learning
C. Reinforcement learning
D. Rule-based static filtering

**Q2.** Which task is an example of generative AI in network operations?
A. Predicting which uplink will become congested next week based on historical traffic
B. Drafting a Cisco IOS configuration or Python automation script from a text prompt
C. Predicting when a switch power supply is likely to fail
D. Detecting an anomalous login outside normal baseline hours

**Q3.** Which Cisco Catalyst Center feature uses AI to perform root-cause analysis and guide or automate remediation workflows?
A. AI Endpoint Analytics
B. AI-Enhanced RRM
C. Machine Reasoning Engine (MRE)
D. AI Network Analytics baseline

<!-- AI-ONLY -->
**Q1 答案：B。** 中文大意：模型收到大量無標籤的流量紀錄並自行分群，屬於哪種機器學習？無標籤、自行尋找模式與分群是 unsupervised learning。A 需要已標記答案的資料；C 是透過與環境互動取得獎勵／懲罰學習；D 不是機器學習。
**Q2 答案：B。** 中文大意：哪一項是生成式 AI（generative AI）在網路維運中的應用？依提示產生新內容（設定檔、文件、script）屬於 generative AI（上線前務必人工驗證以避免 hallucination）。A、C（預測性維護）、D 皆為依據歷史資料做預測或異常偵測，屬於 predictive AI。
**Q3 答案：C。** 中文大意：Catalyst Center 哪個功能用 AI 做根因分析並提供修復流程？答案是 Machine Reasoning Engine（MRE）。A 負責終端辨識與分類；B 負責 Wi-Fi 頻道與功率最佳化；D 負責動態 baseline 與異常偵測。
<!-- /AI-ONLY -->

## 來源

- CCNA 200-301 v1.1 考綱 6.4（Explain AI (generative and predictive) and machine learning in network operations）— https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）
- Cisco Catalyst Center AI 功能（AI Network Analytics、Machine Reasoning Engine、AI Endpoint Analytics、AI-Enhanced RRM）— 經 WebSearch 查詢 Cisco Catalyst Center 官方文件與 Cisco Live 簡報摘要（https://www.cisco.com/c/en/us/products/cloud-systems-management/catalyst-center/index.html ，原始頁面未直接開啟）。
