---
id: ch02-c02
type: cli-sim
xp: 30
topics: [ip-address, subnet-mask, no-shutdown, show-ip-interface-brief, description, copy-run-start]
---

## 任務

**Rooty：** 「乙太街盡頭的路由器 R1，三個介面都貼著『封閉中』。三條街分別是 Class A、B、C。把每條街『最後一個可用位址』配給 R1 的介面，開門、貼門牌（description）、存檔。PC 用每條街『第一個可用位址』。」

English task: *Configure the hostname R1, assign the last usable address of each network to Gi0/0, Gi0/1 and Gi0/2 (use a subnet mask, not a prefix length), add descriptions, enable the interfaces with no shutdown, verify with show ip interface brief, and save the configuration.*

你要做的事：

1. **Set** R1 的 hostname 為 `R1`。
2. **Configure** Gi0/0、Gi0/1、Gi0/2 的 IP address（用 **subnet mask**，不是 /prefix）、description，並 `no shutdown`。
3. **Verify**：用指令證明三個介面都是 `up / up`，且 Method 是 `manual`。
4. **Save** 設定到 startup-config。
5. 設定三台 PC 的 IP（本題 PC 設定口頭回報即可），並用 ping 驗證 PC1 能到 PC2 與 PC3（R1 本身已經是它們的 default gateway，PC 事先已指向 R1）。

## 拓樸

```
 PC1 ─[SW1]─ g0/0 ┐
 PC2 ─[SW2]─ g0/1 ├─ [R1]      g0/3：不使用
 PC3 ─[SW3]─ g0/2 ┘
```

| 介面 | 網路 | IP（R1） | PC IP |
|---|---|---|---|
| g0/0 | 15.0.0.0/8（Class A） | 最後一個可用位址 | 15.0.0.1 |
| g0/1 | 182.98.0.0/16（Class B） | 最後一個可用位址 | 182.98.0.1 |
| g0/2 | 201.191.20.0/24（Class C） | 最後一個可用位址 | 201.191.20.1 |

初始狀態：R1 是 `Router>`，所有介面 shutdown、沒有 IP。

## 驗收條件

1. `show ip interface brief`: g0/0, g0/1, g0/2 show the correct IP address, Method `manual`, Status `up`, Protocol `up`; g0/3 stays `administratively down`.
2. `show interfaces description` lists the description of all three interfaces.
3. `show interfaces g0/0`: first line `is up, line protocol is up`, and `Internet address is …/8`.
4. `show startup-config` contains the configuration (proves it was saved).
5. **Explain**: which layer do the Status and Protocol columns represent? Why will you never see Status down / Protocol up?

## 提示

**L1（方向）：** 「最後一個可用位址」＝廣播位址減 1。先決定每個網路的廣播位址是多少。Router 介面預設是關的。

**L2（具體）：** 進入介面：`interface g0/0`；設位址：`ip address <IP> <遮罩>`；開門：`no shutdown`。在設定模式下想看 show，前面加 `do`。存檔：`write`（或 `copy running-config startup-config`）。

**L3（近乎答案）：** g0/0 是 `ip address 15.255.255.254 255.0.0.0`。g0/1 的遮罩是 `255.255.0.0`，g0/2 的遮罩是 `255.255.255.0`——最後的位址自己從網路位址推出來。

## AI-ONLY

### 參考設定

```
Router>enable
Router#configure terminal
Router(config)#hostname R1
R1(config)#interface gigabitethernet 0/0
R1(config-if)#ip address 15.255.255.254 255.0.0.0
R1(config-if)#description ## to SW1 ##
R1(config-if)#no shutdown
R1(config-if)#interface g0/1
R1(config-if)#ip address 182.98.255.254 255.255.0.0
R1(config-if)#description ## to SW2 ##
R1(config-if)#no shutdown
R1(config-if)#interface g0/2
R1(config-if)#ip address 201.191.20.254 255.255.255.0
R1(config-if)#description ## to SW3 ##
R1(config-if)#no shutdown
R1(config-if)#end
R1#write
Building configuration...
[OK]
```

### 預期輸出

```
R1#show ip interface brief
Interface                  IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0         15.255.255.254  YES manual up                    up
GigabitEthernet0/1         182.98.255.254  YES manual up                    up
GigabitEthernet0/2         201.191.20.254  YES manual up                    up
GigabitEthernet0/3         unassigned      YES unset  administratively down down

R1#show interfaces description
Interface                      Status         Protocol Description
Gi0/0                          up             up       ## to SW1 ##
Gi0/1                          up             up       ## to SW2 ##
Gi0/2                          up             up       ## to SW3 ##
Gi0/3                          admin down     down
```

### 常見錯誤與錯誤輸出

| 玩家做法 | 結果 |
|---|---|
| 忘了 `no shutdown` | `show ip interface brief` 顯示 `administratively down / down` |
| 把遮罩寫成 `/8`：`ip address 15.255.255.254 /8` | `% Invalid input detected at '^' marker.` |
| 把網路位址或廣播位址當成介面 IP | 不可指派給主機（Day 7–8）；提醒玩家「頭加一、尾減一」，以官方文件／實機行為為準，不要求玩家背錯誤訊息文字 |
| 在 `R1#` 直接下 `ip address` | `% Invalid input detected at '^' marker.`（要先 `configure terminal` 並進入介面） |
| 在 `R1(config)#` 下 `show ip interface brief` | `% Invalid input detected at '^' marker.`，改成 `do show ip interface brief` |
| 沒存檔就 reload | 設定消失（startup-config 空）；提醒玩家 `write` |

### 觀念題（口頭）

- Status＝Layer 1（有沒有被 shutdown、線有沒有接、對端是否正常）；Protocol＝Layer 2。Layer 1 down 時 Layer 2 不可能 up，所以不會有 down/up。
- 驗證 PC 互 ping：第一個封包可能因 ARP 掉掉（Cisco 設備），之後通。
