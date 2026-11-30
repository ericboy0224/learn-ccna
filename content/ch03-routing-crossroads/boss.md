# Boss 戰：十字路口大塞車

> Rooty：「路徑，永遠要先問下一跳在哪。四關，我只看你有沒有照這句話做。」
> Switchy：「叮！Hex 把路口的路燈全調亂了，這次連我都找不到路！」

## 劇情

早上八點，封包城分公司的 PC1 完全連不到資料中心的伺服器。網管室牆上有人用粉筆寫了一個 **H**。三台路由器 R1、R2、R3 一字排開，你要讀路由表、規劃路由、抓出錯誤、再說明封包每一跳的樣子。

通關需要四關全部達成。失敗可以重試，但重試前 Rooty 會要你回顧弱點。題面用英文（模擬考試措辭），你可以用中文或英文回答。

```
PC1 ──[SW1]── g0/0 [R1] g0/1 ──── g0/0 [R2] g0/1 ──── g0/0 [R3] g0/1 ──[SW2]── SRV1
192.168.10.10    .254     .1  10.0.12.0/24  .2     .1  10.0.23.0/24  .2      .254   192.168.30.50
(LAN-A 192.168.10.0/24)                                           (LAN-C 192.168.30.0/24)
                                                R3 g0/2 198.51.100.1/24 ──── ISP 198.51.100.2
```

---

## 關卡 1：讀懂 R1 的路由表

```
R1#show ip route static
...
Gateway of last resort is 203.0.113.2 to network 0.0.0.0

S*    0.0.0.0/0 [1/0] via 203.0.113.2
      10.0.0.0/8 is variably subnetted, 4 subnets, 4 masks
S        10.0.0.0/8 [1/0] via 192.168.12.2
S        10.20.0.0/16 [1/0] via 192.168.13.3
S        10.20.30.0/24 [1/0] via 192.168.14.4
S        10.20.30.64/26 [1/0] via 192.168.15.5
```

**Tasks**

For each destination, state how many routes match and which next hop R1 uses:

1. 10.20.30.70
2. 10.20.30.200
3. 10.20.99.1
4. 172.16.0.1
5. What does the asterisk in `S*` mean, and what do the numbers in `[1/0]` mean?
6. The line `10.0.0.0/8 is variably subnetted, 4 subnets, 4 masks` is not a route. What is it?

**驗收條件**：1）5 條符合 → /26 → 192.168.15.5；2）4 條符合（不在 /26 範圍 64–127）→ /24 → 192.168.14.4；3）3 條符合 → /16 → 192.168.13.3；4）只有預設路由符合 → 203.0.113.2；5）`*` ＝ candidate default；`[1/0]` ＝ AD 1（static）、metric 0；6）分組標題，不是路由。

<!-- AI-ONLY -->
驗算（`python3 -I` + `ipaddress`）：10.20.30.64/26 範圍是 10.20.30.64–10.20.30.127；10.20.30.70 在內；10.20.30.200 不在內。常見錯誤：以為 AD 或 metric 先比；把 /8 當成最具體；把標題行算成一條路由。
<!-- /AI-ONLY -->

---

## 關卡 2：把路指通

R1、R2、R3 目前只有 C 與 L 路由。PC1 與 SRV1 都已設好 default gateway。

**Tasks**

1. Write the minimum static routes on R1, R2 and R3 so that PC1 and SRV1 can ping each other (two-way reachability). Use next-hop addresses only.
2. Write a default route on R3 toward the ISP.
3. R1 has a second, backup link to R3 (R1 g0/2 10.0.13.1/24 ↔ R3 g0/3 10.0.13.3/24). Write the command on R1 that sends traffic for LAN-C over the backup link only when the primary static route is unavailable.
4. What is the minimum number of static routes (not counting the default route and the backup route) needed for PC1 and SRV1 to ping each other? How many would you need if every router must reach every network, including the two transit networks 10.0.12.0/24 and 10.0.23.0/24?

**驗收條件**：R1：LAN-C via 10.0.12.2；R2：LAN-A via 10.0.12.1、LAN-C via 10.0.23.2；R3：LAN-A via 10.0.23.1；R3 預設路由 `ip route 0.0.0.0 0.0.0.0 198.51.100.2`；浮動靜態路由的 AD 必須大於 1，例如 `ip route 192.168.30.0 255.255.255.0 10.0.13.3 200`。最少 4 條（R1 一條、R2 兩條、R3 一條）；若每台 router 都要認得全部網路（含兩個 transit 網段）則是 6 條（R1 與 R3 各多一條 transit 網段）。

<!-- AI-ONLY -->
```
R1(config)#ip route 192.168.30.0 255.255.255.0 10.0.12.2
R1(config)#ip route 10.0.23.0 255.255.255.0 10.0.12.2
R1(config)#ip route 192.168.30.0 255.255.255.0 10.0.13.3 200
R2(config)#ip route 192.168.10.0 255.255.255.0 10.0.12.1
R2(config)#ip route 192.168.30.0 255.255.255.0 10.0.23.2
R3(config)#ip route 192.168.10.0 255.255.255.0 10.0.23.1
R3(config)#ip route 10.0.12.0 255.255.255.0 10.0.23.1
R3(config)#ip route 0.0.0.0 0.0.0.0 198.51.100.2
```
說明：浮動靜態的 AD 200 大於主要路由的 AD 1，所以平常不進 routing table；主要路由消失（例如 R2 的 g0/0 down 使 next hop 不可達）才會浮上來。常見錯誤：用 `/24` 寫遮罩；next hop 寫成不在直連網段的 IP；只設去程沒設回程；浮動靜態 AD 設成 1 或更低（會與主要路由並存、負載平衡）。
<!-- /AI-ONLY -->

---

## 關卡 3：抓出兩個隱形的錯

After the configuration, PC1 still cannot ping SRV1.

```
R2#show ip route static
...
S     192.168.10.0/24 [1/0] via 10.0.12.1
S     192.168.30.0/24 [1/0] via 10.0.23.3

R2#show ip arp
Protocol  Address          Age (min)  Hardware Addr   Type   Interface
Internet  10.0.12.1               2   0000.0000.bbbb  ARPA   GigabitEthernet0/0
Internet  10.0.12.2               -   0000.0000.cccc  ARPA   GigabitEthernet0/0
Internet  10.0.23.1               -   0000.0000.dddd  ARPA   GigabitEthernet0/1
Internet  10.0.23.3               0   Incomplete      ARPA

R3#show ip route 192.168.10.0
% Network not in table
```

**Tasks**

1. Explain why the route to 192.168.30.0/24 appears in R2's routing table but traffic still fails. What does `Incomplete` tell you, and which address is wrong?
2. Give the command that fixes R2 (remove the wrong one first).
3. After the first fix, a ping from PC1 still fails, and R3 shows `% Network not in table` for 192.168.10.0. What is missing, and why would the ping reach SRV1 but not come back?
4. Give the command that fixes R3.

**驗收條件**：1）R2 的 next hop 10.0.23.3 落在直連網段 10.0.23.0/24，所以路由進表；但 R3 的實際 IP 是 10.0.23.2，沒有人回 ARP → `Incomplete`，錯的是 next hop；2）`no ip route 192.168.30.0 255.255.255.0 10.0.23.3` 然後 `ip route 192.168.30.0 255.255.255.0 10.0.23.2`；3）R3 缺回程路由（去 192.168.10.0/24），echo request 到得了 SRV1，echo reply 在 R3 被丟棄；4）`ip route 192.168.10.0 255.255.255.0 10.0.23.1`。

<!-- AI-ONLY -->
重點：static 路由不會被新指令覆蓋，錯的要用 `no ip route` 刪掉；兩條前綴相同、AD 相同的 static 會一起進表並負載平衡。`Incomplete` ＝ ARP 沒有回應。玩家若說「換線」→ 引導看 ARP 與路由，不是 Layer 1。
<!-- /AI-ONLY -->

---

## 關卡 4：封包的一生

Everything works now. PC1 (MAC 1111, 192.168.10.10) pings SRV1 (MAC 5050, 192.168.30.50). MAC addresses are abbreviated: R1 g0/0 = aaaa, R1 g0/1 = bbbb, R2 g0/0 = cccc, R2 g0/1 = dddd, R3 g0/0 = eeee, R3 g0/1 = ffff.

**Tasks**

1. Fill in source MAC, destination MAC, source IP and destination IP for the frame on (a) PC1 → SW1, (b) R1 → R2, (c) R2 → R3, (d) R3 → SW2.
2. All ARP tables are empty at the start. How many ARP request/reply exchanges happen for the first echo request, and which one is not between two routers?
3. SRV1 is a Linux host that replies with an initial TTL of 64. What TTL does PC1 see in the echo reply?
4. List the steps a router performs for each frame it forwards: de-encapsulate, route lookup, TTL decrement, ARP for the next hop, re-encapsulate.

**驗收條件**：（a）1111→aaaa，192.168.10.10→192.168.30.50；（b）bbbb→cccc；（c）dddd→eeee；（d）ffff→5050；L3 全程不變；ARP：4 組（PC1→R1 gateway、R1→R2、R2→R3、R3→SRV1），其中 PC1→R1 與 R3→SRV1 不是路由器之間；TTL ＝ 64 − 3 ＝ 61；router 步驟：拆 L2、查 route（LPM）、TTL 減 1、ARP 下一跳、換新 L2。

<!-- AI-ONLY -->
驗算：3 台 router → 64 − 3 = 61。常見錯誤：把 L3 目的當成下一跳 IP；說 switch 會換 MAC；說 ARP 會問最終目的地 MAC（只有最後一跳才剛好是目的地）。
<!-- /AI-ONLY -->

---

## 通關

```
★ BOSS DEFEATED ★
```

Rooty：「還行。」更新 progress：ch03 完成、XP、徽章「十字路口警察」。
