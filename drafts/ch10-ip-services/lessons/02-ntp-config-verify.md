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
| `ntp server <ip>` | client 模式 | 可設多台，IOS 自動挑最好的；`prefer` 在多台健康且 stratum 相近的 server 中作為優先加權（平手決勝），但不會硬把不健康或 stratum 明顯較差者拉成主時源 |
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

**Q1.** Which command configures a Cisco router to operate as an NTP client synchronizing with an upstream NTP server?
- A. `ntp client 203.0.113.10`
- B. `ntp master 203.0.113.10`
- C. `ntp server 203.0.113.10`
- D. `ntp peer 203.0.113.10`

**Q2.** Router R1 is configured with `ntp master` using default parameters. Router R2 is configured with `ntp server <R1-IP>` and successfully synchronizes. What stratum does R2 report in `show ntp status`?
- A. 7
- B. 8
- C. 9
- D. 10

**Q3.** Which three commands must be configured on an NTP client to enable NTP authentication before binding the key to the server statement? (Choose three.)
- A. `ntp authenticate`
- B. `ntp authentication-key 1 md5 Pa55w0rd`
- C. `ntp trusted-key 1`
- D. `ntp master`
- E. `ntp update-calendar`

<!-- AI-ONLY -->
**Q1 答案：C。**
中文大意：哪個指令讓 Cisco 路由器作為 NTP client 向上游 NTP server 同步？
`ntp server <ip>` 就是 client 模式。A 不存在；B 是把本機當時間來源（server 模式）；D 是 symmetric active（peer 模式）。

**Q2 答案：C。**
中文大意：R1 下預設的 `ntp master`，R2 向 R1 同步成功，R2 在 `show ntp status` 顯示的 stratum 是多少？
`ntp master` 預設讓 R1 為 stratum 8（參考內部 `127.127.1.1` 的 stratum 7），因此下游 R2 = 8 + 1 = 9。

**Q3 答案：A、B、C。**
中文大意：在把金鑰套用到 `ntp server` 敘述前，NTP client 必須先設哪三個指令來啟用 NTP 認證？（複選三項）
認證四件套是 `ntp authenticate`、`ntp authentication-key`、`ntp trusted-key`，以及 `ntp server <ip> key <n>`。D 是啟用 master，E 是更新硬體日曆。

**答錯引導：** Q2 若答 B（8）或 A（7），請玩家回想 `show ntp associations` 看到的 `7` 是 `127.127.1.1` 的 stratum，R1 自己已經是 `8`。
<!-- /AI-ONLY -->

## 來源

- Cisco IOS Network Management Command Reference — NTP Commands：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/bsm/command/bsm-cr-book/bsm-cr-n1.html
- Cisco IOS Network Management Configuration Guide — Configuring NTP：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/bsm/configuration/15-mt/bsm-15-mt-book/bsm-time-ntp-basic.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 4.2）：https://learningnetwork.cisco.com/s/ccna-exam-topics
