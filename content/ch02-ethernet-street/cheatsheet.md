# 第 2 章速查表：乙太街

## Ethernet frame（由左到右）

| 欄位 | 大小 | 備註 |
|---|---|---|
| Preamble | 7 B | 同步時脈 |
| SFD | 1 B | 標示前導碼結束 |
| Dest MAC / Src MAC | 6 B / 6 B | 先目的後來源 |
| Type/Length | 2 B | ≥ 1536 Type；≤ 1500 Length |
| Payload | 46–1500 B | 不足補 padding |
| FCS | 4 B | CRC，只偵測、不修復 |

Header＋Trailer ＝ 18 B；最小 frame 64 B。Type：`0x0800` IPv4、`0x0806` ARP、`0x86DD` IPv6。
MAC ＝ 48 bits ＝ 12 hex；前 24 bits ＝ OUI。

## Switch 三動作

| 動作 | 看 | 做什麼 |
|---|---|---|
| Learn | Source MAC | 記「MAC ↔ 入口 interface」 |
| Forward | Dest MAC 在表中 | 只從對應 interface 送出 |
| Flood | Unknown unicast／Broadcast（`FFFF.FFFF.FFFF`） | 除入口外全部送出 |

Dynamic 預設閒置 300 秒（5 分鐘）老化。MAC table 欄位：Vlan／Mac Address／Type／Ports。

## ARP 與 ping

ARP request ＝ broadcast（dst `FFFF.FFFF.FFFF`，Type 0x0806）；ARP reply ＝ unicast。
ping ＝ ICMP Echo request／reply（unicast）。順序：ARP req → ARP reply → Echo req → Echo reply。
IOS ping：5 個 100-byte；`.` 失敗、`!` 成功。

## IPv4 位址

| Class | 第一 octet | 預設 | 備註 |
|---|---|---|---|
| A | 1–126 | /8 | 127 ＝ loopback |
| B | 128–191 | /16 | |
| C | 192–223 | /24 | |
| D | 224–239 | － | Multicast |
| E | 240–255 | － | 保留 |

可用主機 ＝ 2^N − 2；第一戶 ＝ 網路 + 1；最後一戶 ＝ 廣播 − 1。
Private（RFC 1918）：10.0.0.0/8、172.16.0.0/12（至 172.31.255.255）、192.168.0.0/16。APIPA：169.254.0.0/16。
位權：128 64 32 16 8 4 2 1。

## 介面指令

```
interface g0/0
 ip address 192.168.1.254 255.255.255.0
 description ## to SW1 ##
 no shutdown
interface range f0/5 - 12
 shutdown
speed 100 / duplex full          (兩端一致，或兩端都 auto)
show ip interface brief          Status＝L1、Protocol＝L2
show interfaces status           交換器：connected／notconnect／disabled
show interfaces <if>             runts／giants／CRC／collisions
show mac address-table
clear mac address-table dynamic [address <mac> | interface <if>]
```

| show ip int brief | 意思 |
|---|---|
| administratively down／down | 被 shutdown |
| down／down | 沒線或對端關閉 |
| up／down | L2 問題 |
| up／up | 正常 |

路由器介面預設 shutdown；交換器介面預設啟用。

## Duplex 規則

本機 auto、對端手動：speed 偵測得到；duplex 偵測不到 → 10／100 ＝ half，≥ 1000 ＝ full。對端 full ＋ 本機 half ＝ duplex mismatch（collisions、CRC、慢）。最佳做法：兩端 auto。
CSMA/CD ＝ 有線 half duplex；CSMA/CA ＝ 無線。

## IPv4 header（最小 20 B）

Version(4) · IHL(4，單位 4 B，5–15) · DSCP(6) · ECN(2) · Total Length(16) · Identification(16) · Flags(3：Reserved／DF／MF) · Fragment offset(13，單位 8 B) · TTL(8) · Protocol(8：1 ICMP、6 TCP、17 UDP、89 OSPF) · Header checksum(16，只管標頭) · Src IP(32) · Dst IP(32) · Options(0–40 B，唯一變動長度)。
TTL 每過一台 router 減 1，0 就丟。DF ＝ 禁止分片；MF ＝ 後面還有分片。

## 考前 10 秒

- MAC 48 **bits**；OUI ＝ 前 6 個 hex。
- 看 **Source** 學習、看 **Destination** 轉送。
- 廣播 IP 的 frame ＝ 目的 MAC 全 F。
- 172.32.x.x 不是 private；169.254.x.x 是 APIPA。
- 主機數記得減 2。
