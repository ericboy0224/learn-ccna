---
id: ch13-c02
type: calc
xp: 30
topics: [json, data-types, interpretation]
---

## 任務

Switchy 從 controller 拿到一份設備盤點 JSON。Rooty：「不准用程式跑。用眼睛讀，回答我五個問題。」

English task: *Interpret the JSON inventory payload below without running a script. Extract the requested values, state their JSON data types (string, number, boolean, null, object, array), and describe the access path.*

## 拓樸（資料）

```json
{
  "site": "PacketCity-HQ",
  "devices": [
    {"hostname": "SW1", "role": "access", "up": true,  "vlans": [10, 20, 30], "mgmt": {"ip": "10.0.0.11", "ssh": true}},
    {"hostname": "SW2", "role": "access", "up": false, "vlans": [10, 20],     "mgmt": {"ip": "10.0.0.12", "ssh": false}},
    {"hostname": "R1",  "role": "core",   "up": true,  "vlans": [],           "mgmt": {"ip": "10.0.0.1",  "ssh": true}}
  ],
  "last_audit": null
}
```

**題目**
1. SW2 的管理 IP 是多少？（寫出取值路徑與答案）
2. R1 的 `vlans` 是什麼資料型態？裡面有幾個元素？
3. `up` 為 `true` 的設備有幾台？
4. SW1 的 `vlans` 有幾個元素？第三個元素是多少？
5. `last_audit` 是什麼型態？它代表什麼意思？

（陣列位置從 0 開始數）

## 驗收條件

- 5 題全對，且第 1 題要能寫出或口述完整路徑（`devices[1].mgmt.ip`：`devices` → 第 2 個元素 → `mgmt` → `ip`）。
- 正確指出每個值的 JSON **data type**（`string`、`number`、`boolean`、`null`、`object`、`array`）。

English check: *All five answers, data types, and the path `devices[1].mgmt.ip` are accurately identified.*

## 提示

- **L1**：先分辨每一層是 `{ }`（object）還是 `[ ]`（array）。
- **L2**：`devices` 是 array，裡面每個元素是 object；array 用位置取值，object 用 key 取值。
- **L3**：第 1 題 SW2 是 `devices` 的第 2 個元素（位置 1）；第 5 題想想 JSON 裡沒有引號的 `null`。

## AI-ONLY

**題目產生規則（calc 型）**：用同一份 JSON 結構換不同欄位／位置出題。每題選一種：(a) 取值路徑、(b) 判斷型態、(c) 計數滿足條件的元素、(d) array 長度或第 N 個元素、(e) null/boolean 辨識。

**已驗算的 5 組範例題（以 `python3 -I` 解析上面 JSON 驗證）**

| # | 問題 | 答案 |
|---|---|---|
| 1 | SW2 管理 IP | `"10.0.0.12"`（string），路徑 devices[1].mgmt.ip |
| 2 | R1 的 vlans | array，0 個元素（空陣列 `[]`） |
| 3 | `up` 為 true 的設備數 | 2（SW1、R1） |
| 4 | SW1 的 vlans | 3 個元素，第三個是 `30`（number） |
| 5 | last_audit | `null`，代表「刻意沒有值」（還沒做過 audit） |

額外可出：R1 的 `mgmt.ssh` = `true`（boolean）；`ssh` 為 false 的設備只有 SW2。

**常見錯誤**

- 把 array 位置從 1 開始數：devices[1] 才是第 2 台（SW2）。
- 把 `true` 當 string：沒有引號，是 boolean。
- 把 `vlans: []` 當 null：空陣列不是 null。
- 說 `devices` 是 object：它用 `[ ]`，是 array。
