---
id: ch13-l06
title: 資料序列化與 JSON：學會讀機器的語言
days: [60]
videos: [nohde2-QNJ4]
exam: [6.7]
xp: 10
---

## 故事鉤子

Controller 傳回來一大坨文字，滿滿都是大括號、冒號和引號。Hex 在遠端留言：「看得懂這個，你才配碰自動化。」Rooty 把螢幕轉向你：「考綱 6.7 白紙黑字寫著：你要會**解讀 JSON**（JavaScript Object Notation）。這一課，我們來把它拆開。」

## 比喻

叮！**資料序列化（data serialization）** 像「出國前把行李打包成標準尺寸的箱子」。你的程式（Python）和對方的程式（Java）各自用不同的方式把資料放在腦袋（記憶體）裡，直接交換雙方都看不懂；大家約好都裝進「JSON 標準箱」，到了對方那邊再拆回自己習慣的格式。

> 比喻在此為止：序列化只是把記憶體裡的變數轉成可儲存、可傳輸的文字，不是壓縮也不是加密；JSON 是明文，任何人都看得懂。

## 正式說明

### 為什麼需要資料序列化

把資料轉成**標準格式**，讓它能被存成檔案或在網路上傳輸，之後再由（可能是不同語言寫的）另一個程式還原。這裡的資料指「變數（variable）」：像是容器，裡面裝著值。

```
變數（容器）       值
interface_name  →  "GigabitEthernet1/1"
status          →  "up"
ip_address      →  "192.168.1.1"
netmask         →  "255.255.255.0"
```

### JSON 是什麼

- **JSON** = **J**ava**S**cript **O**bject **N**otation，開放標準的資料交換格式，標準文件為 **RFC 8259**。
- 用**人類可讀**的文字表示資料物件，源自 JavaScript，但與語言無關。
- **REST（Representational State Transfer）API 經常使用 JSON**，所以 CCNA 要你會讀。
- **空白（whitespace）與換行不影響意義**，縮排只是給人看的。

### 六種資料型態

| 類別 | 型態 | 寫法 | 範例 |
|---|---|---|---|
| 基本型 | **字串（string）** | 用**雙引號**包起來 | `"GigabitEthernet1/1"`、`"5"`、`"true"` |
| 基本型 | **數字（number）** | 不加引號的數字 | `5`、`1000` |
| 基本型 | **布林（boolean）** | `true` / `false`，**全小寫、不加引號** | `true` |
| 基本型 | **空值（null）** | `null`，小寫、不加引號，代表「刻意沒有值」 | `null` |
| 結構型 | **物件（object，又稱 dictionary）** | 大括號 `{ }`，裡面是**無順序**的鍵值對（key-value pair） | `{"a": 1}` |
| 結構型 | **陣列（array）** | 方括號 `[ ]`，**有順序**的值清單，值之間用逗號分隔，型態可混合 | `["Gi1/1", 5]` |

規則（依 RFC 8259）：
- **key 一定是 string**（必須用**雙引號 `"`**，不可用單引號 `'`）；value 可以是任何合法 JSON 型態（含 object、array）。
- key 與 value 之間用 **冒號 `:`**；多組 pair 之間用 **逗號 `,`**，**最後一組後面不能有逗號（不可 trailing comma）**。
- 括號必須成對：每個 `{` 要有 `}`，每個 `[` 要有 `]`。
- 數字支援正負十進位數、小數與科學記號，**不支援八進位或十六進位**；JSON 標準編碼為 UTF-8。

### 範例一：簡單 object

```json
{
  "interface": "GigabitEthernet1/1",
  "is_up": true,
  "ip": "192.168.1.1",
  "mask": "255.255.255.0",
  "speed_mbps": 1000
}
```

這是**一個 object，5 組 key-value**：`is_up` 是 boolean，`speed_mbps` 是 number，其餘是 string。

### 範例二：巢狀（nested）object 與 array

```json
{
  "device": {
    "name": "R1",
    "vendor": "Cisco",
    "model": "1101"
  },
  "interfaces": ["GigabitEthernet1/1", "GigabitEthernet1/2", "GigabitEthernet1/3"],
  "misc": ["Hi", 5],
  "note": null
}
```

- `device` 的 value 是一個 object（物件裡有物件 = nested object），要取出 R1 的名稱，路徑是 `device` → `name`。
- `interfaces` 是 array，有 3 個 string；`misc` 是 array，含一個 string 與一個 number。
- `note` 的 value 是 null。

### 讀取路徑口訣

「從外往內剝洋蔥」：先找 key，遇到 `{` 進 object、遇到 `[` 進 array，array 內用**位置**（index，通常從 0 開始數）。例如上面 `interfaces` 的第一個元素是 `"GigabitEthernet1/1"`。

## 考試會怎麼考

1. **判斷型態**：`"true"` 是 string，`true` 才是 boolean；`"5"` 是 string，`5` 才是 number；`"null"` 是 string。
2. **找語法錯誤**：
   - 最後一組 pair 後面多逗號
   - key 後面該用冒號卻用逗號
   - 兩個 array 元素間少逗號
   - 少了 `}` 或 `]`
   - 該有雙引號卻沒加（key 或 string value），或誤用**單引號 `'...'`**（JSON 只接受雙引號）
3. **判讀 value 是什麼型態**：用 `[ ]` 包的就是 array（就算裡面裝的是很多 object）；用 `{ }` 包的是 object。
4. **JSON 的 key 不是一種資料型態**（key 必須是 string）。
5. 陷阱：JSON 中空白不重要，所以「縮排不整齊」不構成錯誤；一整行擠在一起也合法。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| data serialization | 資料序列化 | Converting data into a standardized format so it can be stored or transmitted and later reconstructed by another application. |
| JSON | JSON | JavaScript Object Notation: an open-standard, human-readable data interchange format (RFC 8259) with four primitive types and two structured types. |
| key-value pair | 鍵值對 | A key, which must be a string, and its value, separated by a colon. |
| object (dictionary) | 物件（字典） | An unordered set of key-value pairs enclosed in curly brackets { }. |
| array | 陣列 | An ordered list of values enclosed in square brackets [ ] and separated by commas; the values can be of different types. |
| string | 字串 | A text value enclosed in double quotes, so "5" and "true" are strings. |
| boolean | 布林值 | The value true or false, written in lowercase without quotes. |
| null | 空值 | The intentional absence of a value, written as null in lowercase without quotes. |

## 記憶口訣

**「大括號是物件、中括號是陣列、雙引號是字串、true/false/null 不加引號」**；最後一個不加逗號。

## Check-in

**Q1.** Which two values are valid JSON booleans? (Choose two.)
A. `true`　B. `"true"`　C. `True`　D. `false`

**Q2.** Refer to the JSON snippet below. What is the value and data type of `vendor`?
```json
{"device": {"name": "R1", "vendor": "Cisco"}, "count": 2}
```
A. `"Cisco"` (string), accessed via `device` → `vendor`
B. `"R1"` (string), accessed via `device` → `vendor`
C. `2` (number), accessed via `count`
D. `Cisco` (boolean), accessed via `vendor`

**Q3.** Why is the following JSON snippet invalid?
```text
{ "interfaces": ["Gi1/1", "Gi1/2",], "up": true }
```
A. `true` must be enclosed in double quotes
B. There is a trailing comma after `"Gi1/2"` inside the array
C. Whitespace is forbidden inside JSON objects
D. Arrays cannot contain strings

<!-- AI-ONLY -->
**Q1 答案：A、D。** 中文大意：哪兩個是合法的 JSON 布林值？（選兩個）RFC 8259 規定布林值為小寫且無引號的 `true` 與 `false`。`"true"` 是 string；`True` 大小寫錯誤（那是 Python 語法，不是 JSON）。
**Q2 答案：A。** 中文大意：參考上述 JSON，`vendor` 的值與型態是什麼？路徑為 `device` → `vendor`，值為 `"Cisco"`（有雙引號，屬 string）。
**Q3 答案：B。** 中文大意：為何這段 JSON 不合法？陣列最後一個元素 `"Gi1/2"` 後面多了逗號（trailing comma），RFC 8259 禁止尾端逗號。A 錯（boolean 不加引號）；C 錯（JSON 空白不影響語法）；D 錯（陣列可含字串）。
<!-- /AI-ONLY -->

## 來源

- IETF RFC 8259：The JavaScript Object Notation (JSON) Data Interchange Format（六種型態、ordered array vs unordered object、UTF-8、禁止尾端逗號與單引號）— https://www.rfc-editor.org/rfc/rfc8259 （經 WebSearch 摘要確認，原文未直接開啟）
- CCNA 200-301 v1.1 考綱 6.7（Recognize components of JSON-encoded data）— https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）。
