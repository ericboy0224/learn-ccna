---
id: ch02-l01
title: 乙太網路訊框與 MAC 位址：封包的「信封」長什麼樣
days: [5]
videos: [u2n762WG0Vo]
exam: [1.13]
xp: 10
---

## 故事鉤子

你踏上乙太街，路口的告示牌寫著：「本街所有訊息都要裝進標準信封，沒有收件人與寄件人的信，一律退回。」Switchy 從你的口袋裡探出頭：「叮！先認識信封，等一下才看得懂郵差（交換器）怎麼送信。」

## 比喻

叮！Ethernet frame（訊框）就是一個**掛號信封**：

- 信封最前面有一段「鈴聲」（Preamble + SFD），讓收信人先醒過來、對好時鐘。
- 信封上寫「收件人 MAC」「寄件人 MAC」，就像收件地址與寄件地址。
- 信封上還有「內容類型」（Type），寫著裡面是 IPv4 還是 IPv6。
- 信封封口有一個防偽封條（FCS），收信人檢查封條有沒有被動過。

MAC 位址就像**身分證字號**：出廠就燒在網卡裡，全世界理論上不重複。IP 位址則像**戶籍地址**：搬家（換網路）就會變。

## 正式說明

**LAN 是什麼？** LAN（Local Area Network，區域網路）是一個小範圍的網路，例如一層辦公室或你家。**交換器不會切開 LAN，只會把 LAN 變大**；要連接「不同的 LAN」才需要路由器。

**封裝回顧**：Data →（加 L4 標頭）Segment →（加 L3 標頭）Packet →（加 L2 標頭＋尾端）**Frame**。交換器處理的是 Layer 2 的 frame。

**Ethernet frame 欄位**（由左到右）：

| 欄位 | 大小 | 用途 |
|---|---|---|
| Preamble（前導碼） | 7 bytes（56 bits） | 交替的 `10101010`，讓接收端同步時脈 |
| SFD（Start Frame Delimiter，訊框起始分隔） | 1 byte（8 bits） | `10101011`，宣告前導碼結束 |
| Destination MAC | 6 bytes（48 bits） | 收件人 |
| Source MAC | 6 bytes（48 bits） | 寄件人 |
| Type / Length | 2 bytes（16 bits） | ≥ 1536（0x0600）表示 Type；≤ 1500 表示 Length |
| Data（Payload，酬載） | 46–1500 bytes | 封裝的封包（Packet） |
| FCS（Frame Check Sequence，訊框檢查碼） | 4 bytes（32 bits） | 用 CRC（Cyclic Redundancy Check，循環冗餘檢查）偵測傳輸錯誤 |

- Header + Trailer（不含 Preamble/SFD）= 6 + 6 + 2 + 4 = **18 bytes**；連 Preamble + SFD 一起算是 26 bytes。
- 常見 Type 值：`0x0800` = IPv4（十進位 2048）、`0x86DD` = IPv6（十進位 34525）、`0x0806` = ARP（下一課）。
- FCS 只負責「發現」錯誤，發現壞掉的 frame 就丟棄，不會修復。

**MAC 位址（Media Access Control address）**

- 48 bits = 6 bytes = **12 個十六進位字元**，Cisco 習慣寫成 `0c2f.b011.9d00`（每 4 字元一個點）。
- 又稱 BIA（Burned-In Address，燒錄位址），由製造商在出廠時設定。
- 前 24 bits（前 3 bytes，6 個十六進位字元）是 **OUI**（Organizationally Unique Identifier，組織唯一識別碼），代表製造商；後 24 bits 是該廠商給這張網卡的序號。
- 例：`E8BA.7011.2874` 的 OUI 是 `E8BA.70`。

**十六進位（Hexadecimal）速成**：每一位有 16 種值：0–9 再加 A=10、B=11、C=12、D=13、E=14、F=15。第二位的權重是 16，所以 `0x10` = 16、`0x1F` = 31、`0xFF` = 255。一個十六進位字元 = 4 bits，兩個 = 1 byte。

## 考試會怎麼考

1. **「MAC 位址幾 bits？」** 答 48 bits（不是 48 bytes）。IPv4 是 32 bits。
2. **「哪個欄位用來同步接收端時脈？」** Preamble，不是 SFD、也不是 FCS。
3. **「FCS 是什麼演算法？」** CRC。FCS 在 trailer（尾端），不在 header。
4. **找 OUI**：取前 6 個十六進位字元，別被點的位置騙了（`E8BA.70`，在第二組中間切開）。
5. 陷阱：Type 欄位值 ≤ 1500 其實代表 **Length**；2048（0x0800）才是 IPv4。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| Ethernet frame | 乙太網路訊框 | The Layer 2 PDU: a header, the encapsulated packet, and a trailer. |
| Preamble / SFD | 前導碼／訊框起始分隔 | 7 bytes of alternating bits plus a 1-byte delimiter that let the receiver synchronize its clock. |
| MAC address | MAC 位址 | A 48-bit Layer 2 address (12 hex characters) assigned to a network interface when it is made. |
| OUI | 組織唯一識別碼 | The first 24 bits of a MAC address, identifying the manufacturer. |
| BIA (burned-in address) | 燒錄位址 | The MAC address permanently assigned by the manufacturer. |
| FCS | 訊框檢查碼 | The 4-byte trailer field in which the receiver runs a CRC to detect corrupted frames. |
| CRC | 循環冗餘檢查 | The error-detection algorithm used by the Ethernet FCS. |
| Type/Length field | 型態／長度欄位 | A 2-byte field: 1536 or greater indicates the Type of the encapsulated packet, 1500 or less indicates its Length. |

## 記憶口訣

Frame 欄位大小：**7 1 6 6 2 ... 4**（前導碼 7、SFD 1、目的 6、來源 6、型態 2、尾端 FCS 4）。
「**先目的後來源**」：Ethernet 信封先寫收件人，再寫寄件人。

## Check-in

**Q1.** A device has the MAC address `3C5A.B4F1.0A22`. What is its OUI?
A. 3C5A.B4F1　B. 3C5A.B4　C. F1.0A22　D. 3C5A

**Q2.** Which Ethernet frame field allows the receiver to detect transmission errors?
A. Preamble　B. SFD　C. Type　D. FCS

**Q3.** True or False: A MAC address is 48 bytes long.

<!-- AI-ONLY -->
**Q1** 答案：B（`3C5A.B4`，前 3 bytes＝前 6 個十六進位字元）。
中文大意：某設備的 MAC 是 3C5A.B4F1.0A22，它的 OUI 是什麼？
**Q2** 答案：D。FCS 用 CRC 偵測錯誤；Preamble 負責時脈同步；SFD 標示前導碼結束；Type 指出封裝的協定。
中文大意：哪個 frame 欄位讓接收端偵測傳輸錯誤？
**Q3** 答案：False。MAC 是 48 **bits**（6 bytes）。若答錯，追問「1 byte 幾 bits？」，並提醒 IPv4 位址是 32 bits。
中文大意：「MAC 位址長 48 bytes」對或錯？
<!-- /AI-ONLY -->

## 來源

- IEEE 802.3 Ethernet 標準：https://standards.ieee.org/ieee/802.3/
- EtherType 與 Type/Length 門檻 1536（0x0600）、payload 46–1500：https://en.wikipedia.org/wiki/EtherType （輔助；以 IEEE 802.3 為準）
