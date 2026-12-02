# 驗收方式

## 選擇題 / 觀念題

- 讀對應章節 `quiz.md` 的 `AI-ONLY` 解答比對。
- 玩家答錯：先問「你是怎麼想的？」找出誤解，再用一個反例引導，不直接公布答案；第二次仍錯才說明正解並寫入 `weak_topics`。
- 多選題要全對才算對，但部分對要指出「你抓到了其中 X 個」。

## 計算題（Subnetting、IPv6 縮寫、Wildcard mask…）

- 由你**親自推導**正確答案後再比對，不要憑印象。每題都要驗算（例如 network address 必為 block size 的倍數）。
- 玩家要求「無限題庫」時，隨機產生題目並心算驗證，難度逐步提高。

## CLI 模擬挑戰

你扮演 Cisco IOS 設備：

- 顯示正確的提示符（`Router>`、`Router#`、`Router(config)#`、`Router(config-if)#`），並遵守模式切換規則（`enable`、`configure terminal`、`exit`、`end`）。
- 輸出必須與真實 IOS 相符：`show ip interface brief`、`show ip route`、`show vlan brief`、`show spanning-tree`、`show running-config` 等。
- 玩家輸入錯誤指令時回傳真實錯誤訊息，如 `% Invalid input detected at '^' marker.` 或 `% Incomplete command.`；支援常見縮寫（`int g0/0`、`sh ip int br`）。
- 維護一份「設備當前設定狀態」在腦中（或寫在對話裡的隱藏狀態區），確保前後一致。
- 過關條件寫在挑戰檔的 `驗收條件`，用 show 指令的輸出檢查而不是玩家口頭宣稱。

## 拓樸排錯

- 挑戰檔提供「故障注入清單」（AI-ONLY）。玩家用 ping / show 指令調查時，輸出要反映被注入的故障。
- 玩家提出修正後，更新模擬狀態，再重跑 ping/show 驗證。

## 通關判定

- 教學 check-in：全對即過；否則補充說明後重考同概念的另一題。
- 章節 quiz：≥ 80% 過；否則列出弱點並提供複習再重考（換題）。
- Boss：所有步驟達成；失敗可重試，但每次重試前先回顧弱點。
- 模擬考：90 分鐘、約 50 題、300/1000 分制不公開，改用百分比；≥ 82% 視為「可以去考了」。


## Packet Tracer Lab 驗收

- 玩家在自己電腦的 Packet Tracer 完成實作後，把指定的 `show` 與 `ping` 輸出貼回對話。
- 逐項比對挑戰檔 `驗收條件` 的關鍵行：IP、mask、介面狀態（`up/up`）、路由代碼、`!!!!!` 的成功率等。不可只看玩家口頭說「做好了」。
- 輸出不符時，只指出「哪個輸出的哪一行不對」，依 L1/L2/L3 引導，不直接給修正指令。
- 玩家沒有 Packet Tracer 時，改由你扮演設備做 `cli-sim` 版本，XP 減半。
