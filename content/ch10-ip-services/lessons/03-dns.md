---
id: ch10-l03
title: 城市電話簿：DNS 如何把名字變成 IP
days: [38]
videos: [4C6eeQes4cs, 7D_FapNrRUM]
exam: [4.3]
xp: 10
---

# 城市電話簿：DNS

## 故事鉤子

叮！時間對準了，下一張工單更荒謬：櫃台小姐說「`ping files` 打不通，但我明明記得它叫 files！」Rooty 瞇眼：「電腦只認地址，不認名字。誰來把名字翻成地址？」

## 比喻

叮！**DNS（Domain Name System，網域名稱系統）** 就是城市的電話簿：你只記得「小美髮廊」（名字），翻電話簿才查得到號碼（IP）。

- 手機通訊錄裡你自己存的人 = 本機 **hosts 檔**（不是 DNS，是 DNS 發明前的土法）。
- 剛查過的號碼，順手抄在便利貼上 = **DNS cache**，下次不用再翻書。
- 路由器通常**只是郵差**，替你把「查電話簿」的信件原封不動送出去。

比喻在此為止：真實的 DNS 不是一本電話簿，而是分散在全球、分層的許多 server；cache 的記錄也會過期（`show hosts` 裡 `temp` 的記錄過期後要重新查），不像便利貼會一直留著。

## 正式說明

### 核心觀念

- DNS 把**名字解析（resolve）成 IP 位址**。Client 送 **DNS query** 給 DNS server，server 回 **response**。
- Client 的 DNS server 位址可以手動設定，也可以由 **DHCP**（下一課會教）自動給。
- 預設用 **UDP port 53**；依經典 **RFC 1035**（也是 CCNA 考試基準），傳統 DNS 回應超過 **512 bytes** 時會改用 **TCP port 53**（此外 DNS 區域傳輸 zone transfer 亦用 TCP 53；現代網路則常搭配 EDNS0／RFC 6891 讓 UDP 承載更大封包）。
- 記錄類型（只需知道這三個）：

| 記錄 | 意思 |
|---|---|
| **A** | 名字 → **IPv4** 位址 |
| **AAAA**（念 quad-A） | 名字 → **IPv6** 位址 |
| **CNAME** | 名字 → **另一個名字**（別名） |

- 有查過的結果會存在本機 **DNS cache**。

### 路由器在 DNS 裡扮演什麼？

這是考試最愛挖的洞：

1. **一般情況下路由器什麼 DNS 都不用設**，只是轉發封包。PC 直接用 `8.8.8.8` 之類的外部 DNS，路由器只要有路由就行。
2. 路由器可以當 **DNS client**：`ping` 等指令可以直接打名字。
3. 路由器也可以當 **DNS server**（罕見，真實網路多半用 Windows/Linux server）。
4. 可以**同時**是 client 與 server：自己表裡有的直接回答，沒有的就向 `ip name-server` 指定的上游查（此時扮演 client）。

### 設定指令

| 指令 | 用途 |
|---|---|
| `ip dns server` | 讓路由器**回答**別人的 DNS 查詢（當 server） |
| `ip host <名字> <IP>` | 手動建一筆**永久**記錄（host table） |
| `ip name-server <IP> [IP...]` | 指定**我要去問誰**（當 client、或 server 的上游） |
| `ip domain lookup` | 啟用「把名字翻成 IP」；**預設已開**（舊寫法 `ip domain-lookup` 也能用） |
| `ip domain name <網域>` | 設預設網域名稱，沒有網域的名字會自動補上（例如 `ping PC1` 變成 `PC1.<網域>`；之後 SSH 也要用） |
| `no ip domain lookup` | 關掉名字解析（打錯指令不再卡在等 DNS 那幾十秒） |

Windows 常用指令（「驗證用戶端 IP 參數」也是考綱內容）：

| 指令 | 作用 |
|---|---|
| `ipconfig /all` | 看 IP、mask、gateway、**DNS server** |
| `nslookup youtube.com` | 問 DNS server 這個名字的 IP |
| `ipconfig /displaydns` | 看 DNS cache |
| `ipconfig /flushdns` | 清 DNS cache |

## 指令與輸出

```
R1(config)#ip dns server
R1(config)#ip host R1 192.168.0.254
R1(config)#ip host PC1 192.168.0.1
R1(config)#ip host PC2 192.168.0.2
R1(config)#ip name-server 198.51.100.53
R1(config)#ip domain name lab.example
R1(config)#ip domain lookup
```

```
R1#show hosts
Default domain is lab.example
Name/address lookup uses domain service
Name servers are 198.51.100.53

Codes: UN - unknown, EX - expired, OK - OK, ?? - revalidate
       temp - temporary, perm - permanent
       NA - Not Applicable None - Not defined

Host                      Port  Flags      Age Type   Address(es)
R1                        None  (perm, OK)  0   IP      192.168.0.254
PC1                       None  (perm, OK)  0   IP      192.168.0.1
PC2                       None  (perm, OK)  0   IP      192.168.0.2
```

從 Switch（有設 `ip name-server` 指向 R1）用名字 ping：

```
SW1#ping R1
Translating "R1"...domain server (192.168.0.254) [OK]

Type escape sequence to abort.
Sending 5, 100-byte ICMP Echos to 192.168.0.254, timeout is 2 seconds:
!!!!!
Success rate is 100 percent (5/5), round-trip min/avg/max = 1/2/4 ms
```

沒設 DNS 時：

```
SW1#ping R9
Translating "R9"...domain server (255.255.255.255)
% Unrecognized host or address or protocol not running.
```

從外部 DNS 學到的記錄（旗標為 `temp`）會在 `show hosts` 中以暫時記錄出現，手動 `ip host` 的則是 `perm`。

## 考試會怎麼考

1. **路由器需要設 DNS 嗎？** PC 用外部 DNS 時，路由器**不需要任何 DNS 設定**，只轉發。
2. **誰是誰**：`ip dns server` = 當 server；`ip name-server` = 指定上游/要問的 server；`ip host` = 手動記錄。**陷阱：只下 `ip name-server` 並不會讓路由器回答別人的查詢。**
3. **記錄類型**：A = IPv4、AAAA（不是 AAA）= IPv6。
4. **Port**：UDP/TCP 53；一般查詢走 UDP，超過 512 bytes 走 TCP。
5. **TCP 還是 UDP？** 瀏覽器第一次開 `www.example.com`（沒有 hosts 檔、cache 也沒有）：先對 DNS server 發 UDP 53 查詢，再與 web server 建立 TCP（HTTP 用 TCP 80）連線；**不會**與 DNS server 或 default gateway 建 TCP 連線，gateway 只轉發。
6. **驗證**：IOS 用 `show hosts`；Windows 看 server 用 `ipconfig /all` 或 `nslookup`，`ipconfig /displaydns` 只看 cache。

## Exam Keywords

| English term | 中文 | 一句英文定義（考試措辭）|
|---|---|---|
| DNS（Domain Name System） | 網域名稱系統 | Resolves human-readable names to IP addresses using port 53. |
| A record | A 記錄 | Maps a hostname to an IPv4 address. |
| AAAA record | AAAA（quad-A）記錄 | Maps a hostname to an IPv6 address. |
| CNAME record | 別名記錄 | Maps a name to another (canonical) name. |
| DNS cache | DNS 快取 | A local store of recent DNS responses so the client does not query the server every time. |
| hosts file | hosts 檔 | A local text file of name-to-IP mappings; an alternative to DNS, not part of DNS. |
| `ip dns server` | 啟用 DNS server 功能 | Enables the router to answer DNS queries from clients. |
| `ip name-server` | 指定 DNS server | Specifies the DNS server the router itself queries (client role). |
| `ip host` | 手動主機記錄 | Creates a static name-to-IP entry in the router's host table. |
| `show hosts` | 查看主機表 | Displays configured and DNS-learned name-to-address mappings on a Cisco router. |

## 記憶口訣

- **「Host 寫死、Name-server 外問、DNS server 回答」**。
- A 四（IPv4）、AAAA 六（IPv6）：**「A 是 4，四個 A 是 6」**（IPv6 位址長度是 IPv4 的四倍：32 bit 對 128 bit）。

## Check-in

**Q1.** PC1 is configured to use `8.8.8.8` as its DNS server, and Router R1 routes traffic between PC1 and the Internet. Which DNS configuration command is required on R1 so PC1 can resolve domain names?
- A. `ip dns server`
- B. `ip name-server 8.8.8.8`
- C. `ip domain lookup`
- D. No DNS configuration is required on R1

**Q2.** Which Cisco IOS command displays both static host entries and dynamically cached DNS entries on a router?
- A. `show dns`
- B. `show hosts`
- C. `show ip dns`
- D. `ipconfig /displaydns`

**Q3.** Which DNS record type maps a hostname to an IPv6 address?
- A. A
- B. AAAA
- C. CNAME
- D. PTR

<!-- AI-ONLY -->
**Q1 答案：D。**
中文大意：PC1 將 DNS server 設為 `8.8.8.8`，R1 負責路由，R1 需要下什麼 DNS 指令才能讓 PC1 解析網域名稱？
不需要任何 DNS 指令！R1 只要有到 `8.8.8.8` 的路由，就能把 UDP 53 封包原封不動轉發出去。

**Q2 答案：B。**
中文大意：哪個 Cisco IOS 指令可同時查看路由器上的靜態主機對應與動態 DNS 快取？
`show hosts`（靜態標 `perm`，動態學到標 `temp`）。A、C 不存在；D 是 Windows PC 的指令。

**Q3 答案：B。**
中文大意：哪種 DNS 記錄類型把主機名稱對應到 IPv6 位址？
`AAAA`（quad-A）記錄對應 IPv6；A 記錄對應 IPv4；CNAME 是別名；PTR 是反解（IP 查名稱）。

**答錯引導：** Q1 若選 B（`ip name-server`），問玩家「是 R1 自己要查名字，還是 PC1 要查名字？」引導他理解路由器只是轉發封包的郵差。
<!-- /AI-ONLY -->

## 來源

- RFC 1035 — Domain Names - Implementation and Specification：https://datatracker.ietf.org/doc/html/rfc1035
- RFC 6891 — Extension Mechanisms for DNS (EDNS(0))：https://datatracker.ietf.org/doc/html/rfc6891
- Cisco IOS IP Addressing Services Configuration Guide — Configuring DNS：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/ipaddr_dns/configuration/15-mt/dns-15-mt-book/dns-config-dns.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 4.3）：https://learningnetwork.cisco.com/s/ccna-exam-topics
