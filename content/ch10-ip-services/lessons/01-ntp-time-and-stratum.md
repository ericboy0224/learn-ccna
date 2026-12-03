---
id: ch10-l01
title: 時鐘不準，Log 全是廢紙：手動校時與 NTP 概念
days: [37]
videos: [qGJaJx7OfUo]
exam: [4.2]
xp: 10
---

# 時鐘不準，Log 全是廢紙

## 故事鉤子

叮！歡迎來到 IP 服務中心！第一個接到的工單很詭異：凌晨一點網路不穩，你連進 R2 看 Log，事件發生在「01:06」；再連進它的鄰居 R3，Log 卻寫著「2008 年 5 月 23 日」。Rooty 抱著手臂：「兩台設備對不上時間，你要怎麼知道誰先出事？」

## 比喻

叮！想像一棟大樓有 50 支監視器，每支的時鐘都快慢不一：A 說小偷 3:00 進門，B 說 3:00 小偷已經離開了。警察根本沒辦法還原現場。

**NTP（Network Time Protocol，網路時間協定）** 就是在大樓頂樓裝一座「原子鐘」，所有監視器定時去對時。Cisco 設備也一樣：時間對齊，Log 才能串成一條故事線。

比喻在此為止：真實的 NTP 不是「大家都問同一座原子鐘」，而是階層式的 **stratum**（見下文），Cisco 設備連不到原子鐘本身，只能問離它幾層遠的 NTP server；而且 NTP 只傳 UTC，時區還要自己設。

## 正式說明

### 為什麼時間重要？

所有設備都有內部時鐘。對 CCNA 來說最重要的理由是：**Log（日誌）的時間戳要準**，故障排除才能把多台設備的事件對在一起（Log 協定 Syslog 之後的章節會教）。

預設時間來源是設備內建的**硬體時鐘（hardware calendar）**，預設時區是 **UTC**（Coordinated Universal Time，協調世界時）。硬體時鐘會慢慢漂移（drift），所以 `show clock detail` 的時間前面會有 `*`，代表「這個時間不被視為權威」。

### 手動設定時間（不用 NTP）

| 觀念 | 重點 |
|---|---|
| **clock**（軟體時鐘） | IOS 實際在用的時間，`clock set` 設定它 |
| **calendar**（硬體時鐘） | 設備重啟時用它來初始化軟體時鐘，`calendar set` 設定它 |
| 兩者互相同步 | `clock update-calendar`（calendar ← clock）、`clock read-calendar`（clock ← calendar） |
| 時區 | `clock timezone` 在 **global config** 模式，會進 running-config |
| 夏令時間 | `clock summer-time` 在 global config 模式 |

注意：`clock set`、`calendar set`、`clock update-calendar`、`clock read-calendar` 是在 **privileged EXEC（特權模式）** 下輸入，不屬於 running-config。

### NTP 概念

手動校時有兩個問題：設備多了做不完；而且時鐘還是會漂。NTP 讓設備自動向 **NTP server** 對時：

- NTP **client** 向 server 要時間，然後把自己對齊過去。
- 一台設備可以**同時是 client 又是 server**：先向上游對時，再提供給下游。
- 準確度大約：同一個 LAN 內約 **1 ms**，跨 WAN/Internet 約 **50 ms**（粗略數字）。
- 使用 **UDP port 123**。
- NTP **只用 UTC**，所以每台設備還要自己設正確時區。

### Stratum（層級）

**Stratum** 是「離原始時間來源有幾層」，數字越小越準：

```
Stratum 0   [原子鐘 / GPS 時鐘]        <- 時間來源本身（Cisco 設備連不到）
               |
Stratum 1   [Primary NTP Server]        <- 直接接 stratum 0
              /      \
Stratum 2   [R-A]----[R-B]              <- 向 stratum 1 對時；兩者互為 peer
               |
Stratum 3   [R-C]
```

- 直接連 stratum 0 的叫 **primary server**（stratum 1）；向其他 NTP server 對時的叫 **secondary server**（stratum 2 以上）。
- **Stratum 15 是上限**，16 以上視為不可靠，設備不會對它同步。
- client 可以同時設定多台 server，會自動挑**最好**的；stratum 較低的優先。
- Cisco 設備的三種 NTP 模式：**server 模式**、**client 模式**、**symmetric active 模式**（同層級互相 peer，互相備援）。可以同時啟用。

## 指令與輸出

```
R1#show clock detail
*00:16:00.857 UTC Sat Dec 26 2020
Time source is hardware calendar

R1#clock set 14:30:00 27 December 2020
R1#show clock detail
14:30:02.114 UTC Sun Dec 27 2020
Time source is user configuration

R1#calendar set 14:30:00 27 December 2020
R1#show calendar
14:30:05 UTC Sun Dec 27 2020

R1#clock update-calendar
R1#clock read-calendar

R1#configure terminal
R1(config)#clock timezone JST 9
R1(config)#clock summer-time EDT recurring 2 Sunday March 2:00 1 Sunday November 2:00
```

說明：

- `clock set` 格式：`hh:mm:ss 日 月 年`（日與月可對調）。
- `clock timezone JST 9`：名稱隨便取（IOS 不檢查），後面是與 UTC 的小時差；改時區後時鐘顯示會立刻跳 9 小時，記得再校一次。
- `clock summer-time ... recurring`：每年固定在「第幾個星期幾、幾月、幾點」開始與結束，預設偏移 60 分鐘。上面例子是美國／加拿大的夏令規則（3 月第二個星期日開始、11 月第一個星期日結束）。

## 考試會怎麼考

1. **指令方向**：`clock read-calendar` 是「軟體時鐘 ← 硬體時鐘」；`clock update-calendar` 是「硬體時鐘 ← 軟體時鐘」。**陷阱：方向很容易記反。**
2. **模式陷阱**：`clock timezone` 在 global config；`clock set` 在 privileged EXEC。不能用 `clock set` 設時區。
3. **預設值**：預設時區 UTC、預設時間來源 hardware calendar、NTP 用 UDP 123。
4. **Stratum**：數字越小越準、最大 15；client 的 stratum 是 server 的 stratum + 1。
5. NTP **只傳 UTC**，所以每台設備還是要設自己的時區。

## Exam Keywords

| English term | 中文 | 一句英文定義（考試措辭）|
|---|---|---|
| NTP（Network Time Protocol） | 網路時間協定 | Synchronizes the clocks of network devices over UDP port 123. |
| stratum | 層級 | The distance of an NTP server from the reference clock; lower is more accurate, and 15 is the maximum usable value. |
| reference clock | 參考時鐘 | An atomic or GPS clock that is stratum 0 in the NTP hierarchy. |
| primary server / secondary server | 主要／次要伺服器 | A primary server is stratum 1 (directly attached to a reference clock); a secondary server syncs to another NTP server (stratum 2 or higher). |
| symmetric active mode | 對等主動模式 | Two same-stratum devices peer with each other for more accurate time and mutual backup. |
| hardware calendar | 硬體時鐘 | The built-in clock that is the default time source and initializes the software clock after a restart. |
| `clock read-calendar` | 日曆讀進時鐘 | Sets the software clock to match the hardware calendar. |
| `clock update-calendar` | 時鐘更新日曆 | Sets the hardware calendar to match the software clock. |
| `clock timezone` | 時區設定 | A global configuration command; NTP carries only UTC, so each device needs its own time zone. |

## 記憶口訣

- **「讀曆（read）進時鐘，更新（update）給日曆」**：`read-calendar` = 讀日曆進來；`update-calendar` = 把時鐘寫給日曆。
- Stratum：**越近原子鐘，數字越小越尊貴；超過 15 就是路邊攤。**

## Check-in

**Q1.** A router's software clock is 3 hours behind, while its hardware calendar has the correct time. Which command updates the software clock from the hardware calendar?
- A. `clock update-calendar`
- B. `clock read-calendar`
- C. `calendar set`
- D. `clock timezone`

**Q2.** An NTP client successfully synchronizes its clock with an NTP server that operates at stratum 2. What stratum value will the client advertise?
- A. 1
- B. 2
- C. 3
- D. 15

**Q3.** True or False: Once a Cisco router synchronizes its clock using NTP, configuring `clock timezone` is no longer necessary to display accurate local time.
- A. True
- B. False

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：路由器軟體時鐘慢 3 小時，但硬體 calendar 正確，該用哪個指令從硬體 calendar 更新軟體時鐘？
`clock read-calendar` 是把硬體 calendar 讀進軟體時鐘（軟體 ← 硬體）。A 方向相反（硬體 ← 軟體）；C 是手動設定 calendar 本身；D 是設定時區。

**Q2 答案：C。**
中文大意：NTP client 成功向 stratum 2 的 server 對時，這台 client 會宣告自己的 stratum 是多少？
Client 的 stratum = 上游 server stratum + 1，因此 2 + 1 = 3。

**Q3 答案：B（False）。**
中文大意：是非題——一旦路由器用 NTP 對時，就不再需要設 `clock timezone` 來顯示當地時間。
錯！NTP 傳輸的永遠是 UTC 時間，每台設備仍須在 global config 模式用 `clock timezone` 設本地時區。

**答錯引導：** Q1 若選 A，問玩家「`update-calendar` 是更新誰？」引導他說出被更新的對象是硬體日曆而非軟體時鐘。
<!-- /AI-ONLY -->

## 來源

- RFC 5905 — Network Time Protocol Version 4: Protocol and Algorithms Specification：https://datatracker.ietf.org/doc/html/rfc5905
- Cisco IOS Network Management Configuration Guide — Configuring NTP：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/bsm/configuration/15-mt/bsm-15-mt-book/bsm-time-calendar-set.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 4.2）：https://learningnetwork.cisco.com/s/ccna-exam-topics
