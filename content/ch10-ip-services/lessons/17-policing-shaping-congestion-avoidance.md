---
id: ch10-l17
title: 限速與防塞車：Policing、Shaping、Tail Drop、RED/WRED
days: [46, 47]
videos: [H6FKJMiiL6E, 4vurfhVjcMM]
exam: [4.7]
xp: 10
---

# 限速與防塞車：Policing、Shaping、Tail Drop、RED/WRED

╔═ 第 10 章 · IP 服務中心 ═╗

## 故事鉤子

Rooty 打開流量圖，指著一條像心電圖一樣上下起伏的曲線：「每隔幾秒，全公司的傳輸速度一起掉到谷底，再一起衝到爆。像不像海浪？」你點點頭。他說：「這叫 **TCP global synchronization**。佇列一滿，所有人同時被丟包、同時踩煞車、又同時猛踩油門。」然後他又補一句：「還有，ISP 說我們買 300 Mbps，超過的他直接丟。你猜我們該怎麼辦？」

## 比喻

叮！Switchy 說：這一課有兩組比喻。

- **塞車防治**：高速公路交流道閘門。**Tail drop** 是車道塞滿後，後面的車直接撞上「禁止進入」的柵欄；**RED** 則是在快塞滿前，**隨機請幾輛車先下交流道**，不至於所有人同一時間急煞又同一時間猛衝。
- **Policing vs. Shaping**：水龍頭的出水量。**Policing** 像嚴格的守門員：超過配額的水**直接倒掉**。**Shaping** 像水塔：超過的水**先存著**，之後慢慢放。

> 比喻在此為止：真實的 shaping 緩衝區容量有限，存滿了一樣會丟；RED 也不是「請車下交流道」，被丟的是封包，TCP 偵測到之後才會自己減速重傳。

> 小鉤子：ISP 與客戶，誰該 police、誰該 shape？答案是「兩邊各做一個」。

## 正式說明

### 1. 佇列滿了：Tail Drop

出口佇列滿了，**新來的封包放不下就被丟掉**，叫 **tail drop**（尾端丟棄）。這不只讓封包遺失，還會引起更糟的連鎖反應：

**TCP global synchronization（TCP 全域同步）：**

1. TCP 用 **sliding window** 調整傳送速度：沒掉包就逐漸加速；一掉包就**減速**並重傳。
2. 佇列一滿，**所有** TCP 連線同時掉包 → **同時減速** → 鏈路使用率驟降（浪費）。
3. 大家發現網路空了，**同時加速** → 又塞滿 → 又 tail drop……
4. 結果：使用率像波浪，**過載、閒置、過載、閒置**輪流出現。

```
使用率
 100% │ ╱╲    ╱╲    ╱╲
      │╱  ╲  ╱  ╲  ╱  ╲   ← 全體同時加速/減速
  50% │    ╲╱    ╲╱
```

### 2. 防範：RED 與 WRED

- **RED（Random Early Detection）**：佇列用量超過某個**門檻**後，**提早、隨機**丟掉一些封包（只波及部分 TCP 流）。被丟的那些連線減速，其他照跑，就不會全體同步，使用率比較平穩。
- **WRED（Weighted RED）**：RED 的升級版，**依流量類別（如 DSCP）設定不同門檻**：低優先的先丟、高優先的晚丟。這正好對應 AF 的 **drop precedence**：AF13 比 AF11 更早被 WRED 丟掉。

重點對比：

| | Tail drop | RED | WRED |
|---|---|---|---|
| 何時丟 | 佇列**全滿**才丟 | 超過門檻**提早**隨機丟 | 超過門檻提早丟，**依類別**用不同門檻 |
| 會不會全域同步 | 會 | 緩解 | 緩解，且保護高優先 |
| 看優先級嗎 | 不看 | 不看 | **看** |

RED/WRED 是「丟棄」工具，**不是**轉送順序工具。（Cisco 文件：CBWFQ 類別預設就是 tail drop，除非你替該類別設定 WRED。）每個佇列內都可以搭配使用，防止該佇列塞滿。

### 3. Policing 與 Shaping：控制速率

兩者都是**限制流量速率**，用在「想讓速率低於介面實際最大值」時，例如客戶只買了 300 Mbps 的頻寬，但實體埠是 1 Gbps。

| | **Policing（監管）** | **Shaping（整形）** |
|---|---|---|
| 超過設定速率時 | **丟棄**封包（也可選擇改標記，CCNA 只要知道丟棄） | **先暫存在佇列**，之後再慢慢送（緩衝區滿了一樣會丟） |
| 對延遲的影響 | 不會增加延遲 | 會增加延遲（因為要緩衝） |
| 能容許突發嗎 | 可以，**burst** 大小可設定，短時間超速可放行 | 可平滑突發 |
| 套用方向 | **入方向或出方向** | 一般只用**出方向** |
| 輸出曲線 | 鋸齒、削平頂 | 圓滑 |

兩者都可以先用**分類**，對不同類別設不同速率。

**經典案例：**

```
[客戶 R1]──G0/0────────G0/0──[ISP R2]
 shaping 出方向 300M       policing 入方向 300M
```

ISP 說：「你買 300 Mbps，我在入口 **police** 到 300 Mbps，超過就丟。」客戶想：「超速會被丟，我自己在出口先 **shape** 到 300 Mbps，用緩衝取代丟包。」

## 指令與輸出

CCNA 不考設定，這裡讓你看到兩者在 policy-map 裡的樣子（與上一課同樣是 MQC）：

```
R1(config)# policy-map TO-ISP
R1(config-pmap)# class class-default
R1(config-pmap-c)# shape average 300000000
R1(config-pmap-c)# exit
R1(config-pmap)# exit
R1(config)# interface g0/0
R1(config-if)# service-policy output TO-ISP
```

```
R2(config)# policy-map FROM-CUSTOMER
R2(config-pmap)# class class-default
R2(config-pmap-c)# police cir 300000000 conform-action transmit exceed-action drop
R2(config-pmap-c-police)# exit
R2(config-pmap-c)# exit
R2(config-pmap)# exit
R2(config)# interface g0/0
R2(config-if)# service-policy input FROM-CUSTOMER
```

WRED 則寫在類別底下，例如（依 DSCP 區分丟棄門檻）：

```
R1(config-pmap-c)# random-detect dscp-based
```

> 提醒：上面的數字單位是 bps（300000000＝300 Mbps）；確切子指令與提示字元依 IOS 版本而異，考試只考觀念。

## 考試會怎麼考

1. **Tail drop 的壞處：** TCP global synchronization（不是 sliding window 本身，也不是 RED/WRED；後兩者是「解法」）。
2. **Policing 與 shaping 誰丟、誰存：** policing **drop**；shaping **buffer（delay）**。
3. **誰是出方向限定：** shaping 只做出方向；policing 入/出都可以。
4. **WRED 比 RED 好在哪：** 依流量類別（DSCP/優先級）有不同丟棄門檻。
5. **LLQ 的優先佇列怎麼避免吃光頻寬：** 搭配 policing。
6. 陷阱：RED/WRED 是**丟棄**機制，不是排程/轉送方法；`FIFO / CBWFQ / LLQ` 才是排隊與排程。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| tail drop | 尾端丟棄 | Packets are dropped when the queue is full and a new packet does not fit. |
| TCP global synchronization | TCP 全域同步 | All TCP flows slow down and speed up at the same time after tail drop, causing waves of congestion and underutilization. |
| RED (Random Early Detection) | 隨機早期偵測 | Randomly drops packets from some TCP flows once the queue passes a threshold, before it becomes full. |
| WRED (Weighted RED) | 加權隨機早期偵測 | RED with different drop thresholds per traffic class, so lower-priority traffic is dropped first. |
| drop precedence | 丟棄優先度 | The AF value y (1 to 3); a higher value means the packet is more likely to be dropped by WRED. |
| policing | 流量監管 | Drops (or re-marks) traffic that exceeds the configured rate, allowing a configurable burst. |
| shaping | 流量整形 | Buffers (delays) traffic that exceeds the configured rate and sends it later. |
| burst | 突發流量 | A short period in which traffic temporarily exceeds the configured rate. |
| CIR (Committed Information Rate) | 承諾資訊速率 | The average rate a policer or shaper allows. |

## 記憶口訣

- **「P 丟、S 存」**：**P**olicing **P**unish（丟）；**S**haping **S**tore（存）。
- 「**RED 提早紅燈，WRED 看身分亮燈**」：隨機提早丟 → 依類別提早丟。
- 全域同步＝「**一起煞、一起衝**」。

## Check-in

**Q1.** Which performance problem is commonly caused by tail drop on congested router queues?
- A. Queue starvation of LLQ traffic
- B. TCP global synchronization
- C. Broadcast storms
- D. Asymmetric routing

**Q2.** An enterprise subscribes to a 300 Mbps WAN link over a 1 Gbps Ethernet handoff. The ISP drops any inbound traffic exceeding 300 Mbps. Which QoS tool is the ISP using, and which tool should the enterprise apply outbound to avoid those drops?
- A. ISP uses shaping; enterprise uses policing
- B. ISP uses policing; enterprise uses shaping
- C. ISP uses WRED; enterprise uses FIFO
- D. ISP uses LLQ; enterprise uses policing

**Q3.** What is the key advantage of WRED over standard RED?
- A. WRED places voice traffic into a strict priority queue
- B. WRED applies different drop thresholds to different traffic classes (such as DSCP values)
- C. WRED buffers excess traffic instead of dropping it
- D. WRED works only on UDP flows

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：出口佇列滿溢發生 tail drop 時，常引發哪種效能問題？
**TCP global synchronization**：所有 TCP 連線同時掉包、同時減速，空出頻寬後又同時加速，造成頻寬使用率劇烈波浪起伏。

**Q2 答案：B。**
中文大意：企業買 300 Mbps 電路（實體 1 Gbps），ISP 在入口直接丟棄超額流量，ISP 用的是哪種工具？企業出口該做什麼避免被丟？
超過速率直接丟棄是 **policing**（ISP 入口）；企業在出口改做 **shaping**（超過 300 Mbps 先暫存緩衝再平滑送出，代價是略增延遲）。

**Q3 答案：B。**
中文大意：WRED 相較於標準 RED 的主要優勢是什麼？
WRED 會依流量類別（如 DSCP / AF drop precedence）設定不同丟棄門檻，先丟低優先封包、保護高優先流量。A 是 LLQ；C 是 shaping；D 錯，RED/WRED 正是為了讓 TCP 連線錯開減速而設計。

**答錯引導：** Q2 若把 policing 與 shaping 搞反，提醒口訣「P 丟（Policing Punish）、S 存（Shaping Store）」。
<!-- /AI-ONLY -->

## 來源

- Cisco IOS XE QoS Congestion Avoidance Configuration Guide（Tail drop、TCP global synchronization、WRED `random-detect dscp-based`）：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/qos_conavd/configuration/xe-3s/qos-conavd-xe-3s-book/qos-conavd-wred.html
- Cisco IOS XE QoS Policing and Shaping Configuration Guide（`police cir`、`shape average`）：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/qos_plcshp/configuration/xe-3s/qos-plcshp-xe-3s-book/qos-plcshp-oview.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 4.7）：https://learningnetwork.cisco.com/s/ccna-exam-topics
