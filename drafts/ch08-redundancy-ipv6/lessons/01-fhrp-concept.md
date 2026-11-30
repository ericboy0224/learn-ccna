---
id: ch08-l01
title: 閘道掛了怎麼辦？FHRP 的核心概念
days: [29]
videos: [43WnpwQMolo]
exam: [3.5]
xp: 10
---

# 閘道掛了怎麼辦？FHRP 的核心概念

## 故事鉤子

叮！歡迎來到備援與 IPv6 新城！早上八點，封包城商業區所有電腦同時上不了網，原因只有一個：唯一那台路由器 R1 的電源線被清潔阿姨踢掉了。機房明明還有一台閒著的備用路由器 R2，大家卻都在乾等。Rooty 咬著咖啡說：「備援設備有，但沒人知道要換過去。這才是問題。」

## 比喻

想像公司只有一個總機分機號碼 `100` 貼在每個人的電話旁。分機 100 對應到小美的桌上電話。小美請假，電話沒人接，大家還是撥 100。

如果改成：**總機 100 不屬於任何一個人，而是「值班櫃台」**。小美在就小美接，小美不在就換小華接。大家手上的號碼永遠不用改。

FHRP（First Hop Redundancy Protocol，第一跳備援協定）就是這個值班櫃台。「100」就是 **虛擬 IP（VIP）**。

> **比喻在此為止：** 真實的 FHRP 不是「人工接力」。兩台路由器靠 multicast Hello 自動協商角色，還要配一個 **虛擬 MAC**；總機比喻沒有 MAC、沒有 Hello，也沒有「切換後要通知交換器」這回事，這些都要看下面的正式說明。

## 正式說明

**問題在哪？** 每台電腦通常只設定一個 default gateway（預設閘道）。R1 掛了，電腦還是把封包丟給 R1 的 IP；R2 活得好好的，電腦卻不知道要換。

**FHRP 的做法：**

1. R1、R2 共用一個 **虛擬 IP**（例如 `172.16.0.254`）和一個 **虛擬 MAC**。
2. 電腦的 default gateway 改設成這個虛擬 IP，而不是 R1 的真實 IP。
3. 兩台路由器用 **multicast Hello** 互相打招呼，協商角色：一台 **Active**（當閘道），另一台 **Standby**（待命）。
4. 電腦 ARP 虛擬 IP 時，只有 Active 會回覆虛擬 MAC。
5. Active 掛了，Standby 發現 Hello 消失，接手當 Active。

> 「第一跳」的意思：default gateway 是封包離開本地網路後碰到的第一個路由器（first hop）。

**切換之後，誰要更新什麼？** 電腦的 ARP 表不用改（VIP → 虛擬 MAC 沒變）。要更新的是 **交換器的 MAC address table**。新的 Active 會發 **gratuitous ARP**（免費 ARP，不用別人問就主動廣播的 ARP reply，目的 MAC 是 `ffff.ffff.ffff`），讓每台交換器重新學到「虛擬 MAC 現在在我這個 port」。

**Preemption（搶佔）：** 舊 Active 恢復後，預設 **不會** 搶回來，只會變成 Standby（跟 OSPF 的 DR/BDR 一樣不搶）。要搶回來必須手動啟用 preempt。

## 考試會怎麼考

- **目的**：FHRP 提供「冗餘的 default gateway」給同一個子網的主機。這是最標準答案。
- **新 Active 發什麼？** 選 **gratuitous ARP**（不是 ARP request、不是普通 ARP reply；題目寫 best answer 時選最精確的）。
- **主機的 default gateway 要設成什麼？** 虛擬 IP，不是任何一台路由器的真實 IP。
- **陷阱**：FHRP 不是一個協定的名字，是一「類」協定（HSRP、VRRP、GLBP）。選項若寫「FHRP 是 Cisco 專有協定」是錯的。
- **陷阱**：主機的 ARP 表在切換時不需要更新，需要更新的是交換器的 MAC 表。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| First Hop Redundancy Protocol (FHRP) | 第一跳備援協定 | A class of protocols that lets two or more routers provide a redundant default gateway for a subnet. |
| Virtual IP (VIP) | 虛擬 IP | The shared IP address that hosts use as their default gateway. |
| Virtual MAC | 虛擬 MAC | The MAC address the active router uses when replying to ARP for the VIP. |
| Active / Standby | 作用中／待命 | The active router forwards traffic; the standby takes over if the active fails. |
| Preemption | 搶佔 | Lets a router with higher priority take back the active role when it returns. |
| Gratuitous ARP | 免費 ARP | An unsolicited ARP reply, broadcast to ffff.ffff.ffff, that updates switch MAC tables. |

## 記憶口訣

**「一個 VIP，兩台輪班；Hello 打招呼，ARP 免費發。」**

## Check-in

**Q1.** FHRP 主要解決什麼問題？

A. 讓兩台交換器共用 MAC 表　B. 讓同一子網的主機有備援的 default gateway　C. 讓 STP 收斂更快　D. 讓路由器自動學到對方的路由

**Q2.** Active 路由器故障、Standby 接手後，它會發送什麼讓交換器更新 MAC address table？

**Q3.** 原本的 Active 路由器重新開機上線，在預設設定下會發生什麼事？

<!-- AI-ONLY -->
**Q1 答案：** B。FHRP 的目的是為主機提供冗餘的 default gateway。A、C、D 都不是 FHRP 的功能。
**Q2 答案：** gratuitous ARP（以虛擬 MAC 為來源的免費 ARP reply，廣播），讓交換器重新學習虛擬 MAC 所在的 port。
**Q3 答案：** 預設不搶佔（non-preemptive），舊的 Active 上線後變成 Standby；要搶回 Active 必須設定 preempt。
<!-- /AI-ONLY -->
