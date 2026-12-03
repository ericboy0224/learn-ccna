---
id: ch10-l08
title: SSH：遠端遙控設備的加密隧道
days: [42]
videos: [AvgYqI2qSD4, QnHq7iCOtTc]
exam: [4.8, 5.3]
xp: 10
---

# SSH：遠端遙控設備的加密隧道

╔═ 第 10 章 · IP 服務中心 ═╗

## 故事鉤子

Syslog 把日記寄到了總部，可是 Rooty 皺著眉：「日記有了，現在換設定。分公司的交換器在三十公里外，你要開車拿 console 線去？」他丟給你一張便條：「用遠端連進去。但記住，走明碼的遠端連線，等於在大馬路上喊出你的密碼。」

## 比喻

叮！Switchy 說：**Telnet** 像在擴音器裡報密碼，路過的人（任何抓封包的人）都聽得見。**SSH（Secure Shell，安全外殼）** 像把你的話裝進**防彈運鈔車**，路上被攔下也只看到亂碼。兩者都是「遠端遙控設備 CLI」的方法，差別只在有沒有加密。

比喻在此為止：運鈔車只保護「路上」的內容；SSH 還是要通過帳號密碼驗證，設備本身若被攻破或密碼太弱，加密也救不了。

## 正式說明

| | Telnet | SSH |
|---|---|---|
| 全名 | Teletype Network | Secure Shell |
| 年代 | 1969 | 1995（v2 在 2006） |
| 加密 | **無**（明碼，Wireshark 可看到密碼） | 有（加密＋驗證） |
| 埠號 | **TCP 23** | **TCP 22** |

- 被連的設備（例如 SW1）是 **server**；發起連線的 PC 是 **client**。
- **SSH version 2** 比 v1 安全，能用就用 v2。裝置同時支援 v1 與 v2 時顯示 **1.99**，它不是真正的版本，只代表「兩個都支援」。
- IOS 映像檔名含 **K9** 才支援加密功能（SSH）；**NPE / NP**（no payload encryption）映像不支援。

### 先講旁支：console 與 Layer 2 交換器管理 IP

1. **console line 預設不用密碼**，拿線插上去就能進。加密碼：`line console 0` → `password ...` → `login`（只有 password 沒有 `login` 不會生效）。
2. 想改成要輸入帳號密碼：`login local`（要用設備上設好的 `username`）。
3. `exec-timeout 分 秒`：閒置多久自動登出。
4. **Layer 2 交換器不路由，但可以有管理 IP**：設在 **SVI（Switch Virtual Interface，交換器虛擬介面）** 上，記得 `no shutdown`，並用 `ip default-gateway` 指定預設閘道（L2 交換器沒有路由表，所以不是用 `ip route`）。

### 設定 SSH 的流程（順序就是考點）

1. 設非預設的 **hostname**（不能是 `Router` / `Switch`）。
2. 設 **`ip domain-name`**（hostname + domain name = FQDN，Fully Qualified Domain Name，RSA 金鑰用它命名）。
3. **`crypto key generate rsa`** 產生金鑰（舊版 IOS 啟用 SSH v2 的最低門檻為 **768 bits**；實務與現代安全基準強烈建議至少 **2048 bits**）。
4. 設 `enable secret` 與本機帳號 `username ... secret ...`。
5. （建議）`ip ssh version 2`。
6. 設 VTY 線路（Virtual Teletype，虛擬終端線；常見交換器與較新 IOS/IOS-XE 有 16 條 `0 15`，部分較舊路由器僅有 5 條 `0 4`，實作時可用 `line vty 0 ?` 確認）：`login local`、`transport input ssh`、可加 `exec-timeout`。
7. （選用）用 ACL + `access-class` 限制誰能連 VTY。

沒設 `enable secret` 的話，Telnet/SSH 連進來後進不了 privileged EXEC（`enable` 會被拒），所以遠端管理前一定要設。

注意：SSH **一定要 `login local`**（或外部驗證伺服器），單純 `login` + 密碼不行，因為 SSH 需要使用者名稱。

`transport input` 可選：`ssh`、`telnet`、`telnet ssh`、`all`、`none`。最佳實務是只留 `ssh`。

## 指令與輸出

L2 交換器 SW1 的管理介面：

```
SW1(config)# interface vlan 99
SW1(config-if)# ip address 192.168.99.11 255.255.255.0
SW1(config-if)# no shutdown
SW1(config-if)# exit
SW1(config)# ip default-gateway 192.168.99.1
```

設 SSH：

```
SW1(config)# hostname SW1
SW1(config)# ip domain-name ccna.example
SW1(config)# crypto key generate rsa
The name for the keys will be: SW1.ccna.example
Choose the size of the key modulus in the range of 360 to 4096 for your
  General Purpose Keys. Choosing a key modulus greater than 512 may take
  a few minutes.

How many bits in the modulus [512]: 2048
% Generating 2048 bit RSA keys, keys will be non-exportable...
[OK] (elapsed time was 3 seconds)

*Mar  1 00:03:12.445: %SSH-5-ENABLED: SSH 1.99 has been enabled
SW1(config)# enable secret ccna
SW1(config)# username jeremy secret ccnp
SW1(config)# ip ssh version 2
SW1(config)# line vty 0 15
SW1(config-line)# login local
SW1(config-line)# transport input ssh
SW1(config-line)# exec-timeout 5 0
SW1(config-line)# end
```

限制只有 192.168.1.1 能 SSH 進來（ACL 掛在 VTY 用 `access-class`）：

```
SW1(config)# access-list 1 permit host 192.168.1.1
SW1(config)# line vty 0 15
SW1(config-line)# access-class 1 in
```

其他 PC 仍然可以 ping 到 SW1，只是 SSH 會被拒絕（`Connection refused by remote host`）。

少一步的下場：

```
Router(config)# crypto key generate rsa
% Please define a hostname other than Router.

R1(config)# crypto key generate rsa
% Please define a domain-name first.
```

驗證與連線（`show ip ssh` 看 SSH 設定與版本；`show ssh` 看目前的 SSH 連線；`ip ssh time-out <秒>` 可調整驗證逾時，預設 120 秒）：

```
SW1# show ip ssh
SSH Enabled - version 2.0
Authentication timeout: 120 secs; Authentication retries: 3
...
SW1# show version | include System image
System image file is "flash:c2960-lanbasek9-mz.150-2.SE11.bin"
```

從路由器或 PC 連線：

```
R1# ssh -l jeremy 192.168.99.11
Password:
SW1> enable
```

（映像檔名裡的 `k9` 就是支援加密的記號。）

## 考試會怎麼考

1. **`crypto key generate rsa` 被拒絕的原因（選兩個）**：沒設 hostname（或還是預設 Router）、沒設 domain name。
2. **Telnet TCP 23、SSH TCP 22**，一定要背。
3. **同時允許 Telnet 與 SSH**：`transport input telnet ssh` 或 `transport input all`。`none` 是都不准。
4. **只讓某台主機 SSH 進來**：ACL 要用 `line vty 0 15` 下的 `access-class`；`ip access-group` 是套在介面上，別搞混。
5. **SSH 的真假題**：SSH v2 要至少 768 bits；K9 映像支援 SSH；NP 映像不支援；1.99 不是真的版本；SSH 不是明碼。
6. **角色題**：PC 連進交換器，交換器是 SSH **server**。
7. 陷阱：L2 交換器要能被別的網段連到，必須有 SVI IP **和** `ip default-gateway`。

## Exam Keywords

| English term | 中文 | 一句英文定義（考試措辭）|
|---|---|---|
| SSH（Secure Shell） | 安全外殼 | Provides encrypted remote CLI access to a device over TCP port 22. |
| Telnet | 遠端終端協定 | Provides remote CLI access over TCP port 23 and sends all data, including passwords, in plain text. |
| VTY lines | 虛擬終端線 | Virtual lines (0 to 15) used for incoming Telnet and SSH connections. |
| SVI（Switch Virtual Interface） | 交換器虛擬介面 | A virtual interface that gives a Layer 2 switch a management IP address. |
| `ip default-gateway` | 交換器預設閘道 | Specifies the default gateway of a Layer 2 switch, which has no routing table. |
| FQDN（Fully Qualified Domain Name） | 完整網域名稱 | The hostname plus the domain name; it is used to name the RSA key pair. |
| `crypto key generate rsa` | 產生 RSA 金鑰 | Generates the RSA key pair that enables SSH; it requires a non-default hostname and a domain name. |
| `transport input ssh` | 只允許 SSH | Restricts incoming VTY connections to SSH only. |
| `login local` | 本機帳號登入 | Requires users to authenticate with a locally configured username and password; required for SSH. |
| `access-class` | 線路存取控制 | Applies an ACL to the VTY lines, unlike `ip access-group`, which applies to an interface. |

## 記憶口訣

- **Telnet 23、SSH 22**：Telnet 是 1969 年的老前輩（23 較大），SSH 是 1995 年為了取代它而生的加密版（22 小一號）。
- SSH 四步：**主機名 → 網域 → 金鑰 → VTY**（Host、Domain、Key、VTY）。

## Check-in

**Q1.** On a newly booted Cisco router, entering `crypto key generate rsa` returns `% Please define a hostname other than Router.` After setting the hostname, running the command again returns `% Please define a domain-name first.` Which command resolves this error?
- A. `ip ssh version 2`
- B. `ip domain-name ccna.example`
- C. `ip name-server 8.8.8.8`
- D. `hostname R1.ccna.example`

**Q2.** Which VTY line command restricts remote CLI access strictly to SSH, and what TCP ports are used by SSH and Telnet respectively?
- A. `transport input ssh`; SSH TCP 22, Telnet TCP 23
- B. `transport input ssh`; SSH TCP 23, Telnet TCP 22
- C. `transport output ssh`; SSH TCP 22, Telnet TCP 23
- D. `login ssh`; SSH TCP 22, Telnet TCP 23

**Q3.** An administrator configures an IP address and `no shutdown` on `interface vlan 99` of Layer 2 switch SW1, but hosts on a different subnet still cannot SSH to SW1. Which command must be added on SW1?
- A. `ip route 0.0.0.0 0.0.0.0 192.168.99.1`
- B. `ip default-gateway 192.168.99.1`
- C. `ip routing`
- D. `ip helper-address 192.168.99.1`

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：新路由器下 `crypto key generate rsa` 先要求改 hostname，改完又提示需先定義 domain-name，要補哪個指令？
RSA 金鑰會以 FQDN（`hostname.domain-name`）命名，因此必須先下 `ip domain-name <name>`（新版也接受 `ip domain name`）。

**Q2 答案：A。**
中文大意：哪個 VTY 指令限制只接受 SSH 連入？SSH 與 Telnet 各用什麼 TCP port？
`transport input ssh` 控制連入協定；SSH 用 **TCP 22**，Telnet 用 **TCP 23**。`transport output` 控制的是從設備往外連的協定。

**Q3 答案：B。**
中文大意：L2 交換器 SW1 設好 `interface vlan 99` 的 IP 與 `no shutdown`，但跨網段仍無法 SSH 連入，須補哪個指令？
L2 交換器沒有路由表，必須用 `ip default-gateway <路由器IP>` 指定預設閘道，才能把跨網段回程封包送回路由器。

**答錯引導：** Q3 若選 A，提醒玩家「SW1 是 Layer 2 交換器，預設沒有路由表，該用哪個專給 L2 交換器的閘道指令？」
<!-- /AI-ONLY -->

## 來源

- RFC 4251 / RFC 4253 — The Secure Shell (SSH) Protocol Architecture & Transport Layer Protocol：https://datatracker.ietf.org/doc/html/rfc4251
- Cisco IOS Security Configuration Guide — Configuring Secure Shell (SSH)：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/sec_usr_ssh/configuration/15-s/sec-usr-ssh-15-s-book/sec-secure-shell-v2.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 4.8, 5.3）：https://learningnetwork.cisco.com/s/ccna-exam-topics
