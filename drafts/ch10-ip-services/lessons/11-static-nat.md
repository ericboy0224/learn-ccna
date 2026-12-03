---
id: ch10-l11
title: Static NAT：一對一的專屬分機
days: [44]
videos: [2TZCfTgopeg, vir6n_NVZFw]
exam: [4.1]
xp: 10
---

# Static NAT：一對一的專屬分機

╔═ 第 10 章 · IP 服務中心 ═╗

## 故事鉤子

三台 PC 從早上就一直哭：「我 ping 不到 Internet！」Rooty 把你叫到 R1 前面：「你知道原因（私有位址被 ISP 丟掉）。現在動手：給這三台各配一個專屬的對外號碼。」他補一句：「記得告訴 R1，哪個介面是裡面，哪個是外面。他分不出來就不會翻。」

## 比喻

叮！Switchy：Static NAT 就像大樓幫三位主管各自申請**直撥專線**。分機 101 永遠對應外線 2201，分機 102 永遠對應 2202。表格是人工寫死的，不會過期，也不能兩個人共用同一支外線號碼。

> 比喻在此為止：直撥專線通常只是「撥出去」；Static NAT 則是**雙向**，外面的人也能主動打進 inside global 位址。另外電話號碼沒有 port，而 static NAT 不改 port，也不會因逾時而消失。

## 正式說明

設定只有兩件事：

1. **指定介面方向**：連內網的介面 `ip nat inside`，連外網的介面 `ip nat outside`。NAT 只處理從 inside 介面進、從 outside 介面出的流量（反向則還原）。
2. **寫死對應**：`ip nat inside source static <inside local> <inside global>`。

規則：

- **一對一**：同一個 inside global 不能對應兩個 inside local，第二條指令會被拒絕。
- inside global 是公有位址，你必須真的「擁有」它（或是 ISP 分給你），而且要讓 ISP 知道怎麼送到 R1。
- Static 的對應**永久在表中**，不會逾時；設定 static 後，依 IOS 版本，流量走過時可能還會多出**動態的翻譯項目**（逾時就消失；下面輸出就是這種情況，不同版本不一定顯示）。
- Static NAT 是**雙向**的：Internet 上的人也可以主動連到 inside global 位址，由 R1 翻回內部主機（所以適合對外提供服務的伺服器）。

### 本課拓樸與位址

```
PC1 192.168.10.11 ─┐
PC2 192.168.10.12 ─┼─ SW1 ── G0/1 [R1] G0/0 ── ISP ── DNS 198.51.100.53
PC3 192.168.10.13 ─┘   inside 192.168.10.254      outside 203.0.113.1/24
                                                  (ISP 在 203.0.113.254)
```

| inside local | inside global |
|---|---|
| 192.168.10.11 | 203.0.113.11 |
| 192.168.10.12 | 203.0.113.12 |
| 192.168.10.13 | 203.0.113.13 |

## 指令與輸出

```
R1(config)# interface g0/1
R1(config-if)# ip nat inside
R1(config-if)# exit
R1(config)# interface g0/0
R1(config-if)# ip nat outside
R1(config-if)# exit
R1(config)# ip nat inside source static 192.168.10.11 203.0.113.11
R1(config)# ip nat inside source static 192.168.10.12 203.0.113.12
R1(config)# ip nat inside source static 192.168.10.13 203.0.113.13
R1(config)# end
```

設定完還沒有流量時：

```
R1# show ip nat translations
Pro  Inside global      Inside local       Outside local      Outside global
---  203.0.113.11       192.168.10.11      ---                ---
---  203.0.113.12       192.168.10.12      ---                ---
---  203.0.113.13       192.168.10.13      ---                ---
```

注意欄位順序是 **Inside global 在左、Inside local 在右**，與設定指令的順序相反。

PC1 去 ping 並用 DNS 查詢 198.51.100.53 之後：

```
R1# show ip nat translations
Pro  Inside global         Inside local          Outside local         Outside global
---  203.0.113.11          192.168.10.11         ---                   ---
---  203.0.113.12          192.168.10.12         ---                   ---
---  203.0.113.13          192.168.10.13         ---                   ---
icmp 203.0.113.11:1        192.168.10.11:1       198.51.100.53:1       198.51.100.53:1
udp  203.0.113.11:49152    192.168.10.11:49152   198.51.100.53:53      198.51.100.53:53
```

（ICMP 的「埠」其實是 ICMP identifier；UDP 來源埠為示意。）
重點：inside local 翻成 inside global，但 **outside local = outside global**，且 static NAT **不改埠號**。

```
R1# show ip nat statistics
Total active translations: 5 (3 static, 2 dynamic; 2 extended)
Outside interfaces:
  GigabitEthernet0/0
Inside interfaces:
  GigabitEthernet0/1
...
R1# clear ip nat translation *
R1# show ip nat translations
Pro  Inside global      Inside local       Outside local      Outside global
---  203.0.113.11       192.168.10.11      ---                ---
---  203.0.113.12       192.168.10.12      ---                ---
---  203.0.113.13       192.168.10.13      ---                ---
```

`clear ip nat translation *` 只清**動態**項目；static 要移除只能用 `no ip nat inside source static ...`。

排錯：翻譯沒發生時依序檢查 ① `ip nat inside/outside` 有沒有設、有沒有設反；② static 指令位址是否打錯；③ 路由與 ISP 是否知道回到 203.0.113.0/24；④ `show ip nat statistics` 與 `debug ip nat`。

## 考試會怎麼考

1. **指令判讀**：`ip nat inside source static <inside local> <inside global>`，前面是私有、後面是公有。
2. **重複對應被拒絕**：已有 `static 10.0.0.1 20.0.0.1`，再下 `static 10.0.0.2 20.0.0.1` 會被拒絕，只有 10.0.0.1 會被翻。
3. **`clear ip nat translation *` 後剩幾筆**：只剩 static。例如表中 3 static + 4 dynamic，清完剩 3。
4. **看表指認位址**：問「某 PC 的真實位址」就是 inside local；NAT 後的位址是 inside global。
5. **一對一**，所以不節省公有位址。
6. 陷阱：介面 inside/outside 設反，或漏設其中一個，NAT 不會發生；`show ip nat translations` 的欄位順序是 global 在前。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| static NAT | 靜態 NAT | A manually configured, permanent one-to-one mapping between an inside local and an inside global address. |
| ip nat inside / ip nat outside | 標示 NAT 內外介面 | Interface commands that mark which interface faces the inside network and which faces the outside network. |
| ip nat inside source static | 靜態來源 NAT 指令 | Global command that maps an inside local address to an inside global address (local first, global second). |
| inside local | 內部本地位址 | The address actually configured on the inside host. |
| inside global | 內部全域位址 | The address that represents the inside host to the outside world after translation. |
| show ip nat translations | 檢視翻譯表 | Displays the NAT translation table; the Inside global column is listed before Inside local. |
| show ip nat statistics | 檢視 NAT 統計 | Displays total active translations, the inside and outside interfaces, and configured mappings. |
| clear ip nat translation * | 清除動態翻譯 | Removes all dynamic translation entries; static entries remain. |
| bidirectional | 雙向 | Static NAT lets traffic start from either side because the mapping always exists. |

## 記憶口訣

- 指令順序：**in-source-static 先「本」後「公」**（先 local、後 global）。
- 表格順序：**Global 先、Local 後**（跟指令相反，易錯）。
- 清除：`clear` 只清「會過期的」，**static 永久留下**。

## Check-in

**Q1.** Which global configuration command creates a static NAT mapping so that inside host `192.168.10.12` is translated to public IP `203.0.113.12`?
- A. `ip nat inside source static 203.0.113.12 192.168.10.12`
- B. `ip nat inside source static 192.168.10.12 203.0.113.12`
- C. `ip nat outside source static 192.168.10.12 203.0.113.12`
- D. `ip nat pool static 192.168.10.12 203.0.113.12`

**Q2.** Router R1 currently has 3 static NAT entries and 2 dynamic translation entries. After an administrator runs `clear ip nat translation *`, what value does `show ip nat statistics` report for Total active translations?
- A. 0
- B. 2
- C. 3
- D. 5

**Q3.** Static NAT is configured on R1, and `show ip nat translations` displays the static entries, but traffic from inside PCs is never translated and no dynamic extended entries appear. What is the most likely missing configuration?
- A. `ip dhcp pool` on R1
- B. `ip nat inside` and/or `ip nat outside` on the router interfaces
- C. `ip nat translation timeout`
- D. `overload` at the end of the static NAT statement

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：哪個全域設定指令把內部主機 `192.168.10.12` 靜態對應到公有 IP `203.0.113.12`？
語法為 `ip nat inside source static <inside local> <inside global>`，先私有（local）後公有（global），與 `show ip nat translations` 表格顯示順序相反。

**Q2 答案：C。**
中文大意：R1 有 3 筆 static 與 2 筆 dynamic NAT 項目，執行 `clear ip nat translation *` 後還剩幾筆？
`clear ip nat translation *` 只會清除動態翻譯條目，靜態對應不受影響，因此剩下 3 筆。

**Q3 答案：B。**
中文大意：已設 static NAT 且表裡看得到靜態項目，但內網封包完全沒有被翻譯，最可能漏了什麼設定？
最常見原因是漏設或設反了介面上的 `ip nat inside`（內網介面）與 `ip nat outside`（外網介面），路由器不知何時觸發翻譯。

**答錯引導：** Q1 若選 A，提醒口訣「指令先本（local）後公（global），表格才先公後本！」
<!-- /AI-ONLY -->

## 來源

- RFC 3022 — Traditional IP Network Address Translator (Traditional NAT)：https://datatracker.ietf.org/doc/html/rfc3022
- Cisco IOS IP Addressing Services Configuration Guide — Configuring NAT for IP Address Conservation：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/ipaddr_nat/configuration/15-mt/nat-15-mt-book/iadnat-addr-consv.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 4.1）：https://learningnetwork.cisco.com/s/ccna-exam-topics
