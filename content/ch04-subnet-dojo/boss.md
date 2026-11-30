---
id: ch04-boss
title: Boss 戰：地政局總重劃
xp: 150
pass: 全部 5 關通過
---

# ★ Boss 戰：地政局總重劃 ★

> 橫幅：`╔═ 第 4 章 · 子網道場 · 最終試煉 ═╗`

Rooty 把你帶到道場中央，牆上掛著一張被撕破的封包城地圖。「地政局的帳本被 Hex 動過手腳，地址重複發、遮罩亂填。」小交縮在你的口袋裡發抖：「叮……他說，要重新規劃整個東區，不然明天全城的封包都會迷路。」
Rooty：「五關，一關都不准跳。每一關都有驗算，答案不對我會直接退回。」

**題目與選項為英文（模擬考試）；你的解說可以用中文或英文。**

## 總拓樸

```
 [Sales PCs]──[SW1]──Gi0/0┐                         ┌Gi0/0──[SW3]──[Branch-A PCs]
                           R1 Gi0/2 ═════ Gi0/2 R2
 [Eng PCs]───[SW2]──Gi0/1┘     W1 link              └Gi0/1──[SW4]──[Branch-B PCs]

 W2 link: spare point-to-point link to a future site (not configured yet)
```

地政局批下來的位址空間：`172.16.80.0/24`。

需求：Sales 90 台、Eng 50 台、Branch-A 25 台、Branch-B 12 台、W1 兩台 router、W2 兩台 router。

---

## 第 1 關：驗明正身（Identify the subnet）

地政局的值班表上寫著一個 Class A 位址：`10.99.130.33/13`。

**1-1.** What is the network address of the subnet that contains 10.99.130.33/13?

A. 10.96.0.0
B. 10.99.0.0
C. 10.99.128.0
D. 10.104.0.0

**1-2.** What is the broadcast address of that subnet, and how many usable host addresses does it contain?

A. 10.103.255.255; 524,286 usable hosts
B. 10.99.255.255; 65,534 usable hosts
C. 10.103.255.255; 524,288 usable hosts
D. 10.104.0.0; 524,286 usable hosts

<!-- AI-ONLY -->
**答案：1-1 A；1-2 A**
解析：/13 → mask 255.248.0.0，有趣的 octet 是第 2 個，block size = 256 − 248 = 8。99 落在 96–103，網路位址 10.96.0.0，廣播位址 10.103.255.255（有趣 octet 之後的 octet 全填 255）。主機位元 = 32 − 13 = 19，可用 2^19 − 2 = 524,286。B 把 99 當成網路 octet（忘了對齊）；C 忘記減 2；D 是下一個子網的網路位址。（已用 `ipaddress` 驗算）
中文大意：10.99.130.33/13 的網路位址、廣播位址與可用主機數？
<!-- /AI-ONLY -->

---

## 第 2 關：需求換 prefix（Requirements → prefix）

東區總局拿到 `10.0.0.0/8`，要分給各分局至少 600 個子網。

**2-1.** Which prefix length provides at least 600 subnets with the largest possible number of hosts per subnet?

A. /17
B. /18
C. /19
D. /20

**2-2.** How many usable hosts does each subnet have with that prefix length?

A. 8,190
B. 16,382
C. 32,766
D. 65,534

<!-- AI-ONLY -->
**答案：2-1 B；2-2 B**
解析：2^9 = 512 < 600，不夠；2^10 = 1024 ≥ 600，借 10 bit，8 + 10 = /18。主機位元 = 32 − 18 = 14，2^14 − 2 = 16,382。A（/17）只能切 2^9 = 512 個子網，不到 600；C（/19，2048 個子網）與 D（/20，4096 個子網）雖然也夠用，但主機位元較少，主機數不是最大，與題目「largest possible number of hosts」不符。（已驗算）
中文大意：要至少 600 個子網且每個子網主機數盡可能多，用哪個 prefix？每個有幾台可用主機？
<!-- /AI-ONLY -->

---

## 第 3 關：VLSM 大重劃（VLSM plan）

回到 `172.16.80.0/24`。依 VLSM 規則由大到小分配。

**3-1.** Which prefix length is required for each network? Match them.

| Network | Hosts needed | Prefix length |
|---|---|---|
| Sales | 90 | ? |
| Eng | 50 | ? |
| Branch-A | 25 | ? |
| Branch-B | 12 | ? |
| W1 / W2 | 2 each | ? |

**3-2.** Give the network address and broadcast address for each of the six networks, in assignment order.

**3-3.** Which addresses remain unused after all six networks are assigned?

<!-- AI-ONLY -->
**答案：**

3-1：Sales /25（126 台）、Eng /26（62 台）、Branch-A /27（30 台）、Branch-B /28（14 台）、W1 /30、W2 /30。（Branch-B 12 台用 /29 只有 6 台不夠，要 /28；點對點連線用傳統的 /30，不用 /31。）

3-2（已用腳本驗算）：

| 順序 | 網路 | Prefix | 網路位址 | 廣播位址 | 可用範圍 |
|---|---|---|---|---|---|
| 1 | Sales | /25 | 172.16.80.0 | 172.16.80.127 | .1 - .126 |
| 2 | Eng | /26 | 172.16.80.128 | 172.16.80.191 | .129 - .190 |
| 3 | Branch-A | /27 | 172.16.80.192 | 172.16.80.223 | .193 - .222 |
| 4 | Branch-B | /28 | 172.16.80.224 | 172.16.80.239 | .225 - .238 |
| 5 | W1 | /30 | 172.16.80.240 | 172.16.80.243 | .241 - .242 |
| 6 | W2 | /30 | 172.16.80.244 | 172.16.80.247 | .245 - .246 |

3-3：未使用 `172.16.80.248 – 172.16.80.255`（8 個位址）。

評分：每個子網的 prefix、網路位址、廣播位址都對才算通過；順序不是從大到小者，要求玩家說明為什麼（並可示範：小的先放會造成對齊縫隙）。
中文大意：用 VLSM 為 /24 分配六個網路，求各 prefix、位址範圍與剩餘空間。
<!-- /AI-ONLY -->

---

## 第 4 關：上線設定（Configure & verify）

Router 介面規則：每個 LAN 的 router 介面用該子網**最後一個可用位址**；W1 的 R1 端用第一個可用位址、R2 端用第二個。

**4-1.** An engineer configures R2 Gi0/1 (Branch-B) as follows and receives the output shown. What is the cause?

```
R2(config)# interface GigabitEthernet0/1
R2(config-if)# ip address 172.16.80.224 255.255.255.240
Bad mask /28 for address 172.16.80.224
```

A. 255.255.255.240 is not a valid mask.
B. 172.16.80.224 is the network address of the Branch-B subnet.
C. 172.16.80.224 is the broadcast address of the Branch-B subnet.
D. Branch-B must use a /30 mask.

**4-2.** Which two commands, entered on R1, correctly provide routes to the two branch LANs, one command per LAN? (Choose two.)

A. `ip route 172.16.80.192 255.255.255.224 172.16.80.242`
B. `ip route 172.16.80.224 255.255.255.240 172.16.80.242`
C. `ip route 172.16.80.192 255.255.255.240 172.16.80.242`
D. `ip route 172.16.80.224 255.255.255.240 172.16.80.241`
E. `ip route 172.16.80.192 255.255.255.224 172.16.80.226`

**4-3.** Refer to the exhibit. Which statement about R1 is true?

```
R1# show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     172.16.80.126   YES manual up                    up
GigabitEthernet0/1     172.16.80.190   YES manual up                    up
GigabitEthernet0/2     172.16.80.241   YES manual administratively down down
```

A. Gi0/2 has a wrong IP address.
B. Gi0/2 is shut down; the W1 link cannot work until `no shutdown` is entered.
C. Gi0/0 and Gi0/1 are in the same subnet.
D. Gi0/2 has a cabling problem.

<!-- AI-ONLY -->
**答案：4-1 B；4-2 A、B；4-3 B**

4-1 解析：Branch-B 是 172.16.80.224/28（範圍 .224–.239），.224 是網路位址（主機位元全 0），不能設給介面，所以出現 Bad mask。正確是最後一個可用位址 172.16.80.238。A 錯：240 合法；C 錯：廣播位址是 .239；D 錯：12 台需要 /28。（`Bad mask` 訊息格式依 IOS 版本略異，以實機為準。）

4-2 解析：靜態路由格式 `ip route <目的網路> <目的網路的 mask> <next hop>`。Branch-A 是 172.16.80.192/27 → 255.255.255.224（A 對）；Branch-B 是 172.16.80.224/28 → 255.255.255.240（B 對）；next hop 是 R2 的 W1 端 172.16.80.242。C 的 mask 是 /28，只涵蓋 172.16.80.192–.207，漏掉 Branch-A 的 .208–.223（Branch-A 實際是 /27）；D 的 next hop 172.16.80.241 是 R1 自己的 W1 位址，不是對面 R2，封包到不了 R2；E 的 next hop 172.16.80.226 不在 R1 的直連網段（W1 是 172.16.80.240/30），這條 static route 因 next hop 不可達而不會進 routing table（ch03）。

4-3 解析：Status 是 `administratively down`，代表介面被手動 shutdown（缺少 `no shutdown`）；IP 位址 172.16.80.241 正確（W1 的第一個可用位址）；Gi0/0 與 Gi0/1 分屬 172.16.80.0/25 與 172.16.80.128/26，不在同一個子網；線路問題通常顯示 `down/down`，不是 `administratively down`。
中文大意：4-1 為何出現 Bad mask；4-2 選出到兩個分支 LAN 的正確靜態路由；4-3 判讀 show ip interface brief。
<!-- /AI-ONLY -->

---

## 第 5 關：終局排錯（Hex's last trick）

Hex 在 Branch-B 動了手腳：員工回報 PC 連不到 gateway。

```
C:\>ipconfig
   IPv4 Address. . . . . . . . . . . : 172.16.80.239
   Subnet Mask . . . . . . . . . . . : 255.255.255.240
   Default Gateway . . . . . . . . . : 172.16.80.238
```

**5-1.** Why can PC-B1 not communicate on the network?

A. The default gateway is in a different subnet.
B. The IP address is the broadcast address of the Branch-B subnet.
C. The IP address is the network address of the Branch-B subnet.
D. The subnet mask must be 255.255.255.224.

**5-2.** The engineer changes PC-B1 to 172.16.80.230/28 with default gateway 172.16.80.238. PC-B1 now sends a packet to a host in Branch-A (172.16.80.200). Which statement is true?

A. PC-B1 sends the packet directly to 172.16.80.200 because both are in 172.16.80.0/24.
B. PC-B1 sends the packet to its default gateway 172.16.80.238 because 172.16.80.200 is in a different subnet.
C. PC-B1 broadcasts the packet to all hosts in 172.16.80.224/28.
D. PC-B1 drops the packet because no route exists.

<!-- AI-ONLY -->
**答案：5-1 B；5-2 B**

5-1 解析：172.16.80.224/28 的範圍是 .224–.239，.239 是廣播位址，不能指派給主機。gateway .238 在同一子網（正確），mask 255.255.255.240 也正確，所以只有 IP 錯。A 錯；C 錯（網路位址是 .224）；D 錯（/28 正是 255.255.255.240）。

5-2 解析：PC-B1 用自己的 mask /28 判斷：172.16.80.230 屬於 172.16.80.224/28，而 172.16.80.200 屬於 172.16.80.192/27，不同子網，所以要把封包交給 default gateway 172.16.80.238（R2 Gi0/1）。A 錯：主機判斷「同不同子網」是用自己的 mask，不是看原本的 /24；C 錯：目的位址是單播；D 錯：有 default gateway。（已驗算）
中文大意：5-1 PC 為何不通（IP 是廣播位址）；5-2 PC 如何轉送到另一個子網（交給 gateway）。
<!-- /AI-ONLY -->

---

## 通關

全部 5 關過了：`★ BOSS DEFEATED ★` 並給 **+150 XP**，解鎖徽章「子網道場大師」。Rooty 點點頭：「還行。」

AI-ONLY 備註（驗收）：通過標準為 5 關全對；任何一關錯誤，退回該關，由 Rooty 給三段式提示（L1 方向、L2 具體、L3 近乎答案），用到 L3 才通過則本關不計「滿分」，並把對應主題（跨 octet 對齊、VLSM 排序、網路／廣播位址陷阱、靜態路由 mask）加入 `weak_topics`。
