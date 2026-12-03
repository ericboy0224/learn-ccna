---
id: ch07-l01
title: 動態路由入門：讓路由器自己學路
days: [24]
videos: [xSTgb8JLkvs]
exam: [3.1, 3.2, 3.3]
xp: 10
---

# 動態路由入門：讓路由器自己學路

╔═ 第 7 章 · 動態路由高速公路 ═╗

## 故事鉤子

Rooty 把你帶到機房牆邊，牆上貼滿手寫的 `ip route` 便條紙，有些已經發黃。「分公司又加了三個網段，我昨天寫了四十條路由。今天有一條 link 斷了，沒人知道，封包一直往死路開。」他看著你，「路徑，永遠要先問下一跳在哪。可是我不想再當人肉導航了。」

## 比喻

叮！Switchy 跳出來：靜態路由像「紙本地圖」：每條路都是你親手畫的，路封了地圖也不會改。動態路由像「導航 App」：每台路由器（路口的交通警察）會互相用無線電報路況，「前面 192.168.4.0/24 這條路我知道怎麼走！」「某某路封閉了！」，大家自動換路線。

> 小鉤子：路口警察只跟「隔壁警察」講話，那他怎麼知道整個城市的樣子？先記住這個問題，後面分曉。

> **比喻在此為止：** 導航 App 通常靠中央伺服器統一指路，路由器之間沒有中央大腦，是彼此對等地交換資訊；而且「只跟隔壁講話」是 distance vector 的特性，link state（OSPF）會把資訊 flood 給整個區域。

## 正式說明

**動態路由協定（dynamic routing protocol）** 的基本行為：

1. 路由器彼此發現並建立**鄰居關係（neighbor / neighborship）**；進一步完成完整資料庫同步的關係在 OSPF 中稱為**完整鄰接（full adjacency）**（後文 OSPF 會細分「2-Way 鄰居」與「Full 鄰接」的差別）。
2. 鄰居之間交換路由資訊：直連網路 + 從別人學來的網路。這個動作叫 **advertise（宣告）**。
3. 同一目的地如果學到多條路，用 **metric（度量值）** 選最好的，**metric 越小越好**（概念就像 STP 的 root cost）。
4. 路徑壞了，路由器自動把失效路由移除，若有次佳路徑就自動換上。

| 比較 | 靜態路由 | 動態路由 |
|---|---|---|
| 設定方式 | 手動 `ip route` | 啟用協定，自動學 |
| 新網段出現 | 每台都要改 | 自動廣播出去 |
| 鏈路故障 | 路由器不知道，繼續送往死路 | 自動移除/換路 |
| 資源消耗 | 幾乎沒有 | 要吃 CPU、記憶體、頻寬 |
| 適合 | 小型網路、stub 末端、default route | 中大型網路 |

**路由的兩種粒度（考綱 3.3 會看到）：**

- **network route（網路路由）**：目的地是一個網段，遮罩長度小於 /32，例如 `192.168.4.0/24`。
- **host route（主機路由）**：目的地是單一位址，遮罩 `/32`。設定 IP 時，路由表會自動長出 `L`（local）的 /32 路由；手動設則用 `ip route 10.9.9.9 255.255.255.255 <next-hop>`。

### 路由協定怎麼分類

先分「地盤」：

- **IGP（Interior Gateway Protocol，內部閘道協定）**：在**同一個 AS（Autonomous System，自治系統，也就是同一個組織，例如一間公司）內**交換路由。
- **EGP（Exterior Gateway Protocol，外部閘道協定）**：在**不同 AS 之間**（公司與 ISP、ISP 與 ISP）交換路由。現代只剩 **BGP（Border Gateway Protocol）**。

再分「演算法」（協定用什麼流程分享資訊、算最佳路徑）：

```
                     路由協定
          ┌─────────────┴──────────────┐
         IGP                          EGP
   ┌───────┴────────┐                  │
 Distance Vector   Link State      Path Vector
  RIP, EIGRP      OSPF, IS-IS         BGP
```

### Distance Vector vs Link State

| | Distance Vector（距離向量） | Link State（鏈路狀態） |
|---|---|---|
| 代表 | RIP、EIGRP | OSPF、IS-IS |
| 分享什麼 | 「我知道的網路 + 我到那裡的 metric」 | 「我每個介面/鄰居的狀態」，所有路由器湊出同一張地圖 |
| 誰算路 | 相信鄰居說的 | 每台自己用地圖獨立計算 |
| 外號 | **routing by rumor**（謠言式路由） | 每台都有完整全貌 |
| 資源 | 較省 | 較吃 CPU/記憶體 |
| 收斂速度 | 較慢 | 通常較快 |

*Distance* 就是 metric，*Vector* 就是方向（next hop）：DV 路由器只知道「走那邊、距離 X」，不知道牆後面是什麼。

## 考試會怎麼考

1. **「Routing by rumor」是誰？** Distance Vector（不是 link state，也不是 path vector）。
2. **協定歸類題**：RIP、EIGRP = DV；OSPF、IS-IS = LS；BGP = path vector（唯一現役 EGP）。EIGRP 常被誤當 link state，要小心。
3. **IGP 包含 DV 與 LS 兩種**，不要把 "IGP" 當成 "link state" 的同義詞。
4. 動態路由的優點：新網段自動學、故障自動換路。缺點：耗資源。
5. 陷阱：host route 是 `/32`，不是「連到某台主機的靜態路由」才算；`L` 路由本身就是 host route。

## Exam Keywords

| English term | 中文 | One-line definition (exam wording) |
|---|---|---|
| dynamic routing protocol | 動態路由協定 | A protocol that lets routers automatically learn and share routes with neighbors. |
| IGP / EGP | 內部／外部閘道協定 | IGP exchanges routes within one autonomous system; EGP exchanges routes between autonomous systems (BGP). |
| distance vector | 距離向量 | Routers share known networks and their metric with neighbors; known as "routing by rumor" (RIP, EIGRP). |
| link state | 鏈路狀態 | Each router builds the same map of the network and calculates routes itself (OSPF, IS-IS). |
| path vector | 路徑向量 | The algorithm type used by BGP, the only EGP in use today. |
| host route | 主機路由 | A route to a single address with a /32 mask. |

## 記憶口訣

- **「我 DV，你 LS」**：RIP、EIGRP 是 **D**istance **V**ector；OSPF、IS-IS 是 **L**ink **S**tate。
- 內部用 **I**GP（**I**nside），外部用 **E**GP（**E**xit 出國）。

## Check-in

**Q1.** What nickname is commonly used to describe how Distance Vector routing protocols share routing information?
- A. Map-building routing
- B. Routing by rumor
- C. Shortest-path flooding
- D. Path-vector peering

**Q2.** An enterprise needs to exchange routing information with an external ISP (between two different Autonomous Systems). Which protocol category and specific protocol are used in modern networks?
- A. IGP; OSPF
- B. IGP; EIGRP
- C. EGP; BGP
- D. EGP; RIPv2

**Q3.** Which two routing protocols are **Link State** IGPs? (Choose two.)
- A. RIP
- B. OSPF
- C. EIGRP
- D. IS-IS

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：形容 Distance Vector 路由協定運作方式的常見外號是什麼？
解析：**Routing by rumor（謠言式路由）**，因為路由器只相信直連鄰居報過來的「網段 + metric」，不掌握全網完整拓樸地圖。

**Q2 答案：C。**
中文大意：企業與外部 ISP（不同 AS 之間）交換路由，應使用哪一類與哪一個現代協定？
解析：不同 AS 之間使用 **EGP（Exterior Gateway Protocol）**，現代網際網路唯一現役的 EGP 就是 **BGP**。

**Q3 答案：B、D。**
中文大意：下列哪兩個是 Link State（鏈路狀態）IGP？（複選兩項）
解析：**OSPF** 與 **IS-IS** 屬於 Link State；RIP 與 EIGRP 屬於 Distance Vector（EIGRP 常被誤當 Link State，要特別注意）。

**答錯引導：** Q3 若誤選 C（EIGRP），提醒口訣「RIP、EIGRP 是 DV；OSPF、IS-IS 才是 LS」。
<!-- /AI-ONLY -->

## 來源

- Cisco Support — IP Routing Protocols Overview（IGP / EGP、Distance Vector / Link State / Path Vector）：https://www.cisco.com/c/en/us/tech/ip/ip-routing/index.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 3.1, 3.2, 3.3）：https://learningnetwork.cisco.com/s/ccna-exam-topics
