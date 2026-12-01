# 第 3 章速查表：路由十字路口

## Switch vs Router

| | Switch | Router |
|---|---|---|
| 查的表 | MAC address table | Routing table |
| 比對 | 目的 MAC 完全相同 | 目的 IP 落在哪個前綴，選最長 |
| 沒有符合 | Unknown unicast → **flood** | **Drop**（絕不 flood） |

## Routing table 代碼與 C／L

| 代碼 | 意思 | 例 |
|---|---|---|
| C | Connected：介面所在整個網路 | `192.168.1.0/24` |
| L | Local：介面自己的 IP，永遠 /32 | `192.168.1.1/32` |
| S | Static（手動） | `[1/0]` |
| S* | Static 預設路由（candidate default） | `0.0.0.0/0` |

介面 shutdown 或 line protocol down → C 與 L 都不會出現。`... is variably subnetted ...` 只是分組標題。

## 選路三步（順序不能亂）

1. **最長前綴**（斜線數字最大 ＝ 最具體）
2. 前綴相同 → **AD** 小者勝（不同來源）
3. AD 相同 → **metric** 小者勝（同協定）；全相同 → 負載平衡

## 預設 AD

| 來源 | AD |
|---|---|
| Connected | 0 |
| Static | 1 |
| eBGP | 20 |
| EIGRP（內部） | 90 |
| OSPF | 110 |
| IS-IS | 115 |
| RIP | 120 |
| EIGRP（外部） | 170 |
| iBGP | 200 |
| 不可信 | 255（不安裝） |

`[AD/metric]`：左 AD、右 metric。AD 只在本機有意義，不會傳給鄰居。

## Static route 指令

```
ip route <網路> <遮罩> <next-hop>                      recursive（最常用）
ip route <網路> <遮罩> <exit-interface>                directly attached（顯示 is directly connected，仍是 S）
ip route <網路> <遮罩> <exit-interface> <next-hop>     fully specified
ip route 192.168.4.10 255.255.255.255 <next-hop>       host route
ip route 0.0.0.0 0.0.0.0 <next-hop>                    default route
ip route 192.168.4.0 255.255.255.0 <next-hop> 200      floating static（AD 200）
no ip route ...                                        刪除（static 不會被新指令覆蓋）
```

遮罩要寫 `255.255.255.0`，不能寫 `/24`。Next hop 必須在**直連網段**，否則路由進不了表。
雙向可達：去程與回程每台 router 都要有路由。

## 封包的一生

- **IP（L3）全程不變，MAC（L2）每一跳重寫**。
- 遠端目的地：PC 的 L2 目的 ＝ default gateway 的 MAC（ARP 問的是下一跳，不是最終目的地）。
- Router 五步：**拆**（de-encapsulate）、**查**（route lookup）、**減**（TTL − 1）、**問**（ARP）、**換**（re-encapsulate）。
- ARP request ＝ broadcast（`FFFF.FFFF.FFFF`）；reply ＝ unicast。IOS 預設 ARP timeout 4 小時。
- TTL：Linux 預設 64、Windows 128；每過一台 router 減 1。

## 考前 10 秒

- `show ip route` 看到 L ＝ 給我自己的，不轉送。
- 前綴不同時 AD 不出場。
- `S ... is directly connected` ＝ 只指定出口介面的 static，不是 C。
- Gateway of last resort is not set ＝ 沒有預設路由。
- 診斷：`show ip route`、`show ip interface brief`、`show running-config | include ip route`。
