# 第 9 章小抄：ACL 關卡（Access Control Lists）

> 對應 CCNA 200-301 v1.1 Exam Topic **5.6 Configure and verify access control lists**

## 1. 四大核心運作規則

1. **先建立、再套用**：Global config 建好的 ACL 不生效，必須套在介面方向（`ip access-group <id/name> {in|out}`）或 VTY 線路（`access-class <id/name> in`）。
2. **由上而下、命中就停（Top-down, First Match）**：更具體的規則放上面，後面的行被忽略。
3. **結尾隱含拒絕（Implicit `deny any`）**：沒命中任何 ACE 一律丟棄；只有 deny 沒寫 `permit any`（Standard）或 `permit ip any any`（Extended）會把所有其他流量全擋掉！
4. **每介面、每方向、每協定最多一份 ACL**：同介面同方向再套第二份會**取代**舊的。
   - **補充**：介面 **outbound** ACL 不過濾路由器本機自己產生的封包；**inbound** ACL 會過濾進入該介面且目的地為路由器本身的封包（如 OSPF Hello）。介面套用「不存在的 ACL」會 **fail open（不過濾）**。

## 2. Standard vs. Extended ACL 速查

| 項目 | Standard ACL | Extended ACL |
|---|---|---|
| **編號範圍** | **`1–99`**、**`1300–1999`** | **`100–199`**、**`2000–2699`** |
| **命名語法** | `ip access-list standard <NAME>` | `ip access-list extended <NAME>` |
| **比對條件** | **只看來源 IP** | 協定、來源/目的 IP、來源/目的 L4 port、TCP flags（如 `established`） |
| **放置原則** | **靠近目的地（Closest to destination）** | **靠近來源（Closest to source）** |
| **全放行寫法** | `permit any` | `permit ip any any` |
| **單一主機寫法** | `host x.x.x.x`、`x.x.x.x 0.0.0.0` 或省略遮罩 `x.x.x.x` | 必須寫 `host x.x.x.x` 或 `x.x.x.x 0.0.0.0`（不可省略） |

## 3. Wildcard Mask 速算

- **`0` = 必須相符（match）**、**`1` = 忽略不管（don't care）**。
- 連續遮罩公式：**`wildcard = 255.255.255.255 − subnet mask`**（該位元組 = `區塊大小 − 1`）。
- 常見速記：`/24` = `0.0.0.255`、`/25` = `0.0.0.127`、`/26` = `0.0.0.63`、`/27` = `0.0.0.31`、`/28` = `0.0.0.15`、`/29` = `0.0.0.7`、`/30` = `0.0.0.3`、`/23` = `0.0.1.255`、`/22` = `0.0.3.255`、`/21` = `0.0.7.255`。
- 簡寫：`host x.x.x.x` = `x.x.x.x 0.0.0.0`；`any` = `0.0.0.0 255.255.255.255`。
- **陷阱 1（不對齊起點）**：`10.10.5.0 0.0.3.255` 會先把「不管的 bit」歸零，實際涵蓋 `10.10.4.0 – 10.10.7.255`。
- **陷阱 2（誤用子網遮罩）**：IOS 不報錯！`192.168.1.0 255.255.255.0` 代表忽略前 24 bit、只強制最後一組為 `.0`。
- **非連續 wildcard**：`192.168.1.0 0.0.0.254` 只匹配偶數主機；`192.168.1.1 0.0.0.254` 只匹配奇數主機。

## 4. Extended ACL 語法、協定號與埠運算子

```cisco
{permit|deny} <protocol> <src-ip> [src-port] <dst-ip> [dst-port] [established] [log]
```

- **常見 IP 協定號碼**：**1 = ICMP**、**6 = TCP**、**17 = UDP**、**88 = EIGRP**、**89 = OSPF**。
- **埠運算子（僅 TCP/UDP）**：`eq`（=）、`neq`（≠）、`gt`（>）、`lt`（<）、`range <start> <end>`。
- **位置陷阱**：port 接在來源 IP 後 = **來源 port**；接在目的 IP 後 = **目的 port**。
- **常見關鍵字**：`www` (80)、`telnet` (23)、`ftp` (21)、`smtp` (25)、`domain` (53)、`tftp` (69)（HTTPS 443 與 SSH 22 通常直接寫數字）。
- **`established`**：僅限 TCP，比對帶有 **ACK 或 RST** 旗標的封包（回程流量，屬無狀態過濾）。

## 5. 編輯、套用與驗證指令

```cisco
! 以命名子模式編輯既有編號 ACL（可單刪、可插行；避免 global 下 no access-list 刪整份！）
ip access-list extended 100
 no 20
 15 deny tcp 172.16.1.0 0.0.0.255 host 192.168.1.100 eq 53

! 重新編號（真實 Cisco IOS / IOS-XE 支援；Packet Tracer 是否支援未確認）
ip access-list resequence 100 10 10

! 套用至介面 vs VTY 線路（口訣：group 管過路、class 管登門）
interface GigabitEthernet0/1
 ip access-group 100 in
line vty 0 15
 access-class MGMT_ONLY in

! 驗證指令
show access-lists              ! 看序號與 (N matches) 命中計數（remark 是否顯示依 IOS 版本而異）
show ip interface g0/1         ! 看 Inbound / Outgoing access list 套用狀態
show running-config | section access-list  ! 看完整設定含 remark
```
