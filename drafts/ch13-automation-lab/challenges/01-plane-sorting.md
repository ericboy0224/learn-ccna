---
id: ch13-c01
type: matching
xp: 30
topics: [planes, data-plane, control-plane, management-plane, sdn]
---

## 任務

Rooty 在白板上貼了十二張功能卡片：「分類。分錯一張，Hex 就多一個入侵口。」把每張卡片放進 **Data / Control / Management** 三個 plane 之一。接著回答：如果導入 SDN controller，哪些卡片的功能「最可能被集中」？

English task: *Classify each of the 12 network functions into the data plane, control plane, or management plane. Then identify which plane is centralized by an SDN controller and whether a traditional network uses a distributed or centralized control plane.*

## 拓樸（資料）

```
 卡片：
  1. 查路由表後，把封包從 Gi0/1 轉出去
  2. OSPF 與鄰居交換 LSA、算出路由
  3. 用 SSH 連進路由器改設定
  4. NAT 把來源 IP 換成公網 IP
  5. ARP 學到下一跳的 MAC 並建立 ARP table
  6. NTP 讓設備時間準確
  7. 交換器依目的 MAC 轉送 frame，查不到就 flood
  8. STP 決定哪些埠要 block
  9. Syslog 記錄介面 down 事件
 10. ACL 判斷封包放行或丟棄
 11. SNMP 讓監控系統查詢設備狀態
 12. 交換器透過學習來源 MAC 建立 MAC address table
```

## 驗收條件

- 12 張卡片全部分類到正確的 **data plane / control plane / management plane**。
- 說出 SDN controller 集中的是哪個 plane，並從卡片中指出至少兩項對應功能。
- 指出傳統網路的 data plane 與 control plane 屬於 **distributed** 還是 **centralized**。
- 加分：說出 data plane 高速轉送使用的專用晶片與記憶體名稱（**ASIC / TCAM**）。

English check: *All 12 items are correctly mapped to data, control, or management plane; control plane is identified as centralized in SDN and distributed in traditional networks.*

## 提示

- **L1**：問自己「這個功能是在『搬運使用者資料』、『幫搬運做決定的準備工作』，還是『管理設備本身』？」
- **L2**：「建立表格」類功能（路由表、ARP、MAC table、STP）偏向 control plane；「使用表格轉送或判斷放行」偏向 data plane；「連進去管、記錄、校時、監控」偏向 management plane。
- **L3**：NAT 與 ACL 算 data plane（它們發生在轉送過程）。其餘慢慢分類，注意第 12 張是「學習 MAC」（建表）而非「查表轉送」。

## AI-ONLY

**標準答案**

| 卡片 | Plane |
|---|---|
| 1 | Data |
| 2 | Control |
| 3 | Management |
| 4 | Data |
| 5 | Control |
| 6 | Management |
| 7 | Data |
| 8 | Control |
| 9 | Management |
| 10 | Data |
| 11 | Management |
| 12 | Control |

- SDN 集中的是 **control plane**（例如卡片 2 的算路、5、8、12 這類建表功能，集中程度依產品而異）。
- 傳統網路：data plane 與 control plane 都是**分散式**，每台設備各有一套。
- 加分：ASIC（Application-Specific Integrated Circuit）、TCAM（Ternary Content-Addressable Memory）。

**常見錯誤**

- 把 NAT（4）或 ACL（10）放 control plane：它們是轉送流程的一部分，屬 data plane。
- 把 NTP（6）放 control plane：NTP 只負責校時，不影響轉送決策，屬 management plane。
- 把 ARP（5）放 data plane：ARP 訊息本身不是使用者資料，用來建 ARP table，屬 control plane。
- 說「SDN 集中 data plane」：錯，集中的是 control plane。

**評分**：12 張全對 + 兩個口頭問題都對 = 一次過（30 XP）。
