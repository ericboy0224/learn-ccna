---
id: ch06-c03
type: scenario
xp: 30
topics: [stp, port-states, timers, hello, forward-delay, max-age, convergence, portfast, rstp, discarding]
---

# 挑戰 3：五十秒的停電（STP States and Timers）

## 任務

封包城市政廳的光纖被挖斷，Rooty 抱著碼表站在你後面。

「兩個情境，」他說，「第一個：新同事把 PC 插上去，多久才能上網？第二個：上游斷了，備援埠要等多久才接手？你把每一秒鐘的狀態說出來，錯一秒我都聽得出來。」

*Task: Using the default 802.1D timers (hello 2 s, forward delay 15 s, max age 20 s), state what each port is doing at the given times, how long convergence takes in each case, and how Rapid PVST+ differs.*

## 拓樸

沒有設備，純推理。情境用同一個小網路：

```
            [SW1 root]
            /        \
        Fa0/1        Fa0/2
          |            |
        Fa0/1        Fa0/1
       [SW2] ─Fa0/3─ Fa0/3 [SW3]
                      |
                    Fa0/10 ── PC-new
```

SW3 的 Fa0/3 是 **non-designated（blocking）** 埠，它從 SW2 收 BPDU；SW3 的 root port 是 Fa0/1（直連 root 所在方向，cost 19）。全部使用預設 timer，沒有 PortFast，運行 classic 802.1D（PVST+）。

## 驗收條件

回答下面 6 題（中英皆可，但狀態名稱與計時器用英文）：

1. **新 PC。** 把 PC-new 接到 SW3 Fa0/10（連線正常、無 PortFast），埠在 t = 0 秒 up。在 t = 10、20、31 秒時，Fa0/10 的 state 各是什麼？第一個 PC 資料 frame 最早何時能被轉送？
2. **間接失效。** SW1 → SW3 方向的線出了問題（例如中間的光纖轉換器壞了一個方向），SW3 Fa0/1 的燈**仍然亮著**，所以 SW3 沒有偵測到 link down，只是 t = 0 之後再也收不到 root 的 BPDU。SW3 Fa0/3 一直還收得到 SW2 轉送的（較差的）BPDU。在 t = 19、25、40、50 秒，SW3 Fa0/3 各是什麼 state？從 t = 0 到開始轉送資料共多久？
3. **狀態判讀（Choose two.）** 下列哪兩個 state 會接收 BPDU 但**不會**學 MAC？A. Blocking　B. Listening　C. Learning　D. Forwarding
4. **誰的 timer？** SW3 的管理員在 SW3 本機把 forward delay 改成 4 秒（SW3 不是 root，root 是 SW1，使用預設）。Q2 的結果會變嗎？為什麼？
5. **幾個 hello？** 預設 hello = 2 秒、max age = 20 秒；Q2 中 SW3 Fa0/3 在 max age 到期前，總共「漏收」幾個 Hello BPDU？
6. **Rapid PVST+ 對照。** 若整個網路改跑 Rapid PVST+：(a) Listening 狀態還存在嗎？802.1D 的 Disabled／Blocking／Listening 在 RSTP 叫什麼？(b) 鄰居失聯在預設計時器下大約幾秒被認定？(c) PC-new 的埠要怎麼做才能立刻進入 forwarding（用 RSTP 的術語與指令）？

English check: *Without PortFast a new access port needs 15 s listening + 15 s learning = 30 s; an indirect failure needs max age 20 s + 15 s + 15 s = 50 s.*

## 提示

**L1（方向）**：畫一條時間軸，把「等 max age」與「兩個各 15 秒的過渡狀態」分開標。哪些情境需要等 max age？

**L2（具體）**：新接上的埠沒有「舊 BPDU 資訊」要等它過期，直接從 Listening 開始；間接失效則先要等 max age。Listening 與 Learning **各 15 秒**，不是合計 15。timer 看的是 **root bridge** 在 BPDU 裡寫的值。

**L3（近乎答案）**：給玩家填空時間軸：`t=0 ... t=__ Listening → t=__ Learning → t=__ Forwarding`，只要玩家算出三個轉折點。RSTP 小題提示：「3 個 hello」。

## AI-ONLY

<!-- AI-ONLY -->
時間軸數字已用 `python3 -I` 腳本驗算（20 + 15 + 15 = 50；15 + 15 = 30；20 ÷ 2 = 10；3 × 2 = 6；起點平移後同樣成立）。

### 標準答案

**1. 新 PC（無 PortFast）**

| 時間 | Fa0/10 state |
|---|---|
| t = 0 | Listening 開始（不經 Blocking 等待 max age） |
| t = 10 | **Listening** |
| t = 20 | **Learning**（15 秒時進入） |
| t = 31 | **Forwarding**（30 秒時進入） |

最早在 **t = 30 秒**開始轉送 PC 的資料。對照：使用者感覺「網路壞了 30 秒」；解法是 PortFast（lesson 06）。

**2. 間接失效**

| 時間 | SW3 Fa0/3 |
|---|---|
| t = 19 | **Blocking**（max age 20 秒還沒到，舊 BPDU 資訊仍有效） |
| t = 20 | Fa0/1 上保存的 root BPDU 資訊 max age 到期，重新計算，Fa0/3 成為新 root port → 進入 Listening |
| t = 25 | **Listening** |
| t = 35 | 進入 Learning |
| t = 40 | **Learning** |
| t = 50 | **Forwarding** |

總共 **50 秒**（20 + 15 + 15）。這是「間接失效」的最壞情況（lesson 04 提醒：實機上不一定完整等滿 20 秒，考試以 50 為準）。

**3. 答案：A、B。** Blocking 與 Listening 都接收 BPDU 但不學 MAC。Learning 會學 MAC（但不轉送資料）；Forwarding 兩者都做。中文大意：選兩個「收 BPDU、不學 MAC」的狀態。

**4. 不會變。** BPDU 裡帶的是 **root bridge 的 timer**（hello／forward delay／max age），其他交換器採用 root 的值；SW3 本機設定不是 root 時不生效。所以仍是 50 秒。（中文：「別人家的碼表不算數，看市長的。」）

**5. 10 個。** max age 20 秒 ÷ hello 2 秒 = 10 個 Hello BPDU（lesson 08 的說法：「max age（10 個 hello = 20 秒）」）。

**6. Rapid PVST+**
- (a) **Listening 不再使用**。Disabled、Blocking、Listening 合併為 **Discarding**；狀態只剩 Discarding／Learning／Forwarding。
- (b) 連續漏 **3 個 hello**（3 × 2 = **6 秒**）就認定與鄰居失聯（Cisco 文件的說法，lesson 08），alternate port 可立即接手，不必再等 max age。
- (c) 接 PC 的埠設成 **edge port**：用 `spanning-tree portfast`（RSTP 的 edge port = PortFast；沒有 `link-type edge` 指令）。

### 常見錯誤

| 玩家的錯誤 | 錯在哪裡 | 引導 |
|---|---|---|
| Q1 答 50 秒 | 新接上的埠沒有 max age 的等待 | 「PC 接上來，有舊 BPDU 要等它過期嗎？」 |
| Q1 / Q2 把 forward delay 當成「兩個狀態合計 15 秒」 | 15 秒是**每個**過渡狀態 | 「Listening 15、Learning 15，合計幾秒？」 |
| Q2 答 30 秒 | 漏了 max age（間接失效要先等） | 「BPDU 不來了，交換器怎麼知道上游壞了？」 |
| Q3 選 Learning | Learning 會學 MAC | 回 lesson 04 的狀態表 |
| Q3 以為 Blocking 不收 BPDU | Blocking 仍收 BPDU，否則無法發現上游斷了 | lesson 01、04 |
| Q4 答「SW3 的 timer 會縮短收斂」 | 非 root 的 timer 設定不生效，採用 root 在 BPDU 裡的值 | 「誰的 timer 寫進 BPDU？」 |
| Q6 把 RSTP 也說成 50 秒 | RSTP 用握手與 3 個 hello 判斷，不等 max age | lesson 08 |

**評分**：6 題至少對 5 題過關，給 30 XP；Q3 為多選，全對才算對（部分對指出「你抓到其中 1 個」）。
<!-- /AI-ONLY -->
