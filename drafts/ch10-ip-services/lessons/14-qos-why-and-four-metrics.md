---
id: ch10-l14
title: QoS 入門：為什麼要插隊？頻寬、延遲、Jitter、Loss
days: [46]
videos: [H6FKJMiiL6E]
exam: [4.7]
xp: 10
---

# QoS 入門：為什麼要插隊？頻寬、延遲、Jitter、Loss

╔═ 第 10 章 · IP 服務中心 ═╗

## 故事鉤子

NAT 搞定之後，客服部衝進機房：「有人在下載檔案的時候，我們的網路電話就變成機器人，聲音一頓一頓的！」Rooty 瞄了一眼流量圖：「平均用量看起來沒滿啊，可是尖峰時刻，電話封包和檔案封包擠在同一條路上。」他轉頭看你：「該來認識 **QoS** 了，讓重要的封包有『專用車道』。」

## 比喻

叮！Switchy 說：QoS 像「機場的快速通關」。所有旅客（封包）都走同一座機場（同一條鏈路）。平常人不多，大家隨便走；一到假日爆滿，頭等艙、救護人員、趕飛機的旅客可以走專用通道。QoS 不是把機場擴建（加頻寬），而是**決定誰先走、誰可以等**。

> 比喻在此為止：機場靠人工查驗身分，路由器則是看封包上的標記（或 ACL 等條件）來分類；而且 QoS 只在**壅塞**時才看得出差別，塞不下的低優先流量一樣可能被丟掉。

> 小鉤子：電話封包要的是「快」，還是「量大」？答案出乎意料，等一下你會看到「頻寬」跟「延遲」是兩回事。

## 正式說明

**為什麼現代網路需要 QoS？**

- 以前：語音走電話網（**PSTN**，公用交換電話網，又叫 POTS），資料走 IP 網，兩邊互不擠。
- 現在：**融合網路（converged network）**。IP 電話、視訊會議、網頁、檔案下載全擠在同一個 IP 網路。網路空閒時沒事；**塞車（congestion）**時，對延遲敏感的語音/視訊就會被拖垮。

**QoS（Quality of Service，服務品質）**：一組工具，讓網路設備對**不同封包給予不同待遇**，高優先級的先處理，低優先級的等一下。

QoS 管的四個特性：

| 特性 | 意思 | 白話 |
|---|---|---|
| **Bandwidth（頻寬）** | 鏈路總容量，單位 bps（kbps、Mbps、Gbps） | 路有幾線道；QoS 可替某類流量**保留**一部分（例：語音 20%、重要業務 30%、其他 50%） |
| **Delay（延遲）** | 封包從 A 到 B 花的時間。**one-way delay**（單程）或 **two-way / round-trip**（來回） | 路有多遠、塞多久 |
| **Jitter（抖動）** | **同一個應用**的封包，**單程延遲的變化量**（有的 10 ms、有的 100 ms，就是 jitter 大） | 公車有時 5 分鐘到、有時 30 分鐘到 |
| **Loss（遺失率）** | 送出的封包中**沒到達**的百分比 | 信寄丟了幾封 |

遺失的原因：線路品質差，或是設備**佇列（queue）滿了**，只好丟掉放不下的封包。

**互動式語音的建議門檻（考試常出）：**

| 指標 | 建議值 |
|---|---|
| One-way delay | **≤ 150 ms** |
| Jitter | **≤ 30 ms** |
| Loss | **≤ 1 %** |

IP 電話內建 **jitter buffer**（抖動緩衝區）用固定延遲把不規則的抵達時間「撫平」；但 jitter 太大會撐爆 buffer，聲音就會破碎。

**為什麼語音在乎的是 delay/jitter/loss，不是頻寬？** 一通語音只佔很小的頻寬，但它**很怕等**；檔案下載相反，吃頻寬但慢一點無所謂。

### IP 電話與 PoE（暖身）

**IP phone** 用 **VoIP（Voice over IP）**，把聲音裝進 IP 封包。IP 電話內部其實有個迷你 **3 埠交換器**：一個埠接上游交換器、一個埠接 PC、一個埠連電話本身。所以桌上只要拉**一條線**，PC 接電話、電話接交換器，省一半交換器埠。

IP 電話需要電，但桌面不一定有插座，所以用 **PoE（Power over Ethernet，乙太網路供電）**：同一條網路線同時傳資料和送電。

- **PSE（Power Sourcing Equipment）**：供電方，通常是交換器。
- **PD（Powered Device）**：受電設備，如 IP 電話、IP 攝影機、無線 AP。
- 供電前，PSE 會先送很微弱的訊號偵測對方要不要電、要多少，避免燒掉不需要供電的設備；**power policing** 則防止 PD 吃超過協商的電力。

| 標準 | 別名 | PSE 最大輸出 / PD 可得功率 |
|---|---|---|
| Cisco ILP | Cisco 私有（inline power） | 約 7 W（PSE） |
| 802.3af | PoE（Type 1） | 15.4 W（PSE）／ 12.95 W（PD） |
| 802.3at | PoE+（Type 2） | 30 W（PSE）／ 25.5 W（PD） |
| 802.3bt | Type 3 / Type 4 | Type 3：60 W（PSE）／ 51 W（PD）；Type 4：90 W（PSE）／ 71.3 W（PD） |
| UPoE / UPoE+ | Cisco 私有 | 60 W（UPoE）／ 90 W（UPoE+） |

> PoE 的表不用死背，要懂**概念**：誰供電（PSE）、誰收電（PD）、同一條線傳資料與電力。

## 指令與輸出

PoE 設定不是 CCNA 考點，但認識 power policing 的指令有助於理解它的用途：

```
SW1(config)# interface g0/0
SW1(config-if)# power inline police
```

- `power inline police`＝`power inline police action err-disable`：PD 吃電超標時，埠被 **err-disable**（並送 syslog），要 `shutdown` 再 `no shutdown` 才能恢復。
- `power inline police action log`：只記 log 並**重啟**介面（PD 斷電重開、重新協商），不 err-disable。

```
SW1# show power inline police g0/0
```

（輸出會看到目前供電量，以及 Action 是 `errdisable` 或 `log`；欄位版面依平台而異。）

## 考試會怎麼考

1. **三個語音門檻**：delay ≤ 150 ms、jitter ≤ 30 ms、loss ≤ 1 %。常出「選三個」題，別把 jitter 當成 150。
2. **Jitter 的定義**：不是「延遲高」，而是「延遲**變化**大」。
3. **QoS 管哪四個特性**：bandwidth、delay、jitter、loss。
4. **融合網路**：語音/視訊/資料共用同一個 IP 網路；沒塞車時不需要 QoS，**塞車時**才看得出差別。
5. 陷阱：QoS **不會**憑空增加頻寬，它只是決定誰先走；且 **QoS 本身不是 CoS**，CoS 只是 QoS 工具箱裡 802.1Q 標籤上的一個欄位（下一堂講）。
6. **PoE 的 PSE / PD** 角色別弄反；`power inline police` 預設動作是 **err-disable**。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| QoS (Quality of Service) | 服務品質 | A set of tools that gives different treatment to different types of traffic. |
| converged network | 融合網路 | A single IP network that carries voice, video and data traffic. |
| bandwidth | 頻寬 | The capacity of a link, measured in bits per second. |
| one-way delay | 單程延遲 | The time it takes a packet to travel from source to destination. |
| jitter | 抖動 | The variation in one-way delay between packets of the same application. |
| loss | 封包遺失率 | The percentage of sent packets that do not reach their destination. |
| jitter buffer | 抖動緩衝區 | A buffer in an IP phone that adds a fixed delay to smooth out variation in packet arrival time. |
| PoE (Power over Ethernet) | 乙太網路供電 | Power Sourcing Equipment (PSE) supplies power to a Powered Device (PD) over the same Ethernet cable that carries data. |
| power inline police | PoE 電力監管 | Interface command that err-disables the port when a PD draws more power than allocated (default action). |

## 記憶口訣

- 語音三關：**1-30-150**。**1**% loss、**30** ms jitter、**150** ms delay（數字由小到大，剛好依序是 loss、jitter、delay）。
- **Jitter = 抖**，抖的是「延遲」不是「頻寬」。

## Check-in

**Q1.** Which three performance thresholds are recommended for interactive VoIP voice traffic? (Choose three.)
- A. One-way delay ≤ 30 ms
- B. One-way delay ≤ 150 ms
- C. Jitter ≤ 30 ms
- D. Jitter ≤ 150 ms
- E. Packet loss ≤ 1%
- F. Packet loss ≤ 10%

**Q2.** Two consecutive packets from the same voice call arrive with one-way delays of 10 ms and 100 ms. Which QoS metric is experiencing severe degradation?
- A. Bandwidth
- B. Jitter
- C. Throughput
- D. Duplex

**Q3.** The egress queue on router interface `G0/2` fills up during congestion and drops newly arriving packets. Which QoS characteristic is directly impacted by these drops?
- A. Loss
- B. Bandwidth capacity
- C. MTU
- D. Serialization speed

<!-- AI-ONLY -->
**Q1 答案：B、C、E。**
中文大意：互動式 VoIP 語音流量建議符合哪三個效能門檻？（複選三項）
記憶口訣「1-30-150」：loss ≤ 1%、jitter ≤ 30 ms、one-way delay ≤ 150 ms。

**Q2 答案：B。**
中文大意：同通電話的連續兩個封包單程延遲分別為 10 ms 與 100 ms，哪個 QoS 指標嚴重惡化？
延遲的「變化量」忽大忽小就是 **jitter（抖動）**；jitter 太大會撐爆 IP 電話的 jitter buffer，造成語音斷續。

**Q3 答案：A。**
中文大意：介面 `G0/2` 出口佇列滿溢而丟棄新封包，直接影響哪一項 QoS 特性？
佇列滿溢導致封包被丟棄（tail drop），直接造成 **loss（封包遺失）**。（排隊本身也會增加 delay 與 jitter，但丟棄直接對應 loss。）

**答錯引導：** Q1 若把 30 ms 跟 150 ms 記反，提醒口訣「1-30-150：loss、jitter、delay，數字由小到大！」
<!-- /AI-ONLY -->

## 來源

- IEEE 802.3af / 802.3at / 802.3bt Power over Ethernet Standards & Cisco Catalyst 9000 PoE Configuration Guide（802.3af 15.4 W / 12.95 W、802.3at 30 W / 25.5 W、802.3bt 60 W / 51 W 與 90 W / 71.3 W）：https://www.cisco.com/c/en/us/td/docs/switches/lan/c9000/infra/poe/poe-configuration-guide/g-poe/c-poe.html
- Cisco Enterprise QoS Solution Reference Network Design (SRND) Guide（VoIP 門檻：one-way delay ≤ 150 ms、jitter ≤ 30 ms、loss ≤ 1%）：https://www.cisco.com/c/en/us/td/docs/solutions/Enterprise/WAN_and_MAN/QoS_SRND/QoS-SRND-Book.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 4.7）：https://learningnetwork.cisco.com/s/ccna-exam-topics
