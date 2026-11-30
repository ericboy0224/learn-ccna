---
id: ch10-l02
title: 讓全城對時：ntp server、ntp master、peer 與認證
days: [37]
videos: [qGJaJx7OfUo, Miys7Ft9wWI]
exam: [4.2]
xp: 10
---

# 讓全城對時：NTP 設定與驗證

## 故事鉤子

叮！知道原理後，Rooty 把一張拓樸丟給你：R1 連得到外面的 NTP server，R2、R3 在城裡面。「讓全城的時鐘一致。還有，如果外面的原子鐘斷線了，城裡也不准各過各的。」

## 比喻

叮！NTP 設定像學校的「對錶」制度：

- `ntp server`：你是學生，**向某個老師看時間**。
- `ntp master`：老師不在，大家**公推一位班長當標準**（準不準不管，至少全班一致）。
- `ntp peer`：兩位同學**互相對錶**，老師不在時還能互相校正。
- `ntp authenticate` 那一套：對錶前先**對暗號**，防止別人亂報時間。

比喻在此為止：真實的 NTP 是 client 自己比較多台 server 的 stratum 與回應品質來挑，不是「公推」；`ntp master` 也不會因為被推舉就比較準，它只是讓沒有上游的網路至少時間一致。

## 正式說明

### 四種設定

| 指令 | 角色 | 重點 |
|---|---|---|
| `ntp server <ip>` | client 模式 | 可設多台，IOS 自動挑最好的；`prefer` 可指定優先 |
| `ntp master [stratum]` | server 模式（無上游） | 自己當時間來源；預設 stratum **8** |
| `ntp peer <ip>` | symmetric active | 同層級互相對時並互相備援 |
| `ntp update-calendar` | 同時更新硬體時鐘 | NTP 預設**不會**更新 calendar |

小技巧：

- 向 server 對時成功的設備會**自動變成 server**，下游可以再向它對時（stratum 加 1）。
- `ntp source loopback0`：指定 NTP 封包的來源介面。用 **Loopback**（虛擬介面，不會因為實體介面 down 而消失）的位址當 server 位址，路由還有通路就不會斷線。注意：client 設定的 server 位址，要和 server 發出封包的來源位址一致，否則可能對不上。

- 第一次同步可能要等好一陣子（`show ntp associations` 還沒出現 `*` 就是還沒選定 sys.peer）；先把 `clock set` 設得接近真實時間，會比較快同步。Packet Tracer 沒有 `ntp source`、`clock summer-time`、`show calendar` 等指令，這些要在真實 IOS 或 GNS3 練。

### 驗證：兩個 show

- `show ntp associations`：列出所有 server/peer。符號：`*` = sys.peer（目前正在同步）、`+` = candidate（候補）、`-` = outlyer、`x` = falseticker（被判定不可信）、`~` = 手動設定。`st` 欄是對方 stratum。
- `show ntp status`：第一行最重要：`Clock is synchronized, stratum N, reference is ...`。

### ntp master 的怪現象

設了 `ntp master`，`show ntp associations` 會看到 server 位址是 **127.127.1.1**（這是 loopback 位址，代表「參考自己的時鐘」），對方 stratum 顯示 **7**，但設備**自己**的 stratum 是 **8**（server 的 stratum + 1）。你**不能**手動輸入 `ntp server 127.127.1.1`。

### NTP 認證（選配，考綱未必會考，但值得會）

四步，server 與 client **都要**設（第 4 步只有 client 設）：

1. `ntp authenticate`
2. `ntp authentication-key <編號> md5 <密碼>`
3. `ntp trusted-key <編號>`（**最容易漏**）
4. `ntp server <ip> key <編號>`（client 用；peer 同理 `ntp peer <ip> key 1`）

## 指令與輸出

```
! R1：向 Internet 的 NTP server 對時，並指定 loopback 當來源
R1(config)#interface loopback0
R1(config-if)#ip address 10.1.1.1 255.255.255.255
R1(config-if)#exit
R1(config)#ntp server 203.0.113.10
R1(config)#ntp server 203.0.113.11 prefer
R1(config)#ntp source loopback0
R1(config)#clock timezone JST 9
R1(config)#ntp update-calendar

! R2：以 R1 為 server
R2(config)#ntp server 10.1.1.1
```

```
R2#show ntp associations

  address         ref clock       st   when   poll reach  delay  offset    disp
*~10.1.1.1       203.0.113.11     2     21     64     7  1.000   0.250   5.000
 * sys.peer, # selected, + candidate, - outlyer, x falseticker, ~ configured

R2#show ntp status
Clock is synchronized, stratum 3, reference is 10.1.1.1
```

（`show ntp status` 後面還有很多行，考試只需要看第一行。）

沒有外部 server 時，自己當班長：

```
R1(config)#ntp master
R1#show ntp status
Clock is synchronized, stratum 8, reference is 127.127.1.1
```

兩台同層級互相 peer，並加上認證：

```
R2(config)#ntp peer 10.0.23.3 key 1
R2(config)#ntp authenticate
R2(config)#ntp authentication-key 1 md5 Pa55w0rd
R2(config)#ntp trusted-key 1
R2(config)#ntp server 10.1.1.1 key 1
```

## 考試會怎麼考

1. **哪個指令是 client？** `ntp server` = client 模式；`ntp master` = server 模式；`ntp peer` = symmetric active。**沒有 `ntp client` 指令。**
2. **stratum 推算**：`ntp master` 預設 8（`ntp master 3` 則 R1 = 3、下游 client = 4、再下游 = 5）；看到 association 的 st 是 8（不是 7），表示設的是 `ntp master 9`。
3. **多台 server 選誰？** stratum 較低的優先。
4. **認證少一步**：`ntp authenticate`、`authentication-key`、`trusted-key`、`ntp server ... key` 缺一不可；只創 key 沒設 trusted，client 不會同步。
5. `show ntp status` 第一行看 synchronized 與 stratum；`show ntp associations` 看 `*` 是誰。

## Exam Keywords

| English term | 中文 | 一句英文定義（考試措辭）|
|---|---|---|
| `ntp server` | NTP 伺服器指令 | Configures the router as an NTP client (static client mode) of the specified server. |
| `ntp master [stratum]` | 本機當時間來源 | Makes the router an authoritative NTP server using its own clock; the default stratum is 8. |
| `ntp peer` | 對等體 | Configures symmetric active mode with a device at the same stratum. |
| `ntp source` | NTP 來源介面 | Specifies the interface whose IP address is used as the source of NTP packets. |
| `ntp update-calendar` | NTP 更新硬體時鐘 | Updates the hardware calendar with the time learned through NTP. |
| `show ntp associations` | 查看 NTP 關聯 | Lists configured NTP servers and peers; `*` marks the sys.peer the router is syncing to. |
| `show ntp status` | 查看 NTP 狀態 | Shows whether the clock is synchronized, the local stratum, and the reference address. |
| `ntp authenticate` | 啟用 NTP 認證 | Enables NTP authentication; it must be paired with `ntp authentication-key` and `ntp trusted-key`. |
| `ntp trusted-key` | 信任金鑰 | Specifies which authentication key a device accepts for NTP synchronization. |

## 記憶口訣

- 認證四件套：**「開、造、信、用」**（authenticate、authentication-key、trusted-key、server ... key）。
- 三個 NTP 身分：**server 找老師、master 當老師、peer 找同學**。

## Check-in

**Q1.** 要讓路由器成為 NTP client，應該設哪個指令？
A. `ntp client`　B. `ntp master`　C. `ntp server 203.0.113.10`　D. `ntp peer 203.0.113.10`

**Q2.** R1 設了 `ntp master`（沒帶參數），R2 以 R1 為 server 並成功同步。R2 的 stratum 是多少？

**Q3.** 在 NTP client 上啟用認證，必須設下列哪些？（選三個）
A. `ntp authenticate`　B. `ntp authentication-key 1 md5 ...`　C. `ntp trusted-key 1`　D. `ntp master`　E. `ntp update-calendar`

<!-- AI-ONLY -->
**Q1 答案：C。** A 不存在；B 是 server 模式；D 是 symmetric active。

**Q2 答案：9。** `ntp master` 預設 R1 stratum 8，R2 = 8 + 1 = 9。

**Q3 答案：A、B、C。**（另外還要在 `ntp server ... key 1` 指定 key，這題未列入選項。）D 讓設備當 server，E 只是更新硬體時鐘。

**答錯引導：** Q2 若答 8 或 7，請玩家回想 association 顯示的 7 是誰的 stratum。
<!-- /AI-ONLY -->
