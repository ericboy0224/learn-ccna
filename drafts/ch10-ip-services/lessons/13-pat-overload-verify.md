---
id: ch10-l13
title: PAT（NAT Overload）：全公司共用一個公開 IP
days: [45]
videos: [kILDNs4KjYE, vNs1xxiwGJs]
exam: [4.1]
xp: 10
---

# PAT（NAT Overload）：全公司共用一個公開 IP

╔═ 第 10 章 · IP 服務中心 ═╗

## 故事鉤子

Dynamic NAT 上線第一天，Rooty 的桌面電話響了：「第三台電腦上不了網。」你查了一下，pool 只有兩個位址，兩台電腦各占一個，第三台的封包被路由器丟掉，上不了網。Rooty 說：「你家的 Wi-Fi 路由器，手機、筆電、電視一起上網，用了幾個公開 IP？」你愣了一下：「……一個？」

## 比喻

叮！Switchy 說：PAT 像「公寓信箱」。整棟樓只有一個地址（公開 IP），但每個住戶的信封都標了**分機號碼**（port）。快遞員（路由器）把「分機號碼 → 哪一戶」記在小本本上，回信來了看號碼就知道要送去哪一戶。地址只有一個，卻能服務一整棟樓。

> 比喻在此為止：真實的 port 是 Layer 4 的欄位，來源 port 通常由主機隨機選（不是住戶固定的分機）；路由器只在撞號時才改 port，而且翻譯表有逾時，過期就會被清掉。

> 小鉤子：如果兩戶剛好挑到同一個分機號碼怎麼辦？繼續看。

## 正式說明

**PAT（Port Address Translation）**，又叫 **NAT overload**：除了翻譯 IP，**必要時連 Layer 4 port 一起翻譯**，讓很多台內網主機**同時**共用一個 inside global IP。

為什麼可行？TCP/UDP port 是 16 bit，有 65,000 多個號碼；每條連線用「IP + port」當唯一識別。

**範例：兩台 PC 同時查 DNS（8.8.8.8:53）**

```
PC1 192.168.0.167:54321 ──┐                    ┌─ 100.0.0.1:54321 ─► 8.8.8.8:53
                         R1 (PAT, 100.0.0.1) ──┤
PC2 192.168.0.168:54321 ──┘                    └─ 100.0.0.1:54322 ─► 8.8.8.8:53
```

- PC1、PC2 剛好都挑 source port 54321。
- R1 把兩者的 source IP 都換成 `100.0.0.1`；PC1 的 port 不變，PC2 的 port **改成沒人用的另一個**，才分得出回程封包屬於誰。
- 如果兩台挑的 port 本來就不同，路由器就**不必**改 port。

**PAT 的特性**

| 項目 | 說明 |
|---|---|
| 對應關係 | **多對一**（多個 inside local → 一個 inside global） |
| 一對一的簡單條目 | `show ip nat translations` 裡**不會**出現 `---` 那種簡單對應，只有帶 port 的 tcp/udp/icmp 條目 |
| 最常用 | 三種 NAT（static、dynamic、PAT）中使用最廣，家用路由器、公司出口幾乎都是 PAT |
| 位址 | 可用 pool（少量位址留擴充空間）或直接用**路由器自己外網介面的 IP** |

**兩種設定法**

1. **Pool + overload**：跟 dynamic NAT 一樣，結尾多一個關鍵字 `overload`。
2. **Interface + overload**（更常見）：不建 pool，直接借用外網介面 IP。

## 指令與輸出

**方法 1：pool + overload**（跟 Dynamic NAT 只差最後一個字）

```
R1(config)# interface g0/1
R1(config-if)# ip nat inside
R1(config-if)# interface g0/0
R1(config-if)# ip nat outside
R1(config-if)# exit
R1(config)# access-list 1 permit 192.168.0.0 0.0.0.255
R1(config)# ip nat pool POOL1 100.0.0.1 100.0.0.3 prefix-length 24
R1(config)# ip nat inside source list 1 pool POOL1 overload
```

> pool 只放 3 個位址也沒關係，`prefix-length` 只是檢查三個位址都在 `100.0.0.0/24` 裡。

**方法 2：直接用外網介面 IP**

```
R1(config)# ip nat inside source list 1 interface g0/0 overload
```

這行的意思：ACL 1 允許的來源，全部換成 **G0/0 的 IP**（例如 `203.0.113.1`），用 port 區分。

> 小細節（Lab 發現）：在已經有 `ip nat inside source list 1 pool POOL1` 的情況下再輸入 `... list 1 interface g0/0 overload`，新的會**直接取代**舊的那一行（Lab 用 `show run | include nat` 驗證過）。舊 pool 還在設定裡，不想留可以 `no ip nat pool POOL1`。

**驗證：**

```
R1# show ip nat translations
Pro Inside global         Inside local          Outside local         Outside global
udp 203.0.113.1:65205     192.168.0.167:65205   8.8.8.8:53            8.8.8.8:53
udp 203.0.113.1:59641     192.168.0.168:59641   8.8.8.8:53            8.8.8.8:53

R1# show ip nat statistics
Total active translations: 2 (0 static, 2 dynamic; 2 extended)
Outside interfaces:
  GigabitEthernet0/0
Inside interfaces:
  GigabitEthernet0/1
Dynamic mappings:
-- Inside Source
[Id: 1] access-list 1 interface GigabitEthernet0/0 refcount 2
```

怎麼讀：**Inside global 欄位 IP 一樣、port 不同**，Inside local 欄位是不同主機 → 這就是 PAT。

**排錯清單（「設了卻沒翻譯」的常見原因）**

| 症狀 | 檢查 |
|---|---|
| `show ip nat translations` 完全空白 | `ip nat inside` / `ip nat outside` 漏設或**設反**（用 `show ip nat statistics` 看 Inside/Outside interfaces 對不對） |
| 有設，但某個網段的主機沒條目 | ACL 不符：用 `show access-lists` 看 permit 是否涵蓋該來源、wildcard 是否寫對 |
| 某幾台能出去、其他不行（dynamic，非 PAT） | Pool 用光：`show ip nat statistics` 看 `allocated 2 (100%), misses N` |
| 翻譯正常但 ping 不通 | 路由問題：路由器有沒有 default route？ISP 端有沒有回程路由？ |
| 外網介面是 DHCP 拿到的 IP | 用 `interface ... overload`，IP 變了也自動跟著換 |

> 排錯小工具：`debug ip nat` 可看即時翻譯（`NAT: s=...->..., d=...`），但**正式環境小心使用**，輸出量大會拖慢路由器；用完 `undebug all`。

## 考試會怎麼考

1. **哪種 NAT 最省公開 IP？** NAT overload（PAT）。
2. **Overload 的設定：** pool 版是 `... pool NAME overload`，介面版是 `... interface g0/0 overload`。看到少了 `overload` 就是 dynamic NAT（一對一）。
3. **Inside global 該是哪個 IP？** 用介面版 PAT 時是**外網（outside）介面**的 IP，不是內網介面。（Boson 題：`203.0.113.62` 對，`10.1.7.1` 錯。）
4. **讀 translation 表：** inside local = 內網主機真實 IP；outside local/global = 目的主機 IP；inside global = 對外那個 IP。
5. **ACL 用 wildcard，且 deny 只代表不翻譯。** `/27` → `0.0.0.31`，`/24` → `0.0.0.255`。
6. 陷阱：PAT 的表裡**沒有** `---` 簡單對應；只出現 tcp/udp/icmp 條目。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| PAT (Port Address Translation) | 連接埠位址轉換 | NAT that translates the IP address and, if necessary, the Layer 4 port so many inside hosts share one inside global address. |
| NAT overload | NAT 超載 | Another name for PAT; configured with the overload keyword. |
| many-to-one | 多對一 | Many inside local addresses map to a single inside global address. |
| ip nat inside source list ... interface ... overload | 借用介面 IP 的 PAT 指令 | Translates matching sources to the IP address of the specified outside interface, using ports to track flows. |
| ip nat inside source list ... pool ... overload | 使用 pool 的 PAT 指令 | PAT using an address pool; the same as dynamic NAT plus the overload keyword. |
| port number | 連接埠號 | A 16-bit Layer 4 value (0 to 65535) used to distinguish communication flows. |
| show ip nat translations | 檢視翻譯表 | Shows entries with protocol and port, e.g. udp 203.0.113.1:65205 mapped to 192.168.0.167:65205. |
| inside global address | 內部全域位址 | With interface-based PAT it is the IP address of the outside interface. |

## 記憶口訣

- **Port 是分機號碼**：IP 是大樓地址，port 是住戶分機。
- **Overload = 超載（很多人擠一個 IP）**；沒有 overload = 老老實實一對一。
- 排錯口訣：**「方向、名單、牌子、路」**：inside/outside 方向 → ACL 名單 → pool 牌子夠不夠 → 路由。

## Check-in

**Q1.** 下列設定要讓 `10.0.1.0/27` 都使用路由器 `G0/1`（外網介面）的 IP 上網。哪一行 NAT 指令正確？ACL 的 wildcard 應該是多少？

**Q2.** `show ip nat translations` 輸出中，有三筆 inside global 都是 `203.0.113.1`，但 port 分別是 1024、1025、1026，inside local 是三台不同 PC。這是哪一種 NAT？

**Q3.** 管理員設完 PAT，PC 完全上不了網，`show ip nat translations` 是空的。請列出至少兩個要檢查的地方。

<!-- AI-ONLY -->
**A1.** `ip nat inside source list <ACL> interface g0/1 overload`；ACL wildcard `0.0.0.31`（/27 → 32 個位址 → 0.0.0.31）。若玩家寫 `255.255.255.224` 要提醒是 subnet mask 不是 wildcard。

**A2.** PAT（NAT overload）：多個 inside local 共用一個 inside global IP，靠 port 區分。

**A3.** (1) `ip nat inside` / `ip nat outside` 是否漏設或設反（`show ip nat statistics` 或 `show run int`）；(2) ACL 是否涵蓋來源網段、wildcard 是否正確；(3) NAT 指令引用的 ACL 編號或介面是否打錯（漏掉 `overload` 則通常只有第一台能出去，不會是完全空白）；(4) 路由（default route）是否存在。答出任兩項即可。
<!-- /AI-ONLY -->
