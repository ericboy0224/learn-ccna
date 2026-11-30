# Boss 戰：乙太街大停電

> Rooty：「這次沒有提示卡。四個關卡，全過才算數。」
> Switchy：「叮！我把郵局的小抄弄丟了，你要幫我從線索把它拼回來！」

## 劇情

乙太街的兩座郵局（SW1、SW2）半夜被重開機，所有 MAC address table 都清空。早上六點，客服收到一串怪工單：有人收不到信、有一條線慢得像烏龜、有個新區域的地址算不出來。機櫃上的便利貼又是那個字母：**H**。

通關需要四關全部達成。失敗可以重試，但重試前 Rooty 會要你先回顧弱點。題面用英文（模擬真實考試），你可以用中文或英文回答。

---

## 關卡 1：重建小抄

```
 PC1 ─Fa0/1─[SW1]─Gi0/1 ════ Gi0/1─[SW2]─Fa0/1─ PC3
 PC2 ─Fa0/2─┘                        └─Fa0/2─ PC4
```

Both switches have empty MAC address tables. The following frames are sent in this order (only these frames cross the network):

1. PC1 → PC3: ARP request (broadcast)
2. PC3 → PC1: ARP reply
3. PC4 → PC2: ICMP echo request (PC4 and PC2 have already resolved each other's MAC addresses in their ARP tables)

**Tasks**

1. After frames 1 and 2, list the entries in the MAC address table of SW1 and SW2 (MAC owner and port).
2. After frame 3, what does SW2 do with the frame, and which entries does SW2 add?
3. Which interfaces receive frame 1 on SW2, and why do PC2 and PC4 ignore it?

**驗收條件**：（1）第 2 個 frame 後，SW1：PC1→Fa0/1、PC3→Gi0/1；SW2：PC1→Gi0/1、PC3→Fa0/1。（2）Frame 3：SW2 學到 PC4→Fa0/2；PC2 不在 SW2 表中 → unknown unicast → 從 Fa0/1、Gi0/1 flood（不含入口 Fa0/2）。（3）Frame 1 在 SW2 從 Fa0/1、Fa0/2 flood 出去（不含入口 Gi0/1）；PC2、PC4 發現被詢問的 IP 不是自己，所以忽略。

<!-- AI-ONLY -->
**解答細節**

- 第 2 步後：SW1 表：PC1 ↔ Fa0/1（frame 1 的 source）、PC3 ↔ Gi0/1（frame 2 的 source）。SW2 表：PC1 ↔ Gi0/1、PC3 ↔ Fa0/1。
- Frame 3（PC4→PC2）：SW2 學到 PC4 ↔ Fa0/2。目的 MAC（PC2）不在 SW2 表中（PC2 從未送過 frame）→ unknown unicast → flood 到 Fa0/1 與 Gi0/1。SW1 從 Gi0/1 收到：學到 PC4 ↔ Gi0/1；目的 PC2 也不在 SW1 表中（PC2 沒送過 frame）→ SW1 flood 到 Fa0/1、Fa0/2（不含 Gi0/1），PC2 因此收到。**注意**：題面說 PC2 已有 PC4 的 ARP 項目，但 ARP table 在 PC 上，與交換器 MAC table 無關。
- 若玩家說「SW1 已經知道 PC2」：錯，PC2 沒有發過 frame。
- 若玩家說「flood 也包含入口」：錯，不含入口。
<!-- /AI-ONLY -->

---

## 關卡 2：給新區域排地址

A new office needs the following design. The administrator assigns the address `172.18.45.200` with the default classful prefix length to a server.

**Tasks**

1. What is the class, the default netmask, the network address, the broadcast address, the first and last usable host addresses, and the number of usable hosts?
2. Is the address a private IPv4 address? Which RFC defines the range?
3. The administrator also configures `169.254.12.7` on a PC that cannot reach the DHCP server. Explain why this address appeared and whether it is routable on the Internet.
4. Write the IOS commands that configure `172.18.255.254` as the address of GigabitEthernet0/1 on R1 and enable it.

**驗收條件**：Class B；255.255.0.0；172.18.0.0；172.18.255.255；172.18.0.1 與 172.18.255.254；65,534；是 private（172.16.0.0/12，RFC 1918）；169.254.x.x 是 APIPA（DHCP 取得失敗時自行指派的 link-local 位址，不可路由）；指令：

<!-- AI-ONLY -->
```
R1#configure terminal
R1(config)#interface gigabitethernet 0/1
R1(config-if)#ip address 172.18.255.254 255.255.0.0
R1(config-if)#no shutdown
```
常見錯誤：寫成 `/16`；漏掉 `no shutdown`；把 169.254 當 private。
<!-- /AI-ONLY -->

---

## 關卡 3：慢速線路與關不掉的門

Refer to the outputs.

```
SW1#show interfaces status

Port      Name               Status       Vlan       Duplex  Speed Type
Fa0/1     ## to PC1 ##       connected    1          a-full  a-100 10/100BaseTX
Fa0/23    ## to SW2 ##       connected    1            full    100 10/100BaseTX
Fa0/24    ## spare ##        notconnect   1            auto   auto 10/100BaseTX

SW2#show interfaces status

Port      Name               Status       Vlan       Duplex  Speed Type
Fa0/23    ## to SW1 ##       connected    1          a-half  a-100 10/100BaseTX

R1#show ip interface brief
Interface                  IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0         192.168.1.254   YES manual up                    up
GigabitEthernet0/1         10.0.0.1        YES manual administratively down down
```

**Tasks**

1. Users complain that file transfers between SW1 and SW2 are very slow, although ping works. Which problem exists, and what evidence in the output proves it? Which counter would you check on SW2 and with which command?
2. Give two different ways to fix it.
3. Gi0/1 on R1 has an IP address, but the 10.0.0.0 network is unreachable. Explain the Status/Protocol values and give the fix.
4. Fa0/24 on SW1 shows `notconnect`. How does it differ from `disabled`, and what should be configured on an unused port?

**驗收條件**：Duplex mismatch（SW1 手動 100/full、無 `a-`；SW2 auto 偵測 100 但猜 half → `a-half`）；到 SW2 `show interfaces fa0/23` 看 collisions／late collisions、CRC 等 counters（Catalyst 也可用 `show interfaces counters errors`）；修法：兩端都 `speed auto`／`duplex auto`，或兩端手動且一致（100／full）；Gi0/1：Status `administratively down` 是被 shutdown（Layer 1 管理性關閉），Protocol down 是跟著；進 `interface g0/1` → `no shutdown`；notconnect＝沒有接設備、disabled＝被 shutdown；未使用埠要手動 `shutdown`（並建議加 description）。

<!-- AI-ONLY -->
修正範例：
```
SW1(config)#interface fa0/23
SW1(config-if)#speed auto
SW1(config-if)#duplex auto
R1(config)#interface g0/1
R1(config-if)#no shutdown
SW1(config)#interface fa0/24
SW1(config-if)#shutdown
```
陷阱：玩家說「換線」→ 線是 connected，不是線的問題。玩家說 `show ip interface brief` 看 collisions → 該指令沒有 counters。
<!-- /AI-ONLY -->

---

## 關卡 4：Hex 的超大封包

Hex sends a 4000-byte IPv4 packet (including the 20-byte IPv4 header, DF = 0) through a link with an MTU of 1500 bytes. Identification is 0x1A2B.

**Tasks**

1. How many fragments are produced? Fill in a table with total length, fragment offset and MF flag for each fragment.
2. Which device reassembles the fragments?
3. Hex re-sends the same packet with the DF bit set. What happens at the router? Also state which mechanism detects corruption inside the TCP or UDP data (the IPv4 header checksum or the Ethernet FCS do not).
4. Which Protocol field value identifies a UDP segment, an ICMP message and a TCP segment?

**驗收條件**：3 片；(1500, offset 0, MF 1)、(1500, offset 185, MF 1)、(1040, offset 370, MF 0)；由接收端主機重組；DF＝1 時超過 MTU 的封包無法被分片，被丟棄（路由器可回 ICMP 通知）；IPv4 header checksum 只管標頭；Ethernet FCS 管整個 frame（每一跳重新檢查）；TCP／UDP 資料的錯誤由 TCP／UDP 自己的 checksum 偵測；Protocol 17／1／6。

<!-- AI-ONLY -->
驗算（`python3 -I`）：資料 3980 B；每片最多 1480 B（1500 − 20，且為 8 的倍數）：1480 + 1480 + 1020 = 3980。第三片 total length ＝ 1020 + 20 ＝ 1040。offset ＝ 0、1480/8 ＝ 185、2960/8 ＝ 370。三片 Identification 皆為 0x1A2B。
常見錯誤：offset 填 1480、2960（忘了單位是 8 bytes）；說由路由器重組（錯）；說 header checksum 會保護資料（錯）。
<!-- /AI-ONLY -->

---

## 通關

四關全過：

```
★ BOSS DEFEATED ★
```

Rooty：「還行。」（那是最高讚美。）更新 progress：ch02 完成、XP、徽章「乙太街守門人」。
