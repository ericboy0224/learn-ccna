---
id: ch02-c05
type: troubleshoot
xp: 30
topics: [administratively-down, disabled, duplex-mismatch, show-interfaces-status, show-ip-interface-brief, interface-counters]
---

## 任務

**Rooty：** 「乙太街客服今天收到三張工單。每張都附了你能拿到的輸出。不准直接猜，要從輸出判斷哪一層、哪台設備、哪個介面出問題，再告訴我修正指令。」

三張工單：

- **工單 A：** 沒有人能 ping 到路由器 R1（192.168.1.254）。
- **工單 B：** PC3 的網路孔完全沒反應，網路卡連燈都不亮。
- **工單 C：** PC1 與 PC3 互 ping 都通，但傳大檔案時速度極慢，工程師說「線是新的」。

English task: *Troubleshoot three tickets. For each one, identify the device and interface, name the show command and the field that proves it, give the fix with the configuration mode, and verify the result.*

玩家一次只能向我要一個指令的輸出（你說指令，我給輸出）。

## 拓樸

```
 PC1 ─Fa0/1─[SW1]─Fa0/24 ═════ Fa0/24─[SW2]─Fa0/1─ PC3
 .1            │Gi0/1                           .3
               │
            g0/0 [R1] 192.168.1.254/24
```

網段 192.168.1.0/24。PC1 = .1、PC3 = .3。SW1 Fa0/24 與 SW2 Fa0/24 互連。

## 驗收條件

每張工單玩家要說出：

1. **Identify** the device and the interface that has the problem.
2. **Name** the show command and the field (Status / Duplex / counters) that reveals it.
3. **Provide** the fix command and the configuration mode it is entered in.
4. **Verify** the fix with the correct show command.

另外問一題總結：三張工單分別是 Layer 幾的問題？（A、B：Layer 1 管理性關閉；C：Layer 1／2 設定不一致導致 collisions。以 Lab 影片的分類為準，Status 欄是 Layer 1、Protocol 欄是 Layer 2。）

## 提示

**L1（方向）：** 工單 A 的路由器、工單 B 的交換器、工單 C 的兩端——先各看哪一種「介面摘要」？

**L2（具體）：** A：`show ip interface brief`；B：`show interfaces status`；C：比較兩端 `show interfaces status` 的 Duplex／Speed 欄，再用 `show interfaces fa0/24` 看 counters。

**L3（近乎答案）：** A 與 B 是同一個原因（被人 `shutdown`，只是出現在不同設備），反向指令是 `no shutdown`。C 中 SW1 的 Duplex 欄沒有 `a-`，SW2 的有 `a-`——想想 SW2 偵測不到對端協商時，在 100 Mbps 會猜什麼？

## AI-ONLY

### 工單 A

```
R1#show ip interface brief
Interface                  IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0         192.168.1.254   YES manual administratively down down
GigabitEthernet0/1         unassigned      YES unset  administratively down down
```

診斷：g0/0 已有 IP，但被 `shutdown`（路由器介面預設就是 shutdown，管理員忘了 `no shutdown`）。
修正：

```
R1#configure terminal
R1(config)#interface g0/0
R1(config-if)#no shutdown
%LINK-3-UPDOWN: Interface GigabitEthernet0/0, changed state to up
%LINEPROTO-5-UPDOWN: Line protocol on Interface GigabitEthernet0/0, changed state to up
```

確認：`show ip interface brief` 變 `up / up`。

### 工單 B

```
SW2#show interfaces status

Port      Name               Status       Vlan       Duplex  Speed Type
Fa0/1     ## to PC3 ##       disabled     1            auto   auto 10/100BaseTX
Fa0/2     ## not in use ##   disabled     1            auto   auto 10/100BaseTX
Fa0/24    ## to SW1 ##       connected    1          a-half  a-100 10/100BaseTX
```

診斷：Fa0/1 Status 是 `disabled`＝被 `shutdown`（不是 `notconnect`；notconnect 才是沒接線）。
修正：`interface fa0/1` → `no shutdown`。確認：Status 變 `connected`。

陷阱：玩家若說「換網路線」→ 提醒 notconnect 與 disabled 的差別（disabled ＝ administratively down）。

### 工單 C

```
SW1#show interfaces status

Port      Name               Status       Vlan       Duplex  Speed Type
Fa0/24    ## to SW2 ##       connected    1            full    100 10/100BaseTX

SW2#show interfaces status

Port      Name               Status       Vlan       Duplex  Speed Type
Fa0/24    ## to SW1 ##       connected    1          a-half  a-100 10/100BaseTX

SW2#show interfaces fa0/24
FastEthernet0/24 is up, line protocol is up (connected)
  Hardware is Fast Ethernet, address is 0c2f.b0aa.1818 (bia 0c2f.b0aa.1818)
  Description: ## to SW1 ##
  Half-duplex, 100Mb/s, media type is 10/100BaseTX
  ...
     0 output errors, 143 collisions, 1 interface resets
```

診斷：SW1 手動 `speed 100` / `duplex full`（沒有 `a-` 前綴），SW2 還是 auto。SW2 偵測到 100 Mbps，但偵測不到對端的 duplex，依規則「速度 10 或 100 → half」，所以變 `a-half`。一邊 full、一邊 half ＝ **duplex mismatch**，結果是 collisions、效能變差（連線仍是 up/up，所以 ping 小封包看起來正常）。

修正（任選其一，最佳做法是兩端一致）：

```
! 做法 1：兩端都 auto（推薦）
SW1(config)#interface fa0/24
SW1(config-if)#speed auto
SW1(config-if)#duplex auto

! 做法 2：兩端都手動且一致
SW2(config)#interface fa0/24
SW2(config-if)#speed 100
SW2(config-if)#duplex full
```

確認：兩端 `show interfaces status` 的 Duplex 一致（`a-full` 或兩端都 `full`），collisions 不再增加（先 `clear counters` 再觀察）。

### 常見錯誤

- 只在 SW2 設 `duplex full` 卻沒設 speed：SW2 手動 duplex 但 speed 仍 auto 時，行為依平台，建議速度與雙工一起設（以官方文件為準）。
- 看 `show ip interface brief` 找 collisions：沒有 counters；counters 要用 `show interfaces <介面>`。
- 用 `show ip interface brief` 找 CRC／collisions：該指令沒有 counters，要看 `show interfaces <介面>`。
