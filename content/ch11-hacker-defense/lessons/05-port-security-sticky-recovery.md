---
id: ch11-l05
title: Port Security 進階：sticky、aging 與 err-disabled 恢復
days: [49]
videos: [sHN3jOJIido]
exam: [5.7]
xp: 10
---

# Port Security 進階：sticky、aging 與 err-disabled 恢復

## 故事鉤子

Hex 的筆電被擋下了，介面進入 err-disabled。Switchy 興奮地拔掉筆電，結果值班員小王的 PC 還是上不了網。「我已經把壞人趕走了耶！」Rooty：「介面被關了，趕走壞人只是第一步。」

## 比喻

叮！Err-disabled 像是「保全把門鎖死」。壞人走了，門還是鎖著，要有人拿鑰匙開（手動 `shutdown` / `no shutdown`），或設定「五分鐘後自動開鎖」（errdisable recovery）。**但如果壞人還站在門口，一開門他又衝進來。**（比喻在此為止：真實的 errdisable recovery 只會依計時器重新啟用介面，不會判斷違規裝置是否還在。）

## 正式說明

**Sticky secure MAC（黏性安全位址）**：`switchport port-security mac-address sticky`。
- 動態學到的 MAC 會被**自動寫進 running-config**，效果就像手動設定，但不用自己打。
- 下指令時，目前已動態學到的位址會「轉成」sticky；取消 sticky 時則轉回一般動態位址。
- Sticky 位址**不會 age out**，即使啟用了 `aging static`。
- 它只在 running-config，**要 `write memory`（或 `copy running-config startup-config`）才會留到重開機後**。介面 link down 時，sticky 位址仍會保留（Cisco 文件）。

**Aging（老化）**：預設 `aging time 0`＝不會過期。
- 只有「動態學到」的位址才會老化；手動設定的 static 位址預設不會，除非開 `switchport port-security aging static`。
- `aging type absolute`（預設）：學到後開始倒數，時間到就移除，即使仍持續收到該 MAC 的 frame；移除後可馬上再學。
- `aging type inactivity`：每收到該 MAC 的 frame 就重置倒數，等同一般的 MAC aging。

**MAC 位址表中的類型**：static 與 sticky 的 secure MAC 顯示為 static；一般動態 secure MAC 顯示為 dynamic。可用 `show mac address-table secure` 專門查看。`show port-security address` 則會顯示每個 secure 位址的類型（例如 SecureSticky）與剩餘老化時間。

**恢復 err-disabled 的兩種方式：**
1. **手動**：先拔掉違規裝置，再在介面下 `shutdown` → `no shutdown`。
2. **自動**：全域模式啟用 `errdisable recovery cause psecure-violation`，預設每 300 秒把符合原因的 err-disabled 介面自動啟用，可用 `errdisable recovery interval <秒>` 改計時。

**為何一定要先拔掉違規裝置？**
- 若合法位址是手動設定的：再次收到違規裝置 frame，介面又被關掉。
- 若合法位址是動態學來的：介面關閉時已被清除，重新啟用後**違規裝置反而可能成為新的合法 MAC**，這最糟。

## 指令與輸出

Sticky 設定：

```
Switch(config)# interface GigabitEthernet0/1
Switch(config-if)# switchport mode access
Switch(config-if)# switchport port-security
Switch(config-if)# switchport port-security mac-address sticky
```

PC1 傳過封包後，running-config 會自動長出一行：

```
Switch# show running-config interface GigabitEthernet0/1
interface GigabitEthernet0/1
 switchport mode access
 switchport port-security
 switchport port-security mac-address sticky
 switchport port-security mac-address sticky 0050.7966.6801
end

Switch# show port-security address
               Secure Mac Address Table
-------------------------------------------------------------------
Vlan    Mac Address       Type                          Ports   Remaining Age
                                                                   (mins)
----    -----------       ----                          -----   -------------
   1    0050.7966.6801    SecureSticky                  Gi0/1        -
-------------------------------------------------------------------
```

Aging 設定：

```
Switch(config-if)# switchport port-security aging time 30
Switch(config-if)# switchport port-security aging type inactivity
Switch(config-if)# switchport port-security aging static
```

啟用自動恢復並檢查：

```
Switch(config)# errdisable recovery cause psecure-violation
Switch(config)# errdisable recovery interval 180

Switch# show errdisable recovery
ErrDisable Reason            Timer Status
-----------------            --------------
arp-inspection               Disabled
bpduguard                    Disabled
...
psecure-violation            Enabled
...

Timer interval: 180 seconds

Interfaces that will be enabled at the next timeout:

Interface      Errdisable reason      Time left(sec)
---------      -----------------      --------------
  Gi0/1          psecure-violation         149
```

（`...` 為省略的其他原因列；實際清單依機型與版本而異。）

手動恢復：

```
Switch(config)# interface GigabitEthernet0/1
Switch(config-if)# shutdown
Switch(config-if)# no shutdown
```

## 考試會怎麼考

1. **Sticky**：寫進 running-config、不 age out、要存檔才永久。看到 `sticky` 就想到「動態學但像靜態」。
2. **CLI 判讀題**：`Maximum 4 / Total 4 / Configured 1 / Sticky 3`，動態學到的是 **3 個**（sticky 雖然看起來像 static，其實是動態學來的）。
3. **兩種恢復方式**：`shutdown` + `no shutdown`，或 `errdisable recovery cause psecure-violation`。**單獨拔線不能恢復**。
4. 原因名稱是 `psecure-violation`，預設計時 300 秒，預設所有原因的自動恢復都是**關閉**。
5. 電話後接 PC 的情境，要把 maximum 調成 2（或以上）。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| Sticky secure MAC address | 黏性安全 MAC | A dynamically learned secure MAC address that is added to the running-config. |
| Aging time | 老化時間 | The time after which dynamically learned secure MAC addresses are removed; the default is 0 (never). |
| Absolute aging | 絕對老化 | The timer starts when the address is learned and is not reset by incoming frames. |
| Inactivity aging | 閒置老化 | The timer is reset every time a frame from that source MAC address is received. |
| aging static | 靜態位址老化 | Allows statically configured secure MAC addresses to age out too; sticky addresses never age out. |
| errdisable recovery | err-disable 自動恢復 | Automatically re-enables err-disabled interfaces after a timer, only for the causes that are enabled. |
| psecure-violation | psecure-violation | The errdisable cause name for a port security violation. |
| errdisable recovery interval | 恢復間隔 | The recovery timer in seconds; the default is 300. |
| shutdown / no shutdown | 手動恢復 | The manual way to re-enable an err-disabled interface after removing the unauthorized device. |
| show mac address-table secure | 查看安全 MAC | Displays secure MAC addresses in the MAC address table; sticky and static ones show as type static. |

## 記憶口訣

Sticky = 「**學了就黏**」：學到就黏進 running-config，但不存檔就不黏牢。
恢復三部曲：**拔→關→開**（先拔裝置，再 shutdown、no shutdown）。

## Check-in

**Q1.** Where are dynamically learned **sticky** secure MAC addresses stored, and how do you ensure they survive a switch reload?
A. In flash memory automatically; no action needed
B. In `running-config`; you must save them to `startup-config` with `copy running-config startup-config` (or `write memory`)
C. In the DHCP snooping binding table; enable DAI
D. In ROMMON; reboot the switch immediately

**Q2.** Which global configuration command enables automatic recovery for interfaces err-disabled by port security, and what is the default recovery interval?
A. `errdisable recovery cause port-security`; 60 seconds
B. `errdisable recovery cause psecure-violation`; 300 seconds
C. `errdisable recovery cause bpduguard`; 300 seconds
D. `switchport port-security recovery`; 180 seconds

**Q3.** Why should you disconnect the unauthorized device **before** re-enabling an err-disabled port that used dynamic (non-static) secure MAC learning?
A. Otherwise, the switch cannot accept `no shutdown`
B. Because dynamically learned secure MACs were cleared when the port went down, so the unauthorized device could be learned as the new legitimate MAC once the port comes back up
C. Because sticky MAC addresses age out in 1 second
D. Because the switch will erase its startup-config

<!-- AI-ONLY -->
**Q1 答案：B。** 中文大意：Sticky secure MAC 存在哪個設定檔？如何讓重開機後仍保留？Sticky 位址會自動寫進 `running-config`，必須執行 `write memory` 或 `copy running-config startup-config` 存檔，重開機才不會遺失。
**Q2 答案：B。** 中文大意：哪條全域指令啟用 port security 的自動恢復？預設計時多久？指令為 `errdisable recovery cause psecure-violation`，預設計時器為 **300 秒**（5 分鐘，可用 `errdisable recovery interval <秒>` 調整）。
**Q3 答案：B。** 中文大意：動態學習合法 MAC 的介面恢復前為何必先拔除違規裝置？介面關閉時動態學來的 MAC 已被清除，若沒先拔除違規裝置就直接恢復，違規裝置搶先送 frame 反而會成為新的合法 MAC。
<!-- /AI-ONLY -->

## 來源

- Cisco Catalyst 9300 Port Security Configuration Guide（sticky MAC 不會隨 `aging static` 老化、寫入 running-config、errdisable recovery cause `psecure-violation` 與預設 300 秒間隔）— https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-9/configuration_guide/sec/b_179_sec_9300_cg/port_security.html （經 WebSearch 摘要確認，原文未直接開啟）。
