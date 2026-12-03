---
id: ch10-boss
chapter: ch10
boss_name: 服務中斷危機：IP 服務中心大停擺
xp: 50
badge: 服務中心值班長
---

# 第 10 章 Boss 戰：IP 服務中心大停擺

```
╔═ 第 10 章 BOSS 戰 · 服務中斷危機 ═╗
   四關連續情境：DHCP + NAT + NTP/Syslog/SNMP/SSH + QoS
```

## 劇情開場

叮！星期五下午五點整，封包城 IP 服務中心警鈴大作！整個大廳紅燈閃爍，客服部、業務部與網管中心同時衝進機房：新同事拿不到 IP、全公司連不到外網、監控大螢幕全黑、網路電話斷成機器人，還有人試圖用 Telnet 撞門！

Rooty 雙手抱胸站在機櫃前：「這就是你的結業考。四道危機，一關接一關，**沒有中場休息**。每關都要通過，IP 服務中心才算真正交給你值班。」

> **規則**：全英文題目與選項（模擬真實 CCNA 考場壓力），共 4 關（每關 1–2 題，總計 6 小題）。答對至少 5/6 題即可擊敗 Boss、獲得徽章「**服務中心值班長**」與 +50 XP！

---

## Stage 1：新進人員集體拿到 169.254.x.x（DHCP + DNS）

業務部（VLAN 30，`192.168.30.0/24`）接在分支路由器 R2 的 `G0/1`。所有 PC 重新開機後都拿到 `169.254.x.x`，無法解析公司網站。R2 的設定片段如下：

```
interface GigabitEthernet0/0
 description To_HQ_R1
 ip address 10.0.12.2 255.255.255.252
 ip helper-address 10.0.10.50
!
interface GigabitEthernet0/1
 description To_Sales_VLAN30
 ip address 192.168.30.1 255.255.255.0
```

**Stage 1 — Q1.** Why are the Sales PCs failing to obtain IPv4 addresses from the centralized DHCP server at `10.0.10.50`?
- A. `ip helper-address` must be configured in global configuration mode instead of interface mode
- B. `ip helper-address 10.0.10.50` is configured on the wrong interface; it must be moved from `G0/0` to `G0/1`
- C. The DHCP server listens on UDP port 68, which `ip helper-address` does not forward
- D. R2 must also enable `ip dns server` before DHCP relay can operate

<!-- AI-ONLY -->
**Stage 1 Q1 答案：B。**
中文大意：業務部 PC（接在 R2 `G0/1`）為何拿不到遠端 DHCP server `10.0.10.50` 的 IP？
解析：`ip helper-address` 必須設在**面向 DHCP client 的介面（`G0/1`）**，而不是面向總部/server 的 `G0/0`。DHCP server 監聽的是 UDP 67（不是 68），且 DHCP relay 與 `ip dns server` 無關。
<!-- /AI-ONLY -->

---

## Stage 2：全公司上不了 Internet（NAT / PAT）

DHCP 修好後，業務部 PC 順利拿到 `192.168.30.11`–`192.168.30.50`，但連不到任何外部伺服器。你在總部出口路由器 R1 執行檢查：

```
R1# show running-config | include nat|access-list
interface GigabitEthernet0/0
 ip nat outside
interface GigabitEthernet0/1
 ip nat inside
access-list 1 permit 192.168.30.0 255.255.255.0
ip nat inside source list 1 interface GigabitEthernet0/0

R1# show ip nat translations
R1#
```

**Stage 2 — Q2.** Which two configuration defects on R1 prevent all 40 Sales PCs from simultaneously accessing the Internet via `G0/0`? (Choose two.)
- A. `ip nat inside` and `ip nat outside` are reversed
- B. `access-list 1` uses a subnet mask (`255.255.255.0`) instead of wildcard mask `0.0.0.255`
- C. The `ip nat inside source` command is missing the `overload` keyword required for PAT
- D. Static NAT must be configured for every single PC before PAT will activate

**Stage 2 — Q3.** After fixing both defects, PC1 (`192.168.30.11`) connects to external web server `198.51.100.80` through R1 (`G0/0` IP `203.0.113.1`). In `show ip nat translations`, which column displays `203.0.113.1:<port>` and which column displays `192.168.30.11:<port>`?
- A. Inside local = `203.0.113.1:<port>`, Inside global = `192.168.30.11:<port>`
- B. Inside global = `203.0.113.1:<port>`, Inside local = `192.168.30.11:<port>`
- C. Outside global = `203.0.113.1:<port>`, Outside local = `192.168.30.11:<port>`
- D. Inside global = `198.51.100.80:443`, Inside local = `203.0.113.1:<port>`

<!-- AI-ONLY -->
**Stage 2 Q2 答案：B、C。**
中文大意：R1 設定中有哪兩個錯誤導致 40 台業務部 PC 無法同時經由 `G0/0` 上網？（複選兩項）
解析：第一，`access-list 1` 誤寫成子網路遮罩 `255.255.255.0`（當作 wildcard 會忽略前 24 bit、只匹配最後一組是 `.0` 的位址），必須改為 `0.0.0.255`（B）；第二，`ip nat inside source list 1 interface GigabitEthernet0/0` 漏了 **`overload`** 關鍵字，無法讓 40 台主機共用單一介面 IP（C）。

**Stage 2 Q3 答案：B。**
中文大意：修好後在 `show ip nat translations` 中，`203.0.113.1:<port>` 與 `192.168.30.11:<port>` 分別屬於哪一欄？
解析：翻譯後的對外公開位址 `203.0.113.1` 是 **Inside global**（表格最左欄）；內網主機的真實私有位址 `192.168.30.11` 是 **Inside local**。
<!-- /AI-ONLY -->

---

## Stage 3：監控盲區與遠端入侵警報（NTP + Syslog + SNMP + SSH + TFTP）

網路一恢復，NOC 團隊發現三大異常：R2 時間不同步、Syslog 伺服器沒收到介面狀態改變通知、且有人試圖用 Telnet 登入 SW1。你在 R2 與 SW1 上查到以下片段：

```
! R2
ntp authenticate
ntp authentication-key 1 md5 CityTime2026
ntp server 10.0.12.1 key 1
logging host 10.0.10.100
logging trap critical

! SW1
line vty 0 15
 transport input telnet ssh
 login local
```

**Stage 3 — Q4.** Which two fixes correctly resolve (1) R2 failing to synchronize with NTP server `10.0.12.1`, and (2) Syslog server `10.0.10.100` not receiving `%LINEPROTO-5-UPDOWN` (severity 5) messages? (Choose two.)
- A. Add `ntp trusted-key 1` on R2
- B. Change `logging trap critical` to `logging trap notifications` (or `informational`) on R2
- C. Add `ntp master 1` on R2
- D. Change `logging trap critical` to `logging trap alerts` on R2

**Stage 3 — Q5.** To harden SW1's remote management and reliably receive device-initiated SNMP notifications that require NMS acknowledgment, which combination is correct?
- A. Configure `transport input ssh` on SW1's VTY lines (TCP 22), and use SNMPv3 `authPriv` with **Inform** messages to NMS UDP 162
- B. Configure `transport input none` on SW1's VTY lines, and use SNMPv2c with **Trap** messages to NMS UDP 161
- C. Configure `transport input ssh` on SW1's VTY lines (TCP 23), and use SNMPv3 `authNoPriv` with **Trap** messages to NMS UDP 162
- D. Back up SW1 using `copy tftp: running-config` to erase all Telnet lines automatically

<!-- AI-ONLY -->
**Stage 3 Q4 答案：A、B。**
中文大意：哪兩個修正分別能解決（1）R2 無法向 NTP server 同步，以及（2）Syslog server 收不到 severity 5 通知？（複選兩項）
解析：R2 開了 `ntp authenticate` 卻漏了 **`ntp trusted-key 1`**（A）；`logging trap critical` 是 level 2（只送 0–2），要收到 level 5（Notification）必須放寬到 `notifications`（level 5）或 `informational`（level 6）（B）。D 的 `alerts` 是 level 1 更嚴格。

**Stage 3 Q5 答案：A。**
中文大意：要強化 SW1 遠端管理並可靠接收需 NMS 確認的 SNMP 主動通知，何者正確？
解析：VTY 只允許 SSH 用 `transport input ssh`（TCP 22）；需要加密＋認證且由 NMS 回應確認的主動通知是 **SNMPv3 `authPriv` + Inform**（送往 NMS 的 **UDP 162**）。D 錯，`copy tftp: running-config` 是合併設定，不會刪除既有指令。
<!-- /AI-ONLY -->

---

## Stage 4：語音通話斷訊（QoS 終極檢驗）

最後一關！客服部的 VoIP 電話在下載大檔時嚴重破音。ISP 專線合約為 300 Mbps（實體 1 Gbps 埠），ISP 會在入口直接丟棄超過 300 Mbps 的流量。所有 IP 電話已把語音封包標記為 DSCP `EF`，但核心路由器出口目前仍是預設的 FIFO。

**Stage 4 — Q6.** Which complete QoS strategy best protects voice traffic (meeting ≤ 150 ms delay, ≤ 30 ms jitter, ≤ 1% loss) while avoiding ISP rate drops?
- A. Keep FIFO on the router, mark PCs as `EF`, and apply outbound policing at 300 Mbps
- B. Trust IP phone markings (not PCs), classify DSCP `EF` (46) into an **LLQ** strict priority queue (with built-in policing to prevent starvation), and apply **outbound shaping** at 300 Mbps toward the ISP
- C. Use CoS (802.1p) marking across the Layer 3 ISP WAN link, disable LLQ, and rely on tail drop to prevent TCP global synchronization
- D. Assign voice to `AF13` (DSCP 14) with WRED so voice packets are dropped first during congestion

<!-- AI-ONLY -->
**Stage 4 Q6 答案：B。**
中文大意：哪個完整 QoS 策略最能保護語音通話（符合 150ms / 30ms / 1% 門檻）並避免被 ISP 入口丟包？
解析：正確設計是：信任邊界設在 IP 電話（不信任 PC）、將 DSCP `EF`（46）放入 **LLQ** 嚴格優先佇列（並限制上限防餓死），並在面向 ISP 的出口做 **shaping**（300 Mbps）平滑突發以避開 ISP 入口的 policing 丟包。A 保留 FIFO 與信任 PC 全錯；C 在 L3 WAN 沒有 802.1Q CoS 且 tail drop 會引發全域同步；D 的 `AF13` 是最差 AF 等級。

### Boss 戰結算與第 11 章伏筆

- **通過條件**：答對 5/6 題以上。
  - **全對（6/6）**：+50 XP，獲得徽章「**服務中心值班長**」。Rooty 點頭：「四關連過，服務中心交給你，還行。」
  - **5/6**：+50 XP，獲得徽章，但將錯題主題加入 `.player/progress.yaml` 的 `weak_topics`。
  - **4/6 以下**：Boss 未擊敗，Rooty 說「先回對應的課與小抄把洞補起來，再來挑戰」，並記錄弱點主題，不發徽章。
- **通關劇情（引導進入第 11 章）**：
  就在大廳綠燈亮起的那一刻，Syslog 螢幕突然跳出一行紅字：
  ```
  *Dec  4 17:14:22.008: %SEC_LOGIN-4-LOGIN_FAILED: Login failed [user: root] [Source: 203.0.113.77] [localport: 22] [Reason: Login Authentication Failed]
  ```
  同一時間，SNMP 警報響起——有個代號 **Hex** 的身影正在掃描封包城的交換器埠口。Rooty 臉色一沉：「IP 服務上線了，但真正的麻煩才剛敲門。準備進下一章——**駭客防禦戰**。」
<!-- /AI-ONLY -->
