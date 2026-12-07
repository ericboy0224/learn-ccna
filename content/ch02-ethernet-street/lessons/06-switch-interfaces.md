---
id: ch02-l06
title: 交換器介面：speed、duplex、狀態與錯誤計數器
days: [9]
videos: [cCqluocfQe0, rzDb5DoBKRk]
exam: [1.4, 1.3]
xp: 10
---

## 故事鉤子

乙太街有條線路時快時慢，網管抱怨：「明明連得上，卻慢得像烏龜。」Switchy 檢查接線後吐出一句：「叮！線沒壞，是兩邊『講話的方式』對不上。」今天要學的是 Layer 1 的細節：速度、單雙工、狀態與錯誤。

## 比喻

叮！**Duplex（雙工）就像對講機與電話的差別**：

- **Half duplex（半雙工）**＝對講機，一次只能一個人講，要說「over」才能換人；
- **Full duplex（全雙工）**＝電話，兩邊同時講同時聽。

**Hub（集線器）**是把所有人塞在同一間房的擴音器：同時開口就會「撞聲」＝**collision**。**Switch** 則是給每個人一條專線，不再撞聲。

## 正式說明

**Speed 與 Duplex**

- Speed：10 / 100 / 1000 Mbps（Mb/s）。Duplex：`full`、`half`。
- Cisco 交換器與路由器的乙太網路介面預設 `speed auto`、`duplex auto`，會與對端 **autonegotiation（自動協商）**，選雙方都支援的最高速度與 full duplex。
- 自動協商後的值在 `show interfaces status` 顯示為 `a-full`、`a-100`（`a-` = auto）。手動設定後則只顯示 `full`、`100`。

**對端沒做 autonegotiation 時（本機仍是 auto）**

| 項目 | 規則 |
|---|---|
| Speed | 本機可以偵測（sense）對端使用的速度 |
| Duplex | 無法偵測；速度為 10 或 100 → 預設 **half**；速度 ≥ 1000 → **full** |

所以「對端手動 100/full、本機 auto」會變成本機 100/**half**，造成 **duplex mismatch**（雙工不一致）：full 的一端不等人就傳，half 的一端因此偵測到碰撞（常見是 late collision）；兩端都會出現錯誤與重送，效能變差。

> 補充：1000BASE-T（銅線 Gigabit）依標準必須使用 autonegotiation，所以「對端手動、本機 auto」的 duplex 猜測問題實務上只出現在 10／100 Mbps 介面。**最佳做法：兩端都 auto，或兩端手動且設成一樣。**

**Hub、Collision domain 與 CSMA/CD**

- Hub 是 Layer 1 的 repeater，收到什麼就從其他埠轉出去；全部設備共用一個 **collision domain**（碰撞網域），必須 half duplex。
- **CSMA/CD**（Carrier Sense Multiple Access with Collision Detection，載波偵測多重存取／碰撞偵測）：傳送前先聽線路是否閒置；如果仍然撞了，發 jam signal，各自隨機等待一段時間再重送。
- Switch 的**每個埠各自是一個 collision domain**，現代網路都可以用 full duplex，不需要 CSMA/CD。有 collision 通常代表設定出問題。
- 不要混淆：CSMA/**CA**（Collision Avoidance）是無線網路用的。

**介面狀態**

| 看哪裡 | 值 | 意思 |
|---|---|---|
| `show ip interface brief`（Status/Protocol） | up/up | 正常 |
| | down/down | 沒接線或對端沒啟用 |
| | administratively down/down | 被 `shutdown` |
| `show interfaces status`（Status） | connected | 正常連線 |
| | notconnect | 沒有連接設備 |
| | disabled | 被 `shutdown`（等同 administratively down） |

交換器介面預設**不是** `shutdown`，接上就 up/up；路由器介面預設 shutdown。因此**沒用到的交換器埠要手動 shutdown**（安全考量）。

**介面錯誤計數器**（`show interfaces <介面>` 下方；路由器與交換器相同）：

| 計數器 | 意思 |
|---|---|
| runts | 小於最小 frame 64 bytes 的 frame |
| giants | 超過最大 frame 大小（標準 Ethernet 為 1518 bytes）的 frame；實際門檻依介面 MTU／是否有 VLAN tag 而定，考試以「過大的 frame」理解 |
| CRC | FCS 檢查失敗的 frame（線路品質、duplex mismatch 都可能造成） |
| frame | 格式不合法的 frame |
| input errors | 以上等計數的總和 |
| output errors | 想送出但失敗的 frame |

## 指令與輸出

```
SW1#configure terminal
SW1(config)#interface fastethernet 0/1
SW1(config-if)#speed 100
SW1(config-if)#duplex full
SW1(config-if)#description ## to R1 ##
SW1(config-if)#exit
SW1(config)#interface range fastethernet 0/5 - 12
SW1(config-if-range)#description ## not in use ##
SW1(config-if-range)#shutdown
SW1(config-if-range)#end
SW1#show interfaces status

Port      Name               Status       Vlan       Duplex  Speed Type
Fa0/1     ## to R1 ##        connected    1            full    100 10/100BaseTX
Fa0/2     ## to SW2 ##       connected    1          a-full  a-100 10/100BaseTX
Fa0/3     ## to PC3 ##       connected    1          a-full  a-100 10/100BaseTX
Fa0/4     ## to PC4 ##       connected    1          a-full  a-100 10/100BaseTX
Fa0/5     ## not in use ##   disabled     1            auto   auto 10/100BaseTX
Fa0/6     ## not in use ##   disabled     1            auto   auto 10/100BaseTX
```

可以選不連續的介面：`interface range f0/5 - 6 , f0/9 - 12`（注意連字號與逗號前後都有空格）。

看錯誤計數器（節錄）：

```
SW1#show interfaces fastethernet 0/1
FastEthernet0/1 is up, line protocol is up (connected)
  Hardware is Fast Ethernet, address is 0c2f.b011.1301 (bia 0c2f.b011.1301)
  Description: ## to R1 ##
  Full-duplex, 100Mb/s, media type is 10/100BaseTX
  ...
     2185 packets input, 261952 bytes, 0 no buffer
     Received 1203 broadcasts (1194 multicasts)
     0 runts, 0 giants, 0 throttles
     3 input errors, 3 CRC, 0 frame, 0 overrun, 0 ignored
  ...
     0 output errors, 0 collisions, 1 interface resets
```

錯誤計數器看 `show interfaces <介面>`；Catalyst 交換器另有 `show interfaces counters errors` 可一次列出各埠的錯誤。

## 考試會怎麼考

1. **Duplex mismatch 的結果是 collisions（常為 late collision）、CRC 錯誤與效能變差**，不會自動修正，也不會變快。
2. **對端關閉 autonegotiation、本機 auto**：速度能偵測、duplex 只能猜——10/100 → half。例：對端 100/full → 本機 100/half（不一致）。
3. **`administratively down` 與 `down/down` 不一樣**：前者是 shutdown，後者是沒接線。
4. **看計數器要用 `show interfaces`**，`show ip interface brief`、`show interfaces status` 都沒有錯誤計數器。
5. 陷阱：「runts、giants、CRC」是錯誤；broadcasts 是正常流量，不是錯誤。CSMA/CD 用在有線 half duplex，CSMA/CA 是無線。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| Duplex (half / full) | 雙工 | Half duplex cannot send and receive at the same time; full duplex can. |
| Autonegotiation | 自動協商 | The process in which two neighbors agree on the best common speed and duplex. |
| Duplex mismatch | 雙工不一致 | One side is full duplex and the other half, causing collisions and poor performance. |
| Hub | 集線器 | A Layer 1 repeater that floods every signal out of all other ports. |
| Collision domain | 碰撞網域 | A group of devices whose frames can collide with each other. |
| CSMA/CD | 載波偵測多重存取／碰撞偵測 | The half-duplex mechanism: listen first, and after a collision send a jam signal and wait a random time. |
| notconnect / connected / disabled | 介面狀態 | Statuses in show interfaces status: no device attached / working / shut down. |
| Runt / Giant / CRC | 過小／過大／CRC 錯誤 | Frames smaller than the 64-byte minimum, frames larger than the maximum size, and frames that fail the FCS check. |

## 記憶口訣

「**小於 64 是矮子 runt，超過上限是巨人 giant（標準 1518），CRC 是封條壞掉**」。
「**10、100 沒協商就半，1000 以上就全**」（猜 duplex 的規則）。
交換器預設**開**、路由器預設**關**——「**路由謹慎、交換隨和**」。

## Check-in

**Q1.** Fa0/1 on SW1 is set to auto speed and auto duplex. The connected port on SW2 is hard-coded to 100 Mbps and full duplex with autonegotiation disabled. Which speed and duplex does SW1 use, and what is the result?

**Q2.** In the output of `show interfaces status`, a port is shown with the status `disabled`. What is the cause?
A. The cable is unplugged.
B. The port was administratively shut down.
C. The port detected a duplex mismatch.
D. The port is operating at 10 Mbps.

**Q3.** Which command displays the CRC and runt counters of an interface?
A. `show ip interface brief`　B. `show interfaces status`　C. `show interfaces fa0/1`　D. `show running-config`

<!-- AI-ONLY -->
**Q1** 答案：偵測到 100 Mbps，但偵測不到對端 duplex，10/100 預設 half → 100 Mbps／half。與對端 full 不一致 → duplex mismatch → collisions、效能差（連線仍 up/up）。
中文大意：SW1 為 auto/auto，對端手動 100/full 且關閉協商，SW1 會用什麼 speed／duplex？結果？
**Q2** 答案：B。`disabled` 代表介面被管理員 `shutdown`；沒接線是 `notconnect`。（C、D 為干擾項。）
中文大意：`show interfaces status` 看到 disabled，原因為何？
**Q3** 答案：C。CRC、runts、collisions 等 counters 在 `show interfaces <介面>`；`show interfaces status` 與 `show ip interface brief` 只有摘要。
中文大意：要查 CRC 與 runts，用哪個指令？
<!-- /AI-ONLY -->

## 來源

- 自動協商與 duplex mismatch：Cisco, Configure and Verify Ethernet 10/100/1000Mb Half/Full Duplex Auto-Negotiation — https://www.cisco.com/c/en/us/support/docs/lan-switching/ethernet/10561-3.html
- 交換器介面排錯與計數器：Cisco, Troubleshoot Switch Port and Interface Problems — https://www.cisco.com/c/en/us/support/docs/switches/catalyst-6500-series-switches/12027-53.html
