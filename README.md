# CCNA Quest：封包城冒險

> 從「網路是什麼」到「可以去考 CCNA 200-301」，一場由 AI 主持的闖關遊戲。

## 怎麼玩

沒有 App，沒有網站。**提示檔就是遊戲，AI 就是遊戲引擎。**

```
你 ──說話──▶ AI 遊戲主持人 ──讀──▶ engine/（規則、劇情）
                  │                 content/（14 章教材）
                  └──存──▶ .player/progress.yaml（你的進度）
```

1. 用任何 AI 編輯器開啟本資料夾（Claude Code、Cursor、Windsurf、Cline、Copilot、Gemini CLI 都可以）。
2. 對 AI 說：「開始」或「let's play」。
3. 跟著 Switchy 和 Rooty 闖關：聽故事、做小測驗、模擬敲 Cisco 指令、打 Boss。

## 14 個關卡

| 章 | 區域 | 你會學到 | 狀態 |
|---|---|---|---|
| 01 | 新手村 | 網路設備、線材、TCP/IP 與 OSI、CLI | ✅ 開放 |
| 02 | 乙太街 | 乙太網路交換、IPv4、介面設定 | ✅ 開放 |
| 03 | 路由十字路口 | 路由原理、靜態路由、封包旅程 | ✅ 開放 |
| 04 | 子網道場 | Subnetting 與 VLSM | ✅ 開放 |
| 05 | VLAN 住宅區 | VLAN、Trunk、Router-on-a-stick、SVI、CDP/LLDP（附 DTP/VTP 背景知識） | ✅ 開放 |
| 06 | 迴圈迷宮 | STP、RSTP、EtherChannel | ✅ 開放 |
| 07 | 動態路由高速公路 | RIP、EIGRP、OSPF | ✅ 開放 |
| 08 | 備援與 IPv6 新城 | HSRP、TCP/UDP、IPv6 | ✅ 開放 |
| 09 | ACL 關卡 | Standard / Extended ACL | ✅ 開放 |
| 10 | IP 服務中心 | NTP、DNS、DHCP、SNMP、Syslog、SSH、FTP、NAT、QoS | ✅ 開放 |
| 11 | 駭客攻防戰 | 資安基礎、Port Security、DHCP Snooping、DAI | ✅ 開放 |
| 12 | 城際與雲端 | LAN/WAN 架構、虛擬化、雲端、無線 | ✅ 開放 |
| 13 | 自動化實驗室 | 網路自動化、AI、JSON/XML/YAML、REST API | ✅ 開放 |
| 14 | 最終 Boss | 全範圍模擬考 | ✅ 開放 |

## 目前進度與自動更新

目前開放 ch01（新手村）、ch02（乙太街）、ch03（路由十字路口）、ch04（子網道場）、ch05（VLAN 住宅區）、ch06（迴圈迷宮）、ch07（動態路由高速公路）、ch08（備援與IPv6新城）、ch09（ACL關卡）、ch10（IP服務中心）、ch11（駭客攻防戰）、ch12（城際與雲端）、ch13（自動化實驗室）、ch14（最終 Boss 與模擬考），其餘章節陸續製作中。每次你說「開始」，AI 會先讀取本 repo 線上的 `content/STATUS.md` 檢查有沒有新內容；有的話會提醒你 `git pull`。沒做好的章節，AI 會告訴你「敬請期待」。

## 你可以說的話

`開始` · `繼續` · `我的進度` · `測驗我` · `練 subnetting` · `複習弱點` · `提示` · `解釋一下 OSPF` · `模擬考` · `跳到第 7 章`

## 專案結構

```
AGENTS.md           AI 入口（唯一真相來源）
CLAUDE.md 等         各編輯器的薄包裝，都指向 AGENTS.md
engine/             規則、劇情、驗收方式、內容格式規格
content/            已開放章節 + STATUS.md（狀態與版本） + CHAPTER-MAP.md（章節對應影片）
.player/            你的進度（progress.yaml 不會進 git）
.sources/           編寫教材用的影片清單與腳本（逐字稿不進 git）
```

## 內容來源與授權

課程大綱依據 Jeremy's IT Lab「Free CCNA | CCNA 200-301 Complete Course」播放清單。教材為改寫與再創作，非逐字稿轉載；想看原影片請到該頻道支持作者。CCNA 是 Cisco 的商標，本專案與 Cisco 無關。

## 貢獻

新增或修改章節請先讀 `engine/content-spec.md`。所有題目答案放在 `AI-ONLY` 區塊，計算題必須驗算。
