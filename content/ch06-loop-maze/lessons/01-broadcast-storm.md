---
id: ch06-l01
title: 廣播風暴：為什麼備援會變成災難
days: [20]
videos: [j-bK-EFt9cY]
exam: [2.5]
xp: 10
---

## 故事鉤子

凌晨三點，封包城的 NOC 警報全亮：所有交換器的燈都在瘋狂閃，沒有任何人能上網。路由老大 Rooty 一句話不說，指著機房牆上的拓樸圖，用紅筆圈出三台交換器圍成的那個三角形。

叮！小交 Switchy 小聲說：「為了『保險』多拉的那條備援線……好像就是兇手。」

## 比喻

想像一條**環狀捷運線**，車站廣播有一個怪規定：「聽到廣播的人，要把它向**其他所有方向**再喊一遍」。

- 如果是一條直線，廣播喊到終點站就沒人可傳了，結束。
- 如果是一個圈，廣播會沿著環一路喊下去、永遠繞回來，沒有人會喊停。
- Ethernet 的 frame 沒有「保存期限」，沒有人會把它回收。

這就是 Layer 2 loop。IP 封包有 TTL（Time To Live，每過一台路由器減 1，歸零就丟棄）能救自己；**Ethernet frame header 沒有 TTL**，一旦繞圈就永遠繞。

> 比喻在此為止：真實的 Ethernet frame 不是「被人喊出去」，而是交換器對 broadcast／unknown unicast 做 flooding；環狀捷運只是幫你想像「沒有壽命、會一直繞」這件事。另外，單純一個三角形裡，一個 broadcast 會變成順時針、逆時針各一份持續繞圈；只有當拓樸中有更多備援線（更多分岔）時，副本才會倍增。

## 正式說明

### 為什麼要有備援

- 網路要 24x7 運作，單點故障（single point of failure）不可接受。
- 設計原則：每個重要環節都有備用路徑（多條上行、多台交換器）。
- 一般 PC 通常只有一張網卡（NIC，Network Interface Card），只接一台交換器，所以備援主要做在**交換器之間**。

### 備援帶來的新問題：Layer 2 loop

```
        PC1 (10.0.0.1)
          |
        [SW1]
        /    \
     [SW2]──[SW3]
       |
     PC2 (10.0.0.2)
```

PC1 為了找 PC2，送出 ARP（Address Resolution Protocol）request，目的 MAC 是全 F 的 broadcast。交換器對 broadcast 與 unknown unicast（目的 MAC 不在 MAC address table 的單播）的處理你在 ch02 學過：**從除了進來那個介面以外的所有介面 flood 出去**。

1. SW1 把 frame 從兩個方向各送一份給 SW2、SW3。
2. SW2 收到後 flood 給 SW3（與 PC2）；SW3 收到後 flood 給 SW2。
3. 兩份 frame 沿順時針、逆時針永遠轉圈。交換器沒有任何機制把它們丟掉，而每一個新的 broadcast 又會再加進來。

結果有兩種災難：

| 現象 | 名稱 | 說明 |
|---|---|---|
| 鏈路被 broadcast 塞爆，正常流量過不去 | **broadcast storm**（廣播風暴） | 頻寬與設備處理能力被耗盡，整個 LAN 癱瘓 |
| 同一個來源 MAC 一直從不同介面進來，MAC address table 不停改寫 | **MAC address flapping** | 交換器每次收到 frame 都用 source MAC 重新學習，位置一直跳 |

交換器偵測到 MAC 跳動時，常會在 log 裡出現這種訊息（確切格式依平台與版本，以實機為準）：

```
%SW_MATM-4-MACFLAP_NOTIF: Host 0000.0c11.2233 in vlan 1 is flapping between port Gi0/1 and port Gi0/2
```

### STP 登場

- **STP**（Spanning Tree Protocol，擴展樹協定）= IEEE **802.1D**，也就是 classic STP。
- 因為 loop 太致命，Cisco Catalyst 交換器預設就會執行 STP。其他廠商的預設行為不一定相同，以各自文件為準。
- 做法：把冗餘的介面放進 **blocking** 狀態（不轉送使用者資料 frame、不學 MAC），主要路徑壞掉時，再把它變成 **forwarding**。
- forwarding 的介面正常收送所有流量；blocking 的介面不轉送使用者資料，但仍會**接收 BPDU**（Bridge Protocol Data Unit，橋接協定資料單元，交換器之間交換 STP 資訊的訊息）。
- 收斂後的 802.1D 網路裡，**只有 root bridge 產生 Hello BPDU**（預設每 2 秒），其他交換器從自己的 designated port 往下游轉送。細節在後面的 lesson。
- 交換器介面收到 BPDU，通常代表對面接的是跑 STP 的設備（交換器或 bridge）。一般 PC 不跑 STP，所以不會送；但某些設備（例如有橋接功能的路由器、或惡意的主機）也可能送出 BPDU，後面會學到防範機制。

> 小提醒：STP 的名詞裡一直出現 **bridge**。bridge 是交換器的前身（功能類似，但以軟體為主、埠較少），在 STP 的語境中看到 bridge 就**心裡換成 switch**。

套用 STP 後，三角形變成：

```
        [SW1]
        /    \
     [SW2]──X──[SW3]      X = 某一端被 blocking，這條線上不轉送資料
```

這就是「樹」（tree）：全網任兩點之間只有一條作用中的路徑；某條線壞了，STP 會重新計算，把原本 blocking 的介面變成 forwarding。

## 考試會怎麼考

1. **Loop 的症狀**：broadcast storm、MAC address flapping、設備負載升高、網路癱瘓。
2. **陷阱：為什麼 Layer 3 不會永遠繞圈而 Layer 2 會？** 因為 IP header 有 TTL，Ethernet header 沒有。
3. STP 的標準號碼是 **802.1D**；Rapid STP 是 802.1w（後面 L08 會學）。CCNA 200-301 的 2.5 條目以 Rapid PVST+ 為主，classic 802.1D 是理解它的基礎。
4. **Blocking port 不是壞掉**：它不轉送資料、不學 MAC，但仍會接收 BPDU。
5. 收到 BPDU 的埠，對面是跑 STP 的設備，不是普通終端機。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| Layer 2 loop | 第 2 層迴圈 | A condition in which frames circulate endlessly between switches because redundant paths are all forwarding. |
| broadcast storm | 廣播風暴 | Excessive broadcast traffic that consumes bandwidth and device resources until the network becomes unusable. |
| MAC address flapping | MAC 位址跳動 | The same source MAC address is learned on different ports in rapid succession. |
| STP (802.1D) | 擴展樹協定 | A protocol that blocks redundant ports to create a loop-free Layer 2 topology. |
| BPDU | 橋接協定資料單元 | The message that switches exchange to run Spanning Tree Protocol. |
| blocking port | 封鎖埠 | A port that does not forward user data frames or learn MAC addresses but still receives BPDUs. |

## 記憶口訣

「Ethernet 沒 TTL，繞圈沒人管；STP 擺路障，blocking 擋一半。」

## Check-in

**Q1.** Why does an IP packet not circulate forever between routers, while an Ethernet frame can circulate forever between switches in a loop?
A. Routers do not forward broadcasts, and switches do.
B. The IP header has a TTL field and the Ethernet header does not.
C. Switches have no MAC address table.
D. Ethernet frames are always sent to a multicast address.

**Q2.（Choose two.）** Which two symptoms are caused by a Layer 2 loop?
A. MAC address flapping　B. Routing table entries disappearing　C. Broadcast storm　D. Shorter DHCP lease times

**Q3.** What can an interface in the STP blocking state do?
A. Forward all data frames
B. Receive BPDUs but not forward user data frames
C. Neither receive nor send anything
D. Forward data frames but not BPDUs

<!-- AI-ONLY -->
**Q1 答案：B。** 中文大意：為什麼 IP 封包不會在路由器之間永遠繞圈，而 Ethernet frame 在有 loop 的交換器之間會？IP header 有 TTL，每過一台路由器減 1、歸零就丟棄；Ethernet header 沒有 TTL，frame 沒有壽命上限。A 錯：路由器不轉送 broadcast 與迴圈無直接因果；C 錯：交換器有 MAC address table；D 錯：與目的位址類型無關。
**Q2 答案：A、C。** 中文大意：選兩個 Layer 2 loop 造成的症狀。MAC flapping（source MAC 反覆從不同介面進來）與 broadcast storm（流量塞爆）。B、D 與 L2 loop 無關。若玩家只答一個，說「你抓到其中 1 個」，提示兩個症狀分別影響「MAC table」與「頻寬」。
**Q3 答案：B。** 中文大意：STP blocking 狀態的介面能做什麼？不轉送使用者資料 frame、不學 MAC，但仍接收 BPDU。A 是 forwarding；C 錯，因為收不到 BPDU 就無法得知拓樸變化；D 與 blocking 相反。注意：本課只說 blocking 會「接收」BPDU，是否送出 BPDU 留到 L04 狀態表。
<!-- /AI-ONLY -->

## 來源

- Cisco：Understanding Rapid Spanning Tree Protocol (802.1w)（搜尋結果摘要所見：802.1D 定義五種 port state，Rapid 版把 disabled／blocking／listening 合併為 discarding）— https://www.cisco.com/c/en/us/support/docs/lan-switching/spanning-tree-protocol/24062-146.html
- CCNA 200-301 Official Cert Guide Vol 1，Chapter 9（Spanning Tree Protocol Concepts；搜尋結果列出 2.5.a／2.5.b／2.5.c 子項目）— https://www.oreilly.com/library/view/ccna-200-301-official/9780135768464/ch09.xhtml
- NetworkLessons／ExtremeXOS 對 blocking 狀態的描述（不轉送、不學 MAC、仍收 BPDU；第三方文件，僅作交叉參考）— https://networklessons.com/switching/spanning-tree-port-states
- 未能逐條查證（cisco.com 與 oreilly.com 無法直接開啟，只能看搜尋摘要）：MACFLAP log 的精確格式、「Cisco 交換器預設啟用 STP」的官方原文、blocking 埠是否送出 BPDU（見 L04）。
