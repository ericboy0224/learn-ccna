---
id: ch04-c04
type: troubleshoot
xp: 30
topics: [subnet-mask, default-gateway, same-subnet, ping-troubleshooting]
---

# 挑戰 4：Mask 懸案，ping 不通的四台電腦

## 任務

封包城的新辦公室剛裝好網路，但員工回報：「有些電腦能 ping、有些不能。」路由老大 Rooty 把四張工作單丟給你：「R1 的介面我已經確認過了。問題在電腦端。找出**每一個**錯誤，說出原因並修好。」

你只能用 `ipconfig`、`ping` 與 `show ip interface brief` 調查，不能直接看答案。

English task: *Find and fix every IP address, subnet mask and default gateway misconfiguration on the PCs so that all hosts can ping each other; use only ipconfig, ping and show ip interface brief.*

## 拓樸

```
 LAN-A 192.168.10.0/26                      LAN-B 192.168.10.64/26

 [PC-A]──┐                                    ┌──[PC-C]
          [SW1]──Gi0/0   R1   Gi0/1──[SW2]──┤
 [PC-B]──┘     .62               .126        └──[PC-D]
```

R1 的狀態（已確認正確）：

```
R1#show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     192.168.10.62   YES manual up                    up
GigabitEthernet0/1     192.168.10.126  YES manual up                    up
GigabitEthernet0/2     unassigned      YES unset  administratively down down
```

四台電腦（玩家一開始看到的設定）：

| 電腦 | IP | Mask | Default gateway |
|---|---|---|---|
| PC-A | 192.168.10.10 | 255.255.255.192 | 192.168.10.62 |
| PC-B | 192.168.10.20 | 255.255.255.224 | 192.168.10.62 |
| PC-C | 192.168.10.70 | 255.255.255.192 | 192.168.10.62 |
| PC-D | 192.168.10.140 | 255.255.255.192 | 192.168.10.126 |

## 驗收條件

1. Identify and fix all misconfigurations（共 3 個，在 PC-B、PC-C、PC-D）。
2. After the fix, these pings all succeed：PC-A ↔ PC-B、PC-A ↔ PC-C、PC-A ↔ PC-D、PC-B ↔ PC-C、PC-C ↔ PC-D。
3. Explain the root cause of each symptom (wrong mask / wrong default gateway / wrong subnet)，用自己的話解釋每個錯誤為什麼會造成那種症狀（尤其是「為什麼 PC-B 只 ping 得到 PC-A」）。

## 提示

- **L1（方向）**：先問自己，每一台電腦的 IP、mask、gateway 是否都落在**同一個子網**？用魔術數字算出 LAN-A 與 LAN-B 各自的範圍。
- **L2（具體）**：LAN-A 是 `192.168.10.0/26`（`.0 - .63`），LAN-B 是 `192.168.10.64/26`（`.64 - .127`）。比對每台電腦的三個欄位：IP 在不在自己那一段？mask 長度對不對？gateway 是不是 R1 在**自己這一段**的介面？
- **L3（近乎答案）**：PC-B 的 mask 比 LAN-A 的 `/26` 長，它眼中的「自己的子網」縮小到連 gateway 都不在裡面；PC-C 的 gateway 填的是 R1 另一邊的位址；PC-D 的 IP 落在 `.128/26`，根本不在 R1 Gi0/1 那一段。三個問題各自要改哪個欄位，由玩家決定。

## AI-ONLY

### 故障注入清單

| # | 故障 | 位置 | 症狀 |
|---|---|---|---|
| 1 | mask 錯誤：`255.255.255.224`（應為 `255.255.255.192`） | PC-B | PC-B 認為自己的子網是 `192.168.10.0/27`（`.0 - .31`），gateway `.62` 在這個範圍外，無法把封包交給 gateway：PC-B ping PC-A（`.10`，在 `.0/27` 內）成功，ping 任何 LAN-B 電腦或 gateway 失敗 |
| 2 | gateway 錯誤：`192.168.10.62`（應為 `192.168.10.126`） | PC-C | `192.168.10.62` 屬 `192.168.10.0/26`，不在 PC-C 的子網（`.64/26`）內，PC-C 無法把封包送給它；PC-C 只能與同網的 PC-D（修正 PC-D 之後）互通，無法 ping LAN-A |
| 3 | IP 錯誤：`192.168.10.140`（應在 `192.168.10.65 - .125`，例如 `.100`） | PC-D | `192.168.10.140/26` 屬於 `192.168.10.128/26`，與 gateway `192.168.10.126`（屬 `.64/26`）不同網，PC-D 連 gateway 都 ping 不到 |

（所有位址歸屬已以 Python `ipaddress` 驗算：`.62` 屬 `.0/26`；`.70`、`.100`、`.126` 屬 `.64/26`；`.140` 屬 `.128/26`；`.20/27` 的網路是 `.0/27`，不含 `.62`。）

### 模擬輸出

故障 1：

```
C:\>ipconfig
   IPv4 Address. . . . . . . . . . . : 192.168.10.20
   Subnet Mask . . . . . . . . . . . : 255.255.255.224
   Default Gateway . . . . . . . . . : 192.168.10.62

C:\>ping 192.168.10.10
Reply from 192.168.10.10: bytes=32 time<1ms TTL=128

C:\>ping 192.168.10.70
Request timed out.
Request timed out.
```

故障 2：

```
C:\>ping 192.168.10.10
Request timed out.
C:\>ping 192.168.10.62
Request timed out.
```

故障 3：

```
C:\>ipconfig
   IPv4 Address. . . . . . . . . . . : 192.168.10.140
   Subnet Mask . . . . . . . . . . . : 255.255.255.192
   Default Gateway . . . . . . . . . : 192.168.10.126

C:\>ping 192.168.10.126
Request timed out.
```

（真實電腦對無法到達的目的地可能顯示 `Request timed out.`、`General failure` 或 `Destination host unreachable`，依作業系統與情況而異；主持人可擇一，同一個挑戰內保持一致。TTL 起始值依 OS 而異，Windows 常見 128。）

（本檔為模擬輸出，`C:\>` 代表玩家 PC 的命令提示字元，不是 Cisco IOS。）

### 修正與驗證

- PC-B：mask 改為 `255.255.255.192`。
- PC-C：gateway 改為 `192.168.10.126`。
- PC-D：IP 改為 `192.168.10.100`（或 `.65 - .125` 之間未使用的位址，不可是 `.64` 或 `.127`，也不可與 PC-C 的 `.70` 相同）。

修正後主持人要求玩家再用 `ping` 驗證 5 組路徑；跨子網要經過 R1，同子網則直接通。TTL 以模擬的 PC 起始值（例如 128）為準：跨一台 router 少 1，同子網不變。

### 判分提醒

- 玩家只修一個、其他沒發現：不過關，告知「還有 N 個問題」，不說是哪個。
- 玩家把 R1 介面改掉：反例，R1 已確認正確，請玩家說明為什麼不該動 router（改 router 會破壞其他電腦）。
- 玩家把 PC-D 設成 `192.168.10.64` 或 `.127`：那是網路位址／廣播位址，不可用於主機。
- 注意：本挑戰刻意**不使用**「mask 太短、PC 誤以為對方同網」的故障，因為 Cisco router 預設啟用 proxy ARP，會讓那類故障的症狀變得不一致；那是後面章節的主題。
