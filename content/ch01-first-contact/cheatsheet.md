# 第 1 章速查表：新手村

## 設備一句話

| Device | Job |
|---|---|
| Switch | 很多介面（24+），LAN **內**轉送（L2） |
| Router | LAN **之間**／通往 Internet，介面少（L3） |
| Firewall | 依規則 permit／deny；NGFW 含 IPS；host-based 是 PC 上的軟體 |
| Client / Server | 使用服務 / 提供服務（看情境，不看外型）；兩者都是 end host |

## 線材

| 標準 | 速度 | 線對 | 最長 |
|---|---|---|---|
| 10BASE-T | 10 Mbps | 2 對（pin 1,2,3,6） | 100 m |
| 100BASE-T | 100 Mbps | 2 對 | 100 m |
| 1000BASE-T | 1 Gbps | 4 對（雙向） | 100 m |
| 10GBASE-T | 10 Gbps | 4 對（雙向） | 100 m |
| 1000BASE-LX | 1 Gbps | MMF 550 m／SMF 5 km | |
| 10GBASE-SR／LR／ER | 10 Gbps | MMF 400 m／SMF 10 km／SMF 30 km | |

- pin 1,2 傳送：PC、Router、Firewall。pin 1,2 接收：**Switch**。
- 異類用 **straight-through**，同類用 **crossover**（Auto MDI-X 可自動調整）。Console 用 **rollover**。
- 距離：UTP 100 m < MMF 數百 m < SMF 數 km。光纖不漏訊號、不怕 EMI；UTP 會漏。
- **bits vs bytes**：1 byte＝8 bits；500 MB／1 Gbps ＝ 500×8／1000 ＝ 4 s。

## 分層與 PDU

| Layer | TCP/IP 名稱（OSI 名稱） | 識別資訊 | PDU | 設備／協定 |
|---|---|---|---|---|
| 7 | Application | — | Data | HTTP、FTP、TFTP |
| 4 | Transport | Port | Segment（TCP）／Datagram（UDP） | TCP、UDP |
| 3 | Internet（Network） | IP | Packet | IP、ICMP、Router |
| 2 | Local Network（Data Link） | MAC | Frame（header＋trailer） | Ethernet、Wi-Fi、Switch |
| 1 | Physical | — | Bits | UTP、光纖、NIC |

- Encapsulation：由上往下加 header；Decapsulation：由下往上拆。
- OSI 5/6/7 合起來＝TCP/IP Application。Switch 不算一跳（hop）。
- Adjacent-layer：上下層互相服務；Same-layer：兩台設備同一層互相「對話」。

## IOS 模式與指令

| Prompt | 模式 | 進入 |
|---|---|---|
| `R>` | User EXEC | 連上就是 |
| `R#` | Privileged EXEC | `enable` |
| `R(config)#` | Global configuration | `configure terminal`（`conf t`） |

```
hostname R1
enable secret <pw>         # type 5，優先於 enable password
enable password <pw>       # 明碼；加 service password-encryption 變 type 7（弱）
service password-encryption
no <command>               # 取消指令
do show running-config     # config 模式下執行 EXEC 指令
write / write memory / copy running-config startup-config   # 三種存檔
show running-config / show startup-config
```

- Console 預設：**9600、8、1、none、none**。
- `?` 緊貼字尾＝補全清單；`?` 前有空格＝下一個參數；`<cr>`＝可執行。
- 密碼區分大小寫，不顯示；連錯 3 次 `% Bad secrets`。
- `no service password-encryption`：舊密碼仍加密，新密碼變明碼；對 enable secret 無影響。

## 易混淆

- Switch（LAN 內）vs Router（LAN 之間）。
- Port＝實體介面（L1）vs port number（L4）。
- Segment（TCP）vs datagram（UDP）；只有 Layer 2 有 trailer。
- enable password vs enable secret；type 7 vs type 5。
- Rollover（console）vs crossover（Ethernet 同類設備）。
- running-config（現行、斷電消失）vs startup-config（開機載入）。

## 考前 10 秒

1. 要接很多終端？Switch。
2. 距離 >100 m？光纖；150 m 省錢 MMF，3 km SMF。
3. 兩台 Router 沒 Auto MDI-X？crossover。
4. UDP 的 L4 PDU？datagram。實際在線上跑的？frame。
5. `#` 才能存檔；`(config)#` 才能改設定；改完要 `write`。
