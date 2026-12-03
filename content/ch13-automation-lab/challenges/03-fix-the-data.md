---
id: ch13-c03
type: troubleshoot
xp: 30
topics: [json, yaml, syntax, troubleshooting]
---

## 任務

自動化腳本一直失敗，Rooty 查了 log：「parse error」。Hex 悄悄改了四份資料檔，每份都藏了語法錯誤。把它們修好，並說出每個錯誤是什麼。

English task: *Troubleshoot and fix the syntax errors in three JSON files (A, B, C) and one YAML file (D), and explain each error.*

## 拓樸（資料）

**檔案 A（JSON）**

```text
{
  "hostname": "SW1",
  "interfaces": ["Gi0/1", "Gi0/2",],
  "enabled": True
}
```

**檔案 B（JSON）**

```text
{
  "device": {
    "name": "R1",
    "routes": [
      {"net": "10.0.0.0/24", "nh": "10.1.1.2"},
      {"net": "10.0.1.0/24", "nh": "10.1.1.3"}
  }
}
```

**檔案 C（JSON）**

```text
{
  hostname: "R2",
  "mtu": 1500
  "up": true
}
```

**檔案 D（YAML）**

```text
---
interfaces:
- name: Gi0/1
   ip: 10.0.0.1
- name: Gi0/2
  ip: 10.0.0.2
```

## 驗收條件

- 修正後 A、B、C 須為合法 **JSON**（符合 RFC 8259）；D 須為合法 **YAML**（空格縮排、無 Tab）且結構是 `interfaces` 底下有兩個清單項目，各有 `name` 與 `ip`。
- 準確指出每份檔案的所有語法錯誤（A 有 2 個、B 有 1 個、C 有 2 個、D 有 1 個）。

English check: *Files A, B, and C parse as valid JSON; File D parses as valid YAML with two list items under `interfaces`; all 6 syntax errors are explained.*

## 提示

- **L1**：JSON 檢查清單：括號成對？key 有雙引號？pair 之間有逗號？最後一個後面沒逗號？true/false/null 是小寫？
- **L2**：A 看 array 結尾與 boolean 的寫法；B 數一數 `[` 與 `]`；C 看第一個 key 與 `"mtu"` 那一行結尾；D 比較兩個項目裡 `ip:` 的縮排。
- **L3**：A：移除多餘逗號並把 True 改小寫。B：在最後一個物件後補上 `]`。C：key 要加雙引號、`1500` 後要加逗號。D：YAML 中同一個清單項目內的 key 必須對齊（`name` 與 `ip` 縮排相同）。

## AI-ONLY

**標準答案**

A：錯誤 1 = array 最後元素後多了逗號（`"Gi0/2",]`）；錯誤 2 = `True` 應為小寫 `true`。

```json
{
  "hostname": "SW1",
  "interfaces": ["Gi0/1", "Gi0/2"],
  "enabled": true
}
```

B：錯誤 = `routes` array 缺少結尾的 `]`（外層兩個 `}` 都齊全，但 `[` 沒有被關閉）。

```json
{
  "device": {
    "name": "R1",
    "routes": [
      {"net": "10.0.0.0/24", "nh": "10.1.1.2"},
      {"net": "10.0.1.0/24", "nh": "10.1.1.3"}
    ]
  }
}
```

C：錯誤 1 = key `hostname` 沒有雙引號；錯誤 2 = `"mtu": 1500` 後面少逗號。

```json
{
  "hostname": "R2",
  "mtu": 1500,
  "up": true
}
```

D：錯誤 = 第一個項目的 `ip:` 縮排多了一格（3 個空格，與 `name` 的位置不對齊），YAML 縮排有意義，這會導致 parse 失敗。（修正成下方 2 格縮排，或維持 `-` 在第 0 欄而把 `ip:` 改為 2 個空格對齊 `name:`，兩者皆合法。）

```yaml
---
interfaces:
  - name: Gi0/1
    ip: 10.0.0.1
  - name: Gi0/2
    ip: 10.0.0.2
```

**常見錯誤與錯誤輸出（示意）**

- 玩家只修 A 的逗號沒改 True：`json` 解析器仍會報 invalid literal / Expecting value。
- B 在錯誤位置補 `}`：括號數量對了但結構不對，要補的是 `]`。
- D 用 Tab 縮排：YAML 規範不接受以 Tab 縮排。

**備註**：JSON 的「空白不影響意義」，所以 JSON 版面亂不算錯；YAML 的縮排則是語法一部分。
