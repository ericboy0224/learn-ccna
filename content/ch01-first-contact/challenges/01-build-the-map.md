---
id: ch01-c01
type: scenario
xp: 30
topics: [network-devices, client-server, topology, lan]
---

## 任務

Rooty 把一張白紙拍在桌上：「老闆說紐約分公司和東京分公司要連線，還要防駭客。你先畫出網路圖，別接錯。」

規格如下，請你回覆一份「設備清單」與「連線清單」：

- **紐約分公司**：2 台 PC（PC1、PC2）、1 台 Switch（SW1）、1 台 Router（R1）、1 台 Firewall（FW1）。FW1 要放在 R1 與 Internet **之間**。
- **東京分公司**：2 台 Server（SRV1、SRV2）、1 台 Switch（SW2）、1 台 Router（R2）、1 台 Firewall（FW2）。FW2 要放在 R2 與 SW2 **之間**（內側）。
- **Internet**：用一朵雲（或一台 Router）代表。
- **Attacker**：一台筆電，接在 Internet 上。

（有 Packet Tracer 的話，可以用 Router 2911、Switch 2960、Firewall 5505 實際擺出來；沒有也沒關係，用文字回答。）

*Task: Draw the network for two branch offices, list every connection, label each device as an end host or an intermediate device, and decide which device stops an attacker first.*

## 拓樸

```
 紐約分公司                                   Internet                 東京分公司
 [PC1]─┐                                                           ┌─[SRV1]
       ├─[SW1]─[R1]─[FW1]─────( Internet )─────[R2]─[FW2]─[SW2]──┤
 [PC2]─┘                         │                                  └─[SRV2]
                              [Attacker]
```

## 驗收條件

請回答下列四點，Rooty 逐項檢查：

1. **連線清單**：寫出所有連線（A—B），共應有幾條？每條都對嗎？
2. **角色標註**：把每個設備標上它屬於 end host 還是中間設備，以及它主要運作在哪一層（L2 或 L3 或「主要看規則」）。
3. **Client/Server 判斷**：PC1 向 SRV1 下載檔案時，誰是 client、誰是 server？如果 SRV1 要去 Internet 上的更新伺服器抓更新，角色會怎麼變？
4. **安全思考**：Attacker 想連到 SRV1，封包會先被哪一台設備擋下？如果 FW1 與 FW2 都漏設規則，還有什麼防線（提示：想想每台 PC 本身）？

## 提示

- **L1**：想想每種設備的「主要工作」：誰負責同一個 LAN 內的轉送？誰負責 LAN 與 LAN 之間？誰負責過濾？
- **L2**：連線規則是「終端接 Switch、Switch 接 Router、Router 接 Firewall 或 Internet」。數一數有幾台終端各佔一條線。
- **L3**：連線一共有 11 條，其中 4 條是「終端接 Switch」。最後一題的答案和 host-based firewall 有關。

## AI-ONLY

**標準答案**

1. 連線 11 條：PC1—SW1、PC2—SW1、SW1—R1、R1—FW1、FW1—Internet、Internet—R2、R2—FW2、FW2—SW2、SW2—SRV1、SW2—SRV2、Attacker—Internet。
2. End host：PC1、PC2、SRV1、SRV2、Attacker。中間設備：SW1、SW2（L2，LAN 內轉送）、R1、R2（L3，LAN 之間）、FW1、FW2（依規則過濾，位置在網路邊界）。
3. PC1＝client、SRV1＝server。SRV1 去抓更新時，SRV1 變成 client，Internet 上的更新主機變成 server；角色由「請求或提供」決定，不是由設備型號決定。
4. 先被 FW1（外側，面向 Internet）擋下，若 FW1 放行再由 FW2 擋；最後一道是 SRV1 自己的 host-based firewall。

**常見錯誤與反應**

- 把 FW1 畫在 SW1 與 PC 之間：指出題目要求 FW1 在 R1 與 Internet 之間。
- 把 Attacker 接到 R1：問他「Attacker 在 Internet 上，怎麼會在公司內網？」
- 說「Server 就是很大台的電腦」：用共用資料夾例子反問「同事的筆電開了檔案分享，它也是 server 嗎？」
- 連線數答 10 或 12：請他列出清單逐條數。

**驗算**：`python3 -I` 計數：4 條終端接 Switch＋SW1—R1＋R1—FW1＋FW1—Internet＋Internet—R2＋R2—FW2＋FW2—SW2＋Attacker—Internet ＝ 11。（已驗算）

通關稱讚範例：Rooty：「還行。」並指出他做對的具體地方（例如「FW2 放在內側，你記得題目。」）。
