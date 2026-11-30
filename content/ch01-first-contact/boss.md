# Boss 戰：停擺的一天

> Rooty：「我只問一次：你準備好了嗎？」
> Switchy：「叮！等一下，我的耳朵怎麼是燙的……啊，是 Hex 留的惡作劇訊息！」

## 劇情

上班第一天的下午三點，封包城新分公司「第 1 號大樓」整層沒有網路。保全說：昨晚有人進過機房。機櫃門上貼著一張便利貼，只簽了一個字母：**H**。

Rooty 把工具包丟給你：「四個關卡，一關接一關。修好，我就承認你是正式的實習生。」

通關需要四關全部達成。每一關失敗都可以重試，但重試前，Rooty 會先要你回顧弱點。

> 題面（Question）用英文，模擬真實考試措辭；你可以用中文或英文回答。

---

## 關卡 1：認出這張網路圖的錯

大樓一樓的網路圖被改過了：

```
 [PC1]...[PC30]─┐
                ├──直接接──[R1]──[FW1]──( Internet )
 [SRV1]─────────┘             │
                           [SW1]（idle：沒有接任何終端）
```

Incident report:

- All 30 PCs and SRV1 are connected directly to R1. R1 runs out of interfaces, so most PCs have no network access.
- SW1 is installed but unused.
- Hex sets up a chat service on his own PC and says: "It is my PC, not a server."

**Tasks**

1. Redraw (or describe) the topology so that all 30 PCs and SRV1 get network access.
2. Give at least two reasons why connecting end hosts directly to a router is a poor design.
3. Using the definitions of client and server, refute Hex's statement.

**驗收條件**：拓樸為「PC、SRV1 → SW1 → R1 → FW1 → Internet」；解釋含「Router 介面少、用途是連接不同網路（LAN 之間）」，以及「server 是提供服務的角色，不是設備型號；任何裝置提供服務時就是 server」。

---

## 關卡 2：線材總檢查

Rooty hands you a list of cables that were replaced last night. Assume Auto MDI-X is **disabled** on all devices.

| # | Connection | Current cable | Distance |
|---|---|---|---|
| 1 | PC1 — SW1 | Straight-through | 15 m |
| 2 | SW1 — SW2 | Straight-through | 20 m |
| 3 | SW2 — R1 | Crossover | 20 m |
| 4 | R1 — R2 | Straight-through | 40 m |
| 5 | R2 — Warehouse switch | UTP | 150 m |
| 6 | R2 — Branch router | Multimode fiber | 3 km |

**Tasks**

1. Identify every incorrect cable and state the correct cable type.
2. The warehouse needs to send a 2 GB backup file. Ideally, how many seconds does the transfer take over a 100 Mbps link? Over a 1 Gbps link?
3. Which feature lets devices work with the wrong copper cable type without any change to the cabling?

**驗收條件**：錯誤共 5 條（#2～#6），#1 正確。正確答案：#2 crossover；#3 straight-through；#4 crossover；#5 multimode fiber（150 m 超過 UTP 的 100 m，MMF 即可，較便宜）；#6 single-mode fiber（3 km 超過 MMF）。計算：2 GB × 8 ＝ 16,000 Mb；100 Mbps → 160 秒；1 Gbps → 16 秒。功能：Auto MDI-X。

---

## 關卡 3：封包去哪了？

Rooty opens Packet Tracer Simulation mode. PC1 opens a web page on SRV1 (IP address 10.1.1.1, port 80):

```
 PC1 ─ SW1 ─ R1 ─ R2 ─ SW2 ─ SRV1
```

**Tasks**

1. How many hops are between PC1 and SRV1?
2. As the message crosses the R1→R2 hop, which values are different from the previous hop: the destination MAC address, the destination IP address, or the destination port? Which stay the same end to end?
3. What is the name of the PDU that is actually sent over the wire? If the page is carried by TCP, what is the Layer 4 PDU called?
4. Match each symptom to the layer where the problem most likely occurs (L1, L2, L3, L4, L7):
   - (a) The network cable is unplugged and the interface light is off.
   - (b) A wrong destination IP address sends the message to a different host.
   - (c) The host replies to ping, but nothing is listening on port 80.
   - (d) A Simulation-mode event shows an OSPF message with Layer 3, Layer 2, and Layer 1 information only. What is the highest layer that holds data, and does the message contain IP addresses?

**驗收條件**：3 hops（PC1→R1、R1→R2、R2→SRV1；Switch 不算 hop）；每一跳 MAC 都會換，IP 與 destination port 全程不變；PDU：frame；L4 PDU：segment；(a) L1、(b) L3、(c) L4、(d) 最高到 Layer 3，且有 source／destination IP。

---

## 關卡 4：最終封印：鎖住 R1

你被允許從 console 接上 R1。Rooty：「Hex 動過這台。便利貼上寫著舊密碼 `H4ckedByHex`，你先用它進去，再把它鎖緊。」

**Tasks (CLI simulation)**

1. Enter Privileged EXEC mode (use the old password), then Global configuration mode.
2. Change the hostname to `R1`.
3. Find the clear-text password in the configuration and remove it. In the end, only an `enable secret` may protect Privileged EXEC mode; set it to `PacketCity`.
4. Make sure that every password configured in the future is stored encrypted.
5. Save the configuration and prove it with `show startup-config`.
6. Explain: can Hex still get in with the old password? Why or why not?

**驗收條件**：

- `show running-config` 含 `hostname R1`、`service password-encryption`、`enable secret 5 $1$…`；**沒有** `enable password` 行。
- `show startup-config` 內容一致（證明已存檔）。
- 玩家能說明：secret 是 type 5（MD5），強於 `service password-encryption` 的 type 7；舊明碼已被移除，Hex 用 `H4ckedByHex` 進不來。

---

## 提示（全部關卡共用）

- **L1**：每一關先問「我現在處理的是哪一層、哪一種設備？」
- **L2**：關卡 2 先分類每一端是 Switch 還是其他設備；關卡 3 記得 Switch 不算 hop；關卡 4 移除設定用 `no`，存檔有三種指令。
- **L3**：關卡 4 骨架：`enable`（輸入舊密碼）→ `configure terminal` → `hostname R1` → `no enable password` → `enable secret PacketCity` → `service password-encryption` → `end` → `write`。

## AI-ONLY

**關卡 1 標準答案**：PC 與 SRV1 接到 SW1，SW1 接 R1，R1 接 FW1 再到 Internet。理由：Router 介面少、用途是連接網路（LAN 之間），Switch 才是用來連大量終端、做 LAN 內轉送；Server 是「提供服務的角色」，Hex 的電腦在提供 Chat 服務，此刻就是 server（同一台設備在別的情境可以是 client）。
中文大意：重畫拓樸、說明為何終端不宜直接接 Router、反駁「不是 server」。

**關卡 2**：已用 `python3 -I` 驗算：2 GB（2000 MB）× 8 / 100 Mbps ＝ 160 s；/ 1 Gbps ＝ 16 s。
中文大意：找出五條錯誤線材並更正、算傳輸時間、說出 Auto MDI-X。

**關卡 3**：hops＝3。Layer 2 每一跳換 MAC；Layer 3 IP 全程不變（本拓樸沒有 NAT）；Layer 4 port 不變。(c) 主機能 ping 但 80 埠沒有服務在聽，屬 Layer 4（port）問題。(d) OSPF 是 Layer 3 協定，只有 L3/L2/L1 資料，含 IP 位址。
中文大意：數 hop、哪些位址每跳會變、PDU 名稱、症狀對應層。

**關卡 4 初始狀態（隱藏）**

running-config（startup-config 相同，已存）：

```
hostname Router
no service password-encryption
enable password H4ckedByHex
```

標準解答：

```
Router>enable
Password:                              ← H4ckedByHex（不顯示）
Router#show running-config             ← 看到 enable password H4ckedByHex（明碼）
Router#configure terminal
Enter configuration commands, one per line.  End with CNTL/Z.
Router(config)#hostname R1
R1(config)#no enable password
R1(config)#enable secret PacketCity
R1(config)#service password-encryption
R1(config)#end
R1#write
Building configuration...
[OK]
R1#show startup-config
...
service password-encryption
!
hostname R1
!
enable secret 5 $1$<salt>$<hash>
!
...
```

說明：`enable secret` 的 hash 由 IOS 每次隨機產生 salt，AI 扮演時可用任意格式正確的 `$1$` 開頭字串（4 字元 salt、22 字元 hash）；玩家只需指出開頭的 `5`。

**常見錯誤與反應**

- 沒移除 `enable password`：`show running-config` 仍可見明碼 → 提示「secret 生效，但明碼還躺在設定檔裡，會被人瞄到」。
- 只靠 `service password-encryption`：問他 type 7 能不能被現成工具還原。
- 沒存檔：`show startup-config` 顯示舊內容（hostname Router、明碼），讓玩家自己發現。
- 在 `#` 提示符號輸入 `hostname R1`：IOS 拒絕（要先進 global configuration）。
- `enable secret` 設好了卻用 `H4ckedByHex` 再登入一次：被拒絕，只有 `PacketCity` 可用。

**通關儀式**

當四關全部達成：

```
╔══════════════════════════════════╗
║   ★ BOSS DEFEATED ★              ║
║   新手村：機房 · 通關             ║
╚══════════════════════════════════╝
```

Rooty：「還行。」
Switchy：「叮！徽章『新手村開門人』給你！」
結尾彩蛋：R1 的 console 螢幕閃了一下，跳出一行字 `H was here. See you at the firewall.`，然後消失（Hex 在第 11 章正式登場）。

XP：+150，徽章：新手村開門人。
