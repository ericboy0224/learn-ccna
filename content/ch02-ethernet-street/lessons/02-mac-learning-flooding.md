---
id: ch02-l02
title: 交換器怎麼學位址：Learning、Flooding、Forwarding
days: [5]
videos: [u2n762WG0Vo]
exam: [1.13]
xp: 10
---

## 故事鉤子

乙太街的郵局剛開張，櫃台後面的小抄（MAC address table）是**空白**的。第一封信進來，收件人住哪？沒人知道。Switchy 擦著汗：「叮！別慌，郵差有一套聰明又懶惰的辦法。」

## 比喻

叮！把 Switch 想成**公寓大樓的警衛**，每個埠口（interface）是一扇門：

1. 有人從 1 號門拿信進來，信封寫寄件人「小明」→ 警衛在小抄記下「小明住 1 號門」（**Learning 學習**）。
2. 收件人是「小華」，小抄查不到 → 警衛把信的副本丟進**所有其他門**（**Flooding 氾洪**）。不是小華的人看到就丟掉。
3. 小華回信了 → 警衛記下「小華住 3 號門」。下次寄給小華的信，直接送 3 號門（**Forwarding 轉送**）。

## 正式說明

交換器的三個核心動作，靠 **MAC address table**（又稱 CAM table）完成：

| 動作 | 看哪個欄位 | 做什麼 |
|---|---|---|
| **Learn** | **Source MAC** | 把「來源 MAC ↔ 收到 frame 的 interface」記進表中 |
| **Forward** | Destination MAC | 目的在表中 → 只從對應 interface 送出（known unicast） |
| **Flood** | Destination MAC | 目的不在表中 → 從**除了入口以外的所有 interface** 送出（unknown unicast） |

三種 frame 名詞：

- **Unicast（單播）**：目的是單一裝置。表中查得到＝**known unicast**，查不到＝**unknown unicast**。
- **Broadcast（廣播）**：目的是 `FFFF.FFFF.FFFF`，所有人都要收，交換器也是 flood。
- 結論：**Flood 的是 unknown unicast 與 broadcast**；known unicast 不 flood。

**Dynamic MAC address**：交換器自己學到的位址（不是人工設定）。若 **5 分鐘（300 秒）** 沒再從該 MAC 收到 frame，這筆紀錄會被清除，稱為 **aging（老化）**。

**兩台交換器的情形**：

```
 PC1 ──Fa0/1─[SW1]─Fa0/3 ═════ Fa0/3─[SW2]─Fa0/1── PC3
 PC2 ──Fa0/2─┘                          └─Fa0/2── PC4
```

PC1 → PC3 的第一個 frame 先被 SW1 flood；SW2 也從 Fa0/3 學到「PC1 在 Fa0/3」。注意：**表中的 interface 不代表那台設備直接接在那個埠**，只代表「要走這個埠才到得了它」。所以 SW1 看 PC3 與 PC4，都顯示在 Fa0/3（都要走「連到 SW2 的那條線」才到得了）。

PC3 回信時：SW2 學到 PC3（Fa0/1），目的 PC1 已知 → 直接從 Fa0/3 送出；SW1 學到 PC3（Fa0/3），目的 PC1 已知 → 直接從 Fa0/1 送給 PC1。

## 考試會怎麼考

1. **「交換器用 frame 的哪個欄位建表？」** Source MAC address（不是 Destination）。
2. **「哪些 frame 會被 flood？」** Broadcast 與 unknown unicast；選項若含 known unicast 就是錯的。
3. **「flood 出哪些埠？」** 除了「接收該 frame 的埠」以外的全部埠。
4. **老化時間**：預設 300 秒（5 分鐘）；`Dynamic` 表示自動學到，非人工設定。
5. 陷阱：MAC table 的 interface 欄位是「出口方向」，不保證設備直接接在該埠；題目常給兩台交換器要你判斷。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| MAC address table | MAC 位址表 | The table in which a switch maps MAC addresses to interfaces. |
| Dynamic MAC address | 動態學習的 MAC | A MAC address learned automatically from the source address of received frames. |
| Aging | 老化 | Removal of a dynamic MAC entry after 5 minutes of inactivity. |
| Unicast | 單播 | A frame destined for a single device. |
| Known unicast | 已知單播 | A unicast frame whose destination MAC is in the MAC address table; it is forwarded out one interface. |
| Unknown unicast | 未知單播 | A unicast frame whose destination MAC is not in the table; the switch floods it. |
| Flood | 氾洪 | Forward a frame out of all interfaces except the one it was received on. |
| Broadcast | 廣播 | A frame sent to FFFF.FFFF.FFFF that every host on the LAN receives. |

## 記憶口訣

**「看來源學習，看目的轉送」**：Source 用來 Learn、Destination 用來 Forward。
**「不認識就洪水，認識就直送」**。

## Check-in

**Q1.** The MAC address table of SW1 is empty. PC1 (on Fa0/1) sends a unicast frame to PC2 (on Fa0/2). SW1 has Fa0/1 through Fa0/4 in use. Which statement is true?
A. SW1 learns PC2's MAC address on Fa0/2 and forwards the frame only to Fa0/2.
B. SW1 learns PC1's MAC address on Fa0/1 and floods the frame out Fa0/2, Fa0/3, and Fa0/4.
C. SW1 learns PC1's MAC address on Fa0/1 and floods the frame out all four interfaces.
D. SW1 drops the frame because the destination MAC address is unknown.

**Q2.** Which two types of frames does a switch flood? (Choose two.)
A. Known unicast　B. Unknown unicast　C. Broadcast　D. Frames with an FCS error

**Q3.** By default, how long does a switch keep a dynamic MAC address entry with no activity before removing it?
A. 60 seconds　B. 120 seconds　C. 300 seconds　D. 600 seconds

<!-- AI-ONLY -->
**Q1** 答案：B。switch 用 frame 的 **source** MAC 學習：PC1 ↔ Fa0/1。PC2 位置未知（unknown unicast）→ flood 到除了進入埠之外的所有埠 Fa0/2、Fa0/3、Fa0/4。C 錯：不會從收到 frame 的埠送回去。
中文大意：SW1 的 MAC table 是空的，PC1 傳 unicast frame 給 PC2，何者正確？
**Q2** 答案：B、C。D 錯：FCS 錯誤的 frame 會被丟棄。若玩家選 A，說明 known unicast 目的在表中，直接轉送。
中文大意：交換器會 flood 哪兩種 frame？
**Q3** 答案：C（300 秒＝5 分鐘）。
中文大意：沒有活動的 dynamic MAC 項目預設多久被移除？
<!-- /AI-ONLY -->

## 來源

- MAC address table 預設老化 300 秒：Cisco IOS XE 17 Configure MAC — https://www.cisco.com/c/en/us/td/docs/switches/lan/c9000/lyr2-fwd/cdp-lldp-mac-udld/cdp-lldp-mac-udld-configuration-guide/c-configure-mac.html
- 考綱 1.13（MAC learning and aging、frame switching、frame flooding、MAC address table）：https://learningnetwork.cisco.com/s/ccna-exam-topics
