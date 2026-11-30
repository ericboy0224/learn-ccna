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
- 如果是一個圈，廣播會沿著環一路喊下去、永遠繞回來；而且**同一句廣播被喊的人越來越多**（因為每個路口都往兩邊分裂）。
- 更慘的是：Ethernet 的 frame 沒有「保存期限」，沒有人會把它回收。

這就是 Layer 2 loop。IP 封包有 TTL（Time To Live，每過一台路由器減 1，歸零就丟棄）能救自己；**Ethernet frame header 沒有 TTL**，一旦繞圈就永遠繞。

> 比喻在此為止：真實的 Ethernet frame 不是「被人喊出去」，而是交換器對 broadcast／unknown unicast 做 flooding；環狀捷運只是幫你想像「沒有壽命、會一直繞」這件事。

## 正式說明

### 為什麼要有備援

- 網路要 24x7 運作，單點故障（single point of failure）不可接受。
- 設計原則：每個重要環節都有備用路徑（多條上行、多台交換器、重要伺服器多張網卡）。
- 一般 PC 只有一張網卡（NIC，Network Interface Card），只能接一台交換器，所以備援主要做在**交換器之間**。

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

PC1 為了找 PC2，送出 ARP request（目的 MAC 是全 F 的 broadcast）。交換器對 broadcast 與 unknown unicast 的處理你在 ch02 學過：**從除了進來那個介面以外的所有介面 flood 出去**。

1. SW1 把 frame 從兩個方向各送一份給 SW2、SW3。
2. SW2、SW3 又各自把它 flood 給對方與其他介面。
3. 兩份 frame 沿順時針、逆時針永遠轉圈，每轉到一台交換器又分裂出更多份。

結果有兩種災難：

| 現象 | 名稱 | 說明 |
|---|---|---|
| 鏈路被 broadcast 塞爆，正常流量過不去 | **broadcast storm**（廣播風暴） | CPU 與頻寬被耗盡，整個 LAN 當機 |
| 同一個來源 MAC 一直從不同介面進來，MAC address table 不停改寫 | **MAC address flapping** | 交換器每次收到 frame 都用 source MAC 重新學習，位置一直跳 |

真實交換器會在 log 裡大喊：

```
%SW_MATM-4-MACFLAP_NOTIF: Host 0000.0c11.2233 in vlan 1 is flapping between port Gi0/1 and port Gi0/2
```

### STP 登場

- **STP**（Spanning Tree Protocol，擴展樹協定）= IEEE **802.1D**，所謂 classic STP。
- 因為 loop 太致命，**所有廠商**的交換器預設都開 STP，不是 Cisco 專屬。
- 做法：把冗餘的介面放進 **blocking** 狀態（等於暫時關掉），平常不轉送使用者資料；主要路徑壞掉時，再把它升成 **forwarding**。
- forwarding 的介面正常收送所有流量；blocking 的介面只收發 **BPDU**（Bridge Protocol Data Unit，橋接協定資料單元）和少數特定流量。
- 交換器預設每 **2 秒**從每個介面送一次 Hello BPDU。收到 BPDU 的介面 = 對面接的是交換器（PC、路由器不跑 STP，不會送 BPDU）。

> 小提醒：STP 的名詞裡一直出現 **bridge**。bridge 是交換器的老祖先（介於 hub 與 switch 之間），CCNA 不考它。看到 bridge 就**心裡換成 switch**。

套用 STP 後，三角形變成：

```
        [SW1]
        /    \
     [SW2]──X──[SW3]      X = SW3 這一端被 blocking，這條線等於不存在
```

這就是「樹」(tree)：全網任兩點之間只有一條路，而且一旦某條線壞了，STP 會重新計算，把原本 blocking 的介面叫醒。

## 考試會怎麼考

1. **Loop 的症狀**：broadcast storm、MAC flapping、（連帶）CPU 飆高、網路癱瘓。
2. **陷阱：為什麼 Layer 3 不會永遠繞圈而 Layer 2 會？**因為 IP header 有 TTL，Ethernet header 沒有。
3. STP 的標準號碼是 **802.1D**；Rapid STP 是 802.1w（後面 L08 會學）。
4. **Blocking port 不是壞掉**：它還在收 BPDU（只是不轉送資料 frame、不學 MAC）。
5. 路由器、PC 不會送 BPDU；收到 BPDU = 對面是交換器。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| Layer 2 loop | 第 2 層迴圈 | A condition in which frames circulate endlessly between switches because redundant paths are all forwarding. |
| broadcast storm | 廣播風暴 | Excessive broadcast traffic that consumes bandwidth and CPU until the network becomes unusable. |
| MAC address flapping | MAC 位址跳動 | The same source MAC address is learned on different ports in rapid succession. |
| STP (802.1D) | 擴展樹協定 | A protocol that blocks redundant ports to create a loop-free Layer 2 topology. |
| BPDU | 橋接協定資料單元 | The frame that switches exchange to run Spanning Tree Protocol. |
| blocking port | 封鎖埠 | A port that does not forward user data frames but still receives BPDUs. |

## 記憶口訣

「Ethernet 沒 TTL，繞圈沒人管；STP 擺路障，blocking 擋一半。」

## Check-in

**Q1.** 為什麼一個 IP 封包不會在路由器之間永遠繞圈，但 Ethernet frame 在有 loop 的交換器之間會？

**Q2.（選兩個）** 下列哪兩個是 Layer 2 loop 造成的症狀？
A. MAC address flapping　B. 路由表消失　C. broadcast storm　D. DHCP 租約變短

**Q3.** 一個處於 blocking 狀態的介面，可以收發哪些東西？
A. 全部資料 frame　B. 只收發 BPDU 等少數特定流量　C. 什麼都不收　D. 只能收不能發任何東西

<!-- AI-ONLY -->
**Q1 答案**：IP header 有 TTL 欄位，每經過一台路由器減 1，歸零就被丟棄；Ethernet header 沒有 TTL，frame 沒有壽命限制，所以會永遠被 flood。
**Q2 答案**：A、C。MAC flapping（source MAC 反覆從不同介面進來）與 broadcast storm（流量塞爆）。B、D 與 L2 loop 無關。若只對一個，說「你抓到其中 1 個」並提示兩個症狀分別影響「MAC table」與「頻寬」。
**Q3 答案**：B。blocking 介面只收發 BPDU 與少數特定流量（不轉送使用者資料）。
<!-- /AI-ONLY -->
