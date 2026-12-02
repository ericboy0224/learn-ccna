---
id: ch01-c03
type: matching
xp: 30
topics: [tcp-ip-model, osi, encapsulation, pdu, layers]
---

## 任務

Rooty：「Packet Tracer 的 Simulation mode 就像監視器。我給你幾段監視畫面，你告訴我每一段看到哪幾層、PDU 叫什麼名字。」

*Task: Identify the layer, the addressing information (MAC, IP, port), and the PDU name at each step of a packet's journey.*

## 拓樸

```
        192.168.1.0/24                      10.0.0.0/24
 [PC1]──┐
        ├─[SW1]──[SW2]──[R1 G0/0]   [R1 G0/1]──────[R2 G0/0]
 [SRV1]─┘
 PC1  192.168.1.10    SRV1 192.168.1.100   R1 G0/0 192.168.1.1   R1 G0/1 10.0.0.1   R2 G0/0 10.0.0.2
```

## 驗收條件

**Part A：事件判讀。** 下面三個在 Simulation mode 看到的事件，請各回答「PDU 裡有資訊的最高一層（以 OSI 編號）」與「是否有 Layer 3 資訊」。

| 事件 | 協定 | 在哪台設備 |
|---|---|---|
| E1 | STP（Spanning Tree Protocol，生成樹協定） | SW2 |
| E2 | OSPF（Open Shortest Path First，路由協定） | R1 |
| E3 | DHCP（PC1 執行 `ipconfig /release` 後 `ipconfig /renew`） | PC1 |

**Part B：配對。** 把每個資訊分到 Layer 1、2、3、4、7：

1. 目的 IP 位址 10.0.0.2
2. 目的 port 80
3. 下一跳的 MAC 位址
4. 設備送出訊號的實體介面名稱（例如 GigabitEthernet0/0）
5. HTTP 的 GET 請求
6. Frame 尾端的 trailer
7. Source port 53211
8. 光纖上傳送的光訊號

**Part C：命名。** 用 UDP 送一段資料，經過 L4、L3、L2 封裝後，各層 PDU 叫什麼？如果改用 TCP，哪一個名稱會變？

## 提示

- **L1**：每多一層資訊，就代表那個協定多一層 header。越底層的協定，越少層資訊。
- **L2**：STP 是區域網路內的訊息，不會跨 Router；OSPF 要靠 IP；DHCP 是應用層協定，但仍用 UDP 送。
- **L3**：E1 最高到 L2，E2 到 L3，E3 一路到 L7。Part C：L4 的名稱依 TCP/UDP 而異。

## AI-ONLY

**Part A**

- E1（STP）：最高 L2；沒有 Layer 3 資訊。Packet Tracer 顯示 L2 header 是 IEEE 802.3，說明 device encapsulates the PDU into an Ethernet frame。
- E2（OSPF）：最高 L3；有 L3、L2、L1。可看到 source/destination IP。
- E3（DHCP）：到 L7（Application）；L5、L6 在 TCP/IP 模型併入 Application，所以實務上看不到 L5、L6 的獨立資料；L4 顯示 UDP（segment 的名稱在 PT 中仍寫 UDP segment，但嚴格說 UDP 的 PDU 是 datagram）。

**Part B**

| # | 層 |
|---|---|
| 1 | L3 |
| 2 | L4 |
| 3 | L2 |
| 4 | L1 |
| 5 | L7 |
| 6 | L2 |
| 7 | L4 |
| 8 | L1 |

**Part C**：UDP：L4 datagram、L3 packet、L2 frame。改用 TCP：L4 變成 segment，其餘不變。

**說明**：PT 在 DHCP 事件裡把 UDP 的 PDU 叫 segment，與課程「UDP＝datagram」不同；以考試的說法 datagram 為準，並可順便提醒玩家兩種叫法都可能看到。

**常見錯誤與反應**

- 把 OSPF 當成 Layer 2：問「它有 source/destination IP 嗎？」
- Part B #3 答 L3：提醒「next-hop MAC 是同一個 LAN 內用的」。
- Part B #6 答 L1：trailer 屬於 Layer 2。
- Part C 答 UDP 的 PDU 是 segment：不算錯到底，但指出標準名稱是 datagram。
