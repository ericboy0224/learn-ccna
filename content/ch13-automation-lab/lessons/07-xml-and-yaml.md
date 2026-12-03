---
id: ch13-l07
title: XML 與 YAML：JSON 的兩位表親
days: [60]
videos: [nohde2-QNJ4]
exam: [6.7]
xp: 10
---

## 故事鉤子

Switchy 抱著三份文件衝進來：「叮！我同時收到三份一模一樣的設備資料，長得卻完全不同！」你看了看：一份滿是大括號、一份像 HTML 的尖括號、一份只有縮排和橫線。Rooty 嘆氣：「那是 JSON、XML、YAML，同一個資料的三種穿搭。」

## 比喻

叮！同一個人：
- **JSON** 穿西裝，括號整齊、標點分明；
- **XML** 穿標籤服，每個資訊前後都貼名牌（`<name>…</name>`）；
- **YAML** 穿休閒服，全靠「站位（縮排）」說話，站錯位就出事。

> 比喻在此為止：三種格式描述的是同一份資料，只是寫法不同；它們都只是資料格式，不是通訊協定，也不提供加密。

## 正式說明

三者都是**資料序列化語言（data serialization language）**，目的相同：用標準格式讓應用程式交換資料。CCNA 考綱 6.7 只點名 JSON，XML、YAML 認得即可。

### 比較表

| | JSON | XML | YAML |
|---|---|---|---|
| 全名 | JavaScript Object Notation | eXtensible Markup Language | YAML Ain't Markup Language（遞迴縮寫，原為 Yet Another Markup Language） |
| 長相 | `{ }` `[ ]` `"key": value` | 類似 HTML（HyperText Markup Language）的**標籤（tag）**：`<key>value</key>` | 縮排 + `key: value`，常見以 `---` 標示文件開頭（單一文件可省略），`-` 表示清單項目 |
| **空白是否有意義** | **否** | **否**（標籤間的排版縮排不影響結構，但元素文字內容內的空白會被保留） | **是**（縮排是語法一部分，**不可用 Tab 縮排**） |
| 人類可讀性 | 不錯 | 相對較差，但不難讀 | 很好 |
| 常見用途 | **REST API**、RESTCONF | **REST API**、NETCONF；IOS-XE 部分版本可用 `show running-config \| format netconf-xml` 以 XML 檢視 YANG 模型化設定（支援度依版本與平台而異，以實機 `?` 為準；CCNA 不考此指令） | **Ansible** playbook |

標記語言（markup language）是用標籤描述文字格式的語言（例如 HTML）；XML 最初是標記語言，現在也被當成一般的資料序列化語言使用。

### 同一份資料的三種寫法

JSON：

```json
{
  "interface": "GigabitEthernet0/0",
  "ip_address": "10.0.0.1",
  "status": "up"
}
```

XML：

```xml
<entry>
  <interface>GigabitEthernet0/0</interface>
  <ip_address>10.0.0.1</ip_address>
  <status>up</status>
</entry>
```

YAML：

```yaml
---
interface: GigabitEthernet0/0
ip_address: 10.0.0.1
status: up
```

清單的寫法（YAML 用 `-`）：

```yaml
---
interfaces:
  - GigabitEthernet0/0
  - GigabitEthernet0/1
```

注意 YAML 清單項目前的縮排：`interfaces:` 底下比它多縮兩格，`-` 後面一個空格。

## 考試會怎麼考

1. **空白有意義的是誰？** YAML（JSON、XML 都不在乎）。
2. **認格式**：看到 `<key>value</key>` = XML（類似 HTML）；看到 `{ }` 與 `[ ]` = JSON；縮排 + `-` = YAML。
3. **Ansible 用 YAML**（playbook）；REST API 常用 JSON 或 XML。
4. 陷阱：YAML 的 `-` 代表「清單項目」，不是減號；依 YAML 1.2 規範，縮排**必須使用空格，禁止使用 Tab**。
5. 陷阱：YAML 名稱是「Ain't Markup Language」，強調它是資料序列化而不是標記語言；XML 本來才是 markup language。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| XML | 可延伸標記語言 | eXtensible Markup Language: uses HTML-like tags such as `<status>up</status>` and is often used by REST APIs. |
| YAML | YAML | YAML Ain't Markup Language: a very human-readable data serialization language used by Ansible. |
| significant whitespace | 空白有意義 | In YAML, indentation is part of the syntax; in JSON and XML, whitespace is insignificant. |
| markup language | 標記語言 | A language that uses tags to format text, for example HTML. |
| tag | 標籤 | The opening and closing markers, such as `<key>` and `</key>`, that surround a value in XML. |
| list item (hyphen) | 清單項目（連字號） | In YAML, a hyphen at the start of a line marks one item in a list. |
| document start marker (---) | 文件起始標記 | Three hyphens commonly used to mark the start of a YAML document (optional for a single-document file, required when separating multiple documents). |

## 記憶口訣

**「J 括號、X 標籤、Y 縮排」**。空白有意義的只有 **Y**。

## Check-in

**Q1.** In which data serialization format is whitespace (indentation) syntactically significant?
A. JSON　B. XML　C. YAML　D. All three require strict indentation

**Q2.** Which data format is represented by the snippet `<status>up</status>`?
A. JSON　B. XML　C. YAML　D. HCL

**Q3.** Which data serialization format is used to write Ansible playbooks?
A. XML　B. YAML　C. HTML　D. CSV

<!-- AI-ONLY -->
**Q1 答案：C。** 中文大意：哪一種資料序列化格式的空白（縮排）具有語法意義？YAML 的縮排決定資料層級，且規範禁止使用 Tab 縮排；JSON 與 XML 的結構排版縮排不影響語法。
**Q2 答案：B。** 中文大意：`<status>up</status>` 屬於哪種格式？使用成對開始／結束標籤（tag）的是 XML。
**Q3 答案：B。** 中文大意：Ansible playbook 使用哪種資料序列化格式撰寫？YAML。
<!-- /AI-ONLY -->

## 來源

- YAML 1.2 規範（縮排為語法一部分、禁止 Tab 縮排、`---` 文件起始標記）— https://yaml.org/spec/1.2.2/ （經 WebSearch 摘要確認，原文未直接開啟）
- Cisco IOS-XE `show running-config | format netconf-xml／restconf-json`（model-driven CLI）— 經 WebSearch 僅找到論壇與簡報層級的佐證，未找到單一官方頁面確認完整語法，故僅作背景提及（https://www.cisco.com/ ；不同 IOS／IOS-XE 版本對 `| format` 支援度不同，以實機 `?` 與平台文件為準）。
