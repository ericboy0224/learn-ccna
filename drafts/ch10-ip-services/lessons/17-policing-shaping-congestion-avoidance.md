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

**Q1.** Tail drop 引發哪個 TCP 現象？一句話描述它。

**Q2.** 客戶跟 ISP 簽 300 Mbps，ISP 在入口把超過的流量直接丟掉。這是 policing 還是 shaping？客戶端為了避免被丟，該在出口做什麼？

**Q3.** 選擇：RED 與 WRED 的差別是？A. WRED 把重要封包放到嚴格優先佇列　B. WRED 依流量類別設定不同的丟棄門檻　C. RED 會 buffer 超額流量　D. RED 只用在 UDP

<!-- AI-ONLY -->
**A1.** TCP global synchronization：佇列滿 → 所有 TCP 連線同時掉包、同時減速，之後又同時加速，使用率呈波浪（過載/閒置交替）。

**A2.** ISP：policing（超過就 drop）。客戶：在出口做 shaping（超過 300 Mbps 的流量先緩衝而不是被丟，代價是增加延遲）。

**A3.** B。A 是 LLQ 的描述；C 是 shaping；D 錯，RED 的設計目的正是讓 TCP 連線提早減速，並不是只用在 UDP。
<!-- /AI-ONLY -->

## 來源

- 逐字稿：H6FKJMiiL6E（tail drop、TCP global synchronization、RED/WRED）、4vurfhVjcMM（AF drop precedence、policing vs shaping、300 Mbps 範例）。
- Cisco QoS Congestion Management Overview（CBWFQ 預設 tail drop、LLQ 壅塞時 police）：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/qos_conmgt/configuration/xe-3s/qos-conmgt-xe-3s-book/qos-conmgt-oview.html
