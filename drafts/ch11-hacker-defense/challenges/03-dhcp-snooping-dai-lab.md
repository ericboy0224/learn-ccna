---
id: ch11-c03
title: 雙重門禁：DHCP Snooping + DAI 實作
type: cli-sim
xp: 30
topics: [dhcp-snooping, dai, trusted-ports, rate-limit, binding-table, err-disabled, option-82]
---

# 挑戰 3：雙重門禁

## 任務

Rooty：「Hex 用過冒牌 DHCP 櫃檯，也用過假冒閘道的 ARP。SW1 目前什麼都沒開。我要你把兩道門禁都裝上：第一道管 DHCP 訊息，第二道管 ARP 訊息，而且第二道要靠第一道建立的名冊。裝完我會當場派人冒充閘道、冒充 DHCP 伺服器，還有狂灌 ARP，測你的設定擋不擋得住。」

English task: *Configure DHCP Snooping (VLAN 10, Option 82 disabled, `Gi0/1` trusted, `Gi0/2–4` limited to 10 pps) and Dynamic ARP Inspection (VLAN 10, `Gi0/1` trusted, `Gi0/2–4` limited to 20 pps, `validate src-mac dst-mac ip`, ARP ACL for static host `SRV1`), plus errdisable auto-recovery (120s) for both causes.*

> 這是「防守端」演練：你只設定 SW1，不需要操作任何攻擊工具。攻擊流量由遊戲主持人（AI）在驗收時模擬。

## 拓樸

```
                          R1（DHCP 伺服器 + 預設閘道）
                          Gi0/0  192.168.10.1/24
                              |
                          Gi0/1 (access VLAN 10)
 PC1  0050.7966.6801 ─Gi0/2─ [SW1] ─Gi0/3─ PC2  0050.7966.6802（今天的「可疑裝置」）
                          Gi0/4 (access VLAN 10)
                              |
                          SRV1  0050.7966.6810  靜態 192.168.10.100/24
```

- 全部在 VLAN 10，網段 192.168.10.0/24。
- R1 已設好 DHCP：`ip dhcp excluded-address 192.168.10.1 192.168.10.9`，pool 名稱 `LAN10`，default-router 192.168.10.1。PC1、PC2 用 DHCP；SRV1 是靜態 IP。
- SW1 初始狀態：Gi0/1–Gi0/4 已是 `switchport mode access` + `switchport access vlan 10`，沒有任何 snooping / DAI 設定。

## 驗收條件

1. DHCP snooping：全域啟用，只保護 VLAN 10；Gi0/1（通往 R1）設 trusted；Gi0/2–Gi0/4 保持 untrusted，且每個口限速 10 pps。
2. 單一交換器直接接 DHCP 伺服器的情況下，R1 仍要能正常發 IP：必須處理 Option 82 的問題。
3. PC1、PC2 重新取得 IP 後，`show ip dhcp snooping binding` 看得到兩筆紀錄（192.168.10.10 與 192.168.10.11）。
4. DAI：只保護 VLAN 10；Gi0/1 設 trusted；Gi0/2–Gi0/4 限速 20 pps；要同時啟用 `src-mac`、`dst-mac`、`ip` 三種額外驗證，並且確認三種都顯示 Enabled。
5. SRV1 是靜態 IP，沒有 binding 紀錄：用 ARP ACL 放行它（192.168.10.100 ↔ 0050.7966.6810）並套用到 VLAN 10，讓 SRV1 能被 PC1 ping 通。
6. 兩種超速（DHCP 訊息超速、ARP 超速）造成的 err-disabled，都要設自動恢復，間隔 120 秒；`show errdisable recovery` 要看得到兩個原因 `Enabled`。
7. 驗收測試（AI 模擬，你要能解釋結果）：
   - T1：PC2 假冒 DHCP 伺服器發 OFFER → 被丟棄。
   - T2：PC2 發 ARP「192.168.10.1 在 0050.7966.6802」→ 被丟棄，`DHCP Drops` 增加。
   - T3：PC2 狂灌 ARP → Gi0/3 進入 err-disabled。
   - T4：PC1 ping R1 與 SRV1 仍正常。

English check: *DHCP snooping binding table populates for PC1/PC2, DAI shows all three `validate` checks enabled and `STATIC-HOSTS` applied to VLAN 10, both `dhcp-rate-limit` and `arp-inspection` errdisable recovery causes are enabled (120s), and T1–T4 behaviors are explained.*

## 提示

- **L1（方向）**：兩道門禁的順序是什麼？DAI 手上拿的名冊，是哪一個功能建立的？
- **L2（具體）**：DHCP snooping 要「開、指、信」三步，外加一個專門處理 Option 82 的指令；DAI 沒有全域開關，只有針對 VLAN 的指令。額外驗證要在**同一行**寫完，不然只剩最後一個。靜態主機要先建 `arp access-list` 再用 `ip arp inspection filter` 套到 VLAN。
- **L3（近乎答案）**：先做 `ip dhcp snooping`、`ip dhcp snooping vlan 10`、`no ip dhcp snooping information option`，Gi0/1 `ip dhcp snooping trust`，Gi0/2-4 `ip dhcp snooping limit rate 10`。再做 `ip arp inspection vlan 10`、`ip arp inspection validate src-mac dst-mac ip`，Gi0/1 `ip arp inspection trust`，Gi0/2-4 `ip arp inspection limit rate 20`。最後兩條 `errdisable recovery cause ...`（dhcp-rate-limit 與 arp-inspection）加 interval 120。ARP ACL 細節自己補。

## AI-ONLY

<!-- AI-ONLY -->
**完整參考設定（SW1）**

```
SW1(config)# ip dhcp snooping
SW1(config)# ip dhcp snooping vlan 10
SW1(config)# no ip dhcp snooping information option
SW1(config)# ip arp inspection vlan 10
SW1(config)# ip arp inspection validate src-mac dst-mac ip
SW1(config)# arp access-list STATIC-HOSTS
SW1(config-arp-nacl)# permit ip host 192.168.10.100 mac host 0050.7966.6810
SW1(config-arp-nacl)# exit
SW1(config)# ip arp inspection filter STATIC-HOSTS vlan 10
SW1(config)# interface GigabitEthernet0/1
SW1(config-if)# description to-R1
SW1(config-if)# ip dhcp snooping trust
SW1(config-if)# ip arp inspection trust
SW1(config-if)# interface range GigabitEthernet0/2 - 4
SW1(config-if-range)# ip dhcp snooping limit rate 10
SW1(config-if-range)# ip arp inspection limit rate 20
SW1(config-if-range)# exit
SW1(config)# errdisable recovery cause dhcp-rate-limit
SW1(config)# errdisable recovery cause arp-inspection
SW1(config)# errdisable recovery interval 120
SW1(config)# end
SW1# write memory
```

（ARP ACL 在 CCNA 不要求細節；但「靜態主機沒有 binding → ARP 被丟 → 需要 ARP ACL 或改用 DHCP 保留」是會考的觀念。）

**驗證輸出**

PC1、PC2 重新要 IP 之後（binding 表的 MAC 用冒號格式顯示）：

```
SW1# show ip dhcp snooping binding
MacAddress          IpAddress        Lease(sec)  Type           VLAN  Interface
------------------  ---------------  ----------  -------------  ----  --------------------
00:50:79:66:68:01   192.168.10.10    86377       dhcp-snooping  10    GigabitEthernet0/2
00:50:79:66:68:02   192.168.10.11    86391       dhcp-snooping  10    GigabitEthernet0/3
Total number of bindings: 2
```

```
SW1# show ip dhcp snooping
Switch DHCP snooping is enabled
DHCP snooping is configured on following VLANs:
10
DHCP snooping is operational on following VLANs:
10
DHCP snooping is configured on the following L3 Interfaces:

Insertion of option 82 is disabled
   circuit-id default format: vlan-mod-port
   remote-id: 0cab.cd00.0100 (MAC)
Option 82 on untrusted port is not allowed
Verification of hwaddr field is enabled
Verification of giaddr field is enabled
DHCP snooping trust/rate is configured on the following Interfaces:

Interface                  Trusted    Allow option    Rate limit (pps)
-----------------------    -------    ------------    ----------------
GigabitEthernet0/1         yes        yes             unlimited
GigabitEthernet0/2         no         no              10
GigabitEthernet0/3         no         no              10
GigabitEthernet0/4         no         no              10
```

（為節省篇幅省略了部分版本才會出現的額外行；欄位細節依 IOS 版本略有差異。）

```
SW1# show ip arp inspection interfaces

 Interface        Trust State     Rate (pps)    Burst Interval
 ---------------  -----------     ----------    --------------
 Gi0/1            Trusted               None               N/A
 Gi0/2            Untrusted               20                 1
 Gi0/3            Untrusted               20                 1
 Gi0/4            Untrusted               20                 1
```

（只列出本題用到的介面。）

```
SW1# show ip arp inspection vlan 10

Source Mac Validation      : Enabled
Destination Mac Validation : Enabled
IP Address Validation      : Enabled

 Vlan     Configuration    Operation   ACL Match          Static ACL
 ----     -------------    ---------   ---------          ----------
   10     Enabled          Active      STATIC-HOSTS       No

 Vlan     ACL Logging      DHCP Logging      Probe Logging
 ----     -----------      ------------      -------------
   10     Deny             Deny              Off

 Vlan      Forwarded        Dropped     DHCP Drops      ACL Drops
 ----      ---------        -------     ----------      ---------
   10             14              0              0              0

 Vlan   DHCP Permits    ACL Permits  Probe Permits   Source MAC Failures
 ----   ------------    -----------  -------------   -------------------
   10             12              2              0                     0

 Vlan   Dest MAC Failures   IP Validation Failures   Invalid Protocol Data
 ----   -----------------   ----------------------   ---------------------
   10                   0                        0                       0
```

```
SW1# show errdisable recovery
ErrDisable Reason            Timer Status
-----------------            --------------
...
dhcp-rate-limit              Enabled
...
arp-inspection               Enabled
...

Timer interval: 120 seconds
```

**驗收測試的預期輸出**

- T1（PC2 冒充 DHCP 伺服器，Gi0/3 untrusted）：
```
%DHCP_SNOOPING-5-DHCP_SNOOPING_UNTRUSTED_PORT: DHCP_SNOOPING drop message on untrusted port, message type: DHCPOFFER, MAC sa: 0050.7966.6802
```
OFFER 是伺服器訊息，在 untrusted 口一律丟棄，不做其他檢查。

- T2（PC2 冒充閘道）：
```
%SW_DAI-4-DHCP_SNOOPING_DENY: 1 Invalid ARPs (Req) on Gi0/3, vlan 10.([0050.7966.6802/192.168.10.1/0000.0000.0000/192.168.10.11/10:21:34 UTC Fri Nov 27 2026])
```
Sender MAC 0050.7966.6802 + sender IP 192.168.10.1 在 binding table 找不到對應（該 MAC 綁的是 192.168.10.11），所以丟棄；`show ip arp inspection` 的 `Dropped` 與 `DHCP Drops` 同步增加。

- T3（狂灌 ARP，超過 20 pps）：
```
%SW_DAI-4-PACKET_RATE_EXCEEDED: 21 packets received in 412 milliseconds on Gi0/3.
%PM-4-ERR_DISABLE: arp-inspection error detected on Gi0/3, putting Gi0/3 in err-disable state
```
恢復：先移除違規裝置，再 `shutdown` / `no shutdown`，或等 120 秒自動恢復（cause `arp-inspection`）。

- T4：PC1 ↔ R1、PC1 ↔ SRV1 正常。其中 SRV1 的 ARP 靠 ARP ACL 放行，`ACL Permits` 增加。

**常見錯誤與錯誤輸出（故障注入清單，供出題者使用）**

| # | 故障 | 現象 |
|---|---|---|
| 1 | 只打 `ip dhcp snooping`，忘了 `ip dhcp snooping vlan 10` | `show ip dhcp snooping` 的 configured VLANs 為空；binding 表永遠是 0 筆；冒牌 OFFER 沒被擋 |
| 2 | Gi0/1 忘了 `ip dhcp snooping trust` | R1 的 OFFER 在 untrusted 口被丟；PC 拿到 `169.254.x.x`；binding 為空 |
| 3 | 忘了 `no ip dhcp snooping information option` | SW1 在轉給 R1 的 DISCOVER 加上 Option 82，R1 因「非 relay agent 卻帶 Option 82」丟棄（R1 log 可能出現 inconsistent relay information），PC 拿不到 IP |
| 4 | Gi0/1 忘了 `ip arp inspection trust` | R1 的 ARP reply 在 untrusted 口被丟（R1 是靜態 IP，沒有 binding）；PC1 ping 不到閘道；`DHCP Drops` 增加。Gi0/1 預設還有 15 pps 限速，ARP 量大時可能被 err-disable |
| 5 | `validate` 分三行下 | `show ip arp inspection` 只有最後一行對應的驗證是 Enabled，其餘 Disabled |
| 6 | 建了 `arp access-list` 卻沒下 `ip arp inspection filter` | SRV1 的 ARP 仍被丟，`Invalid ARPs (Req) on Gi0/4`，`ACL Permits` 為 0 |
| 7 | recovery 原因打成 `dhcp-snooping` 或 `arp` | `% Invalid input detected`；正確是 `dhcp-rate-limit` 與 `arp-inspection` |
| 8 | 先設 DAI 才讓 PC 拿 IP（binding 還是空的） | PC 的 ARP 全被丟，要 `ipconfig /release` 與 `/renew` 讓 snooping 建好名冊 |

**觀念重點**：DHCP snooping 擋的是「DHCP 訊息」；DAI 擋的是「ARP 訊息」，名冊來自 snooping 的 binding table。兩者都是「預設全部 untrusted，管理者指定 trusted」。DHCP snooping 預設不限速，DAI 預設 untrusted 口 15 pps；限速超標一律 err-disabled，但恢復原因名稱不同。
<!-- /AI-ONLY -->

## 來源

- Cisco：Operate and Troubleshoot DHCP Snooping：https://www.cisco.com/c/en/us/support/docs/ip/dynamic-host-configuration-protocol-dhcp-dhcpv6/217055-operate-and-troubleshoot-dhcp-snooping.html （經 WebSearch 摘要確認）
- Cisco 系統訊息文件（SW_DAI，第三方鏡像）：https://manualslib.com/manual/1506205/Cisco-3110.html?page=112 （經 WebSearch 摘要確認）
- Cisco 社群：SW_DAI-4-DHCP_SNOOPING_DENY：https://community.cisco.com/t5/networking-documents/the-quot-sw-dai-4-dhcp-snooping-deny-quot-error-message-is/ta-p/3132652 （經 WebSearch 摘要確認）。
