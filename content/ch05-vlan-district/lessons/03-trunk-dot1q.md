---
id: ch05-l03
title: Trunk 與 802.1Q：一條線載多個 VLAN
days: [17]
videos: [Jl9OOzNaBDU]
exam: [2.1, 2.2]
xp: 10
---

## 故事鉤子

住宅區擴建了：工程部的人分散在 2 樓與 5 樓，兩樓各有一台交換器。Rooty 看了看機房：「兩台交換器之間，你要拉幾條線？」你算了算：VLAN 10 一條、VLAN 30 一條、以後 VLAN 40、50……叮！Switchy 倒抽一口氣：「埠會被用光啦！有沒有『一條線包辦所有 VLAN』的方法？」

## 比喻

**主幹（trunk）就像多線道的高速公路，VLAN tag 就是車上的貼紙。** 每輛車（frame）上高速公路前，貼一張貼紙寫著「我是 10 號社區的」。下交流道的交換器看貼紙，就知道這輛車要進哪個社區。只有一種車不貼貼紙：**native VLAN** 的車——收費站規定「沒貼貼紙的車，一律當 native VLAN 的車」。

（比喻在此為止：真實的 tag 是插進 Ethernet header 的 4 bytes，不是外加貼紙；而且 trunk 不是「多條線道各走各的」，所有 VLAN 的 frame 共用同一條實體鏈路與頻寬。）

## 正式說明

**Access port vs Trunk port**

| | access port | trunk port |
|---|---|---|
| 載運的 VLAN | 只有 1 個 | 多個 |
| 常接什麼 | PC、印表機 | 交換器、路由器（router-on-a-stick） |
| frame 有沒有 tag | 不加 tag（untagged） | 加 tag（tagged），native VLAN 例外 |

**兩種 trunk 封裝協定**

- **ISL（Inter-Switch Link）**：Cisco 私有的舊式 trunk 封裝，已被 802.1Q 取代；許多新型平台只支援 802.1Q（各型號是否支援以官方文件為準）。CCNA 只要知道它存在、是 Cisco 私有。
- **IEEE 802.1Q（簡稱 dot1q）**：業界標準，CCNA 的重點。

**802.1Q tag 的結構**

tag 長 **4 bytes（32 bits）**，插入 Ethernet header 的 **Source MAC 與 Type/Length 欄位之間**：

```
原本 frame： | Dest MAC | Src MAC | Type/Len | Payload | FCS |

加了 tag：   | Dest MAC | Src MAC | [ 802.1Q tag 4 bytes ] | Type/Len | Payload | FCS |

802.1Q tag (32 bits)
┌──────────────────┬──────────────────────────────────┐
│ TPID  16 bits    │ TCI  16 bits                     │
│ 固定 0x8100      │ PCP 3 │ DEI 1 │ VID 12 bits      │
└──────────────────┴──────────────────────────────────┘
```

- **TPID（Tag Protocol Identifier）**：16 bits，固定為 `0x8100`，位置剛好落在原本 Type/Length 欄位的位置，告訴接收端「這是 802.1Q 標記過的 frame」。
- **TCI（Tag Control Information）** 由三個子欄位組成：
  - **PCP（Priority Code Point）**：3 bits，用於 **CoS（Class of Service）**，讓重要流量優先。
  - **DEI（Drop Eligible Indicator）**：1 bit，標記壅塞時可以被優先丟棄的 frame（舊版標準稱為 CFI）。
  - **VID（VLAN ID）**：**12 bits**，真正標示 frame 屬於哪個 VLAN。

tag 加進去後 frame 變長，所以交換器會重新計算 FCS（Frame Check Sequence，frame 尾端的檢查碼）；你不需要手動處理。

**VLAN 範圍**：12 bits 有 2^12 = 4096 個值，但 0（只帶優先權、不屬任何 VLAN）與 4095（保留）不能當 VLAN ID，實際可用 **1–4094**。

- **normal range**：1–1005（其中 1002–1005 是預設保留給 FDDI/Token Ring）
- **extended range**：1006–4094。考綱 2.1 只要求 normal range；extended range 的限制（例如與 VTP 版本的關係）之後遇到再說，不在本課範圍。

**Native VLAN**（dot1q 專有，ISL 沒有）

- 每個 trunk 埠預設 native VLAN = **VLAN 1**，可以**逐埠**修改（不是全域設定）。
- **屬於 native VLAN 的 frame，從 trunk 送出時不加 tag。**
- 交換器從 trunk 收到**沒 tag** 的 frame 時，一律當作屬於**自己這端設定的 native VLAN**。
- 所以兩端 native VLAN **必須一致**。不一致時，trunk 通常仍然是 up 的，但 untagged 的 frame 會被放進錯的 VLAN，造成怪問題。

```
  SW2 的 trunk native=10         SW1 的 trunk native=30
  VLAN10 的 PC ─▶ SW2 ──(不加 tag)──▶ SW1：「沒 tag → 一定是 VLAN30」
                                      frame 被放進 VLAN30，到不了 VLAN10 的目的地
```

常見的安全建議：把 native VLAN 改成**沒人在用的 VLAN**，並且兩端一致（具體的攻擊手法與防護，等 ch11 安全章再談）。設定指令在下一課。

## 考試會怎麼考

1. 802.1Q tag：**4 bytes**、插在 **Source MAC 與 Type/Length 之間**、TPID = `0x8100`、VID = **12 bits**。哪個欄位標示 VLAN？VID（不是 TPID，不是 TCI 整個）。
2. 可用 VLAN ID：**1–4094**（0 與 4095 保留）；normal 1–1005，extended 1006–4094。
3. **陷阱**：native VLAN 的 frame 在 trunk 上是 **untagged**，不是「tag 為 1」。
4. **陷阱**：native VLAN 不一致 → trunk 通常不會斷，但 untagged 流量會進錯 VLAN，同時 CDP 可能報 native VLAN mismatch 的日誌；這是常見的排錯題。（不一致也可能引發其他副作用，STP 之後再學，目前只要記得「兩端必須一致」。）
5. ISL 是 Cisco 私有；802.1Q 是 IEEE 標準；只有 dot1q 有 native VLAN。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| trunk port | 主幹埠 | A switchport that carries traffic for multiple VLANs. |
| IEEE 802.1Q (dot1q) | IEEE 標準 VLAN 標記 | The IEEE standard that inserts a 4-byte VLAN tag into the Ethernet header. |
| ISL (Inter-Switch Link) | 交換器間連結 | An old Cisco-proprietary trunking protocol. |
| TPID (Tag Protocol Identifier) | 標籤協定識別碼 | A 16-bit field that is always 0x8100 in an 802.1Q tag. |
| VID (VLAN ID) | VLAN 編號欄位 | The 12-bit field that identifies the VLAN of the frame. |
| native VLAN | 原生 VLAN | The VLAN whose frames are sent untagged over a dot1q trunk. |
| normal / extended range | 一般／延伸範圍 | VLANs 1-1005 are normal range; VLANs 1006-4094 are extended range. |

## 記憶口訣

**「T-P-I-D 是 8100；V-I-D 十二位元；一共四個 byte。」** 以及 **「沒貼貼紙 = 本地人（native）」**。

## Check-in

**Q1.** Which field of an 802.1Q tag carries the VLAN number, and how many bits does it have?

A. TPID, 16 bits　B. PCP, 3 bits　C. VID, 12 bits　D. DEI, 1 bit

**Q2.** The Gi0/1 trunk port on SW1 uses native VLAN 1. The Gi0/1 trunk port on SW2 uses native VLAN 99. A host in VLAN 99 on SW2 sends a frame to a host in VLAN 99 on SW1. What happens?

A. The frame is delivered normally because trunks carry all VLANs
B. SW2 sends the frame untagged; SW1 treats it as VLAN 1, so the destination host does not receive it
C. SW2 tags the frame with VLAN 1 and SW1 forwards it to VLAN 99
D. The trunk goes down immediately because of the mismatch

**Q3.** Which two statements about 802.1Q are true? (Choose two.)

A. Frames in the native VLAN are sent untagged on the trunk
B. The TPID value is 0x8100
C. The tag is 2 bytes long
D. Extended-range VLANs are 1-1005

<!-- AI-ONLY -->
**Q1 答案**：C。VID 是 12 bits，真正存放 VLAN 編號。TPID 固定 0x8100 用於辨識；PCP 管 CoS 優先權；DEI 標記可丟棄。
中文大意：802.1Q tag 中哪個欄位存放 VLAN 編號？幾 bits？

**Q2 答案**：B。SW2 的 native VLAN 是 99，所以 VLAN 99 的 frame 以 untagged 送出。SW1 收到 untagged frame 就當作自己的 native VLAN（1），frame 被放進 VLAN 1，VLAN 99 的主機收不到。A 錯；C 錯（native VLAN 不加 tag，而且 SW2 不會改成 VLAN 1）；D 錯（trunk 通常仍 up，CDP 可能顯示 native VLAN mismatch 日誌）。
中文大意：兩端 native VLAN 不同（1 與 99），VLAN 99 的 frame 會怎樣？

**Q3 答案**：A、B。C 錯（tag 是 4 bytes）；D 錯（extended 是 1006–4094，normal 才是 1–1005）。
中文大意：關於 802.1Q 哪兩項正確？

答錯補救：用「沒貼貼紙的車一律算 native」比喻，讓玩家自己推演 Q2；並提醒比喻的限制。
<!-- /AI-ONLY -->

## 來源

- 802.1Q tag 欄位（TPID 0x8100、TCI = PCP 3 bits + DEI 1 bit + VID 12 bits）、VID 0 與 4095 保留、DEI 前身為 CFI：IEEE 802.1Q 的說明（以 Wikipedia 為整理；未直接取得 IEEE 標準原文，標準編號與欄位以 IEEE 802.1Q 為準）— https://en.wikipedia.org/wiki/IEEE_802.1Q
- VLAN normal range 1–1005、extended range 1006–4094：Cisco IOS／Catalyst 設定指南（搜尋結果摘要）— https://www.cisco.com/en/US/docs/general/Test/dwerblo/broken_guide/vlans.html
- 預設 native VLAN 為 VLAN 1、`switchport trunk native vlan` 設定 untagged 流量所屬 VLAN、兩端須一致：Catalyst 2960 Software Configuration Guide（搜尋結果摘要；官方 PDF 未能直接開啟）— https://www.manualsonline.com/manuals/mfg/cisco_systems/2960_12.html?p=238
- 「CDP 會報 native VLAN mismatch」（`%CDP-4-NATIVE_VLAN_MISMATCH`）：Cisco Community 知識庫（非官方文件，僅作輔證；找不到對應的官方文件頁面）— https://community.cisco.com/t5/networking-knowledge-base/cdp-4-native-vlan-mismatch-native-vlan-mismatch/ta-p/3817515
- 考綱 2.2（trunk ports、802.1Q、native VLAN）：https://learningcontent.cisco.com/documents/200-301-CCNA-v1.0.pdf
- 其餘事實來自逐字稿 Jl9OOzNaBDU。ISL 是否被特定平台支援：未能驗證，正文已改成「以官方文件為準」。
