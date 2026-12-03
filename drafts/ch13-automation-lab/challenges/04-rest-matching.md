---
id: ch13-c04
type: matching
xp: 30
topics: [rest, crud, http-verbs, status-codes, uri]
---

## 任務

Hex 駭進了 API 日誌，把六筆請求和回應全部打散了。Rooty：「把請求還原：每筆要找出 CRUD 動作、HTTP verb，並替每個回應配上合理的狀態碼與類別。」

English task: *Map each of the six REST API operations to its CRUD action, HTTP verb, and expected HTTP status code class. Decompose the given URI into its components and explain the status code returned when authentication is missing.*

## 拓樸（資料）

六筆操作（口語描述）：

```
 1. 向 controller 查詢目前所有設備清單
 2. 在 controller 新增一台設備的紀錄
 3. 把某台設備的 hostname 整個覆寫成新值
 4. 只修改某台設備的 description 欄位（局部修改）
 5. 刪除一筆不要的設備紀錄
 6. 查詢一個根本不存在的設備 ID
```

可選狀態碼：`200 OK`、`201 Created`、`404 Not Found`、`500 Internal Server Error`、`401 Unauthorized`

另有 URI：`https://sdn.packet.city/api/v1/devices/42`

## 驗收條件

- 每筆操作填出正確的 **CRUD** 類別與對應 **HTTP verb**（`GET`、`POST`、`PUT`、`PATCH`、`DELETE`）。
- 為 1、2、6 號操作配上合理的 **HTTP status code** 與類別（`2xx` / `4xx`…）。
- 把 URI 拆成 **scheme / authority / path** 三段（若有 `?` 則為 query）。
- 回答：如果 client 完全沒帶驗證憑證，server 應回哪個狀態碼？這呼應 REST 的哪項特性（**stateless**）？

English check: *All six CRUD-to-HTTP-verb mappings, status codes, URI parts, `401 Unauthorized`, and the stateless explanation are correct.*

## 提示

- **L1**：CRUD 四個字母各對應一個 HTTP verb。
- **L2**：Update 有兩種 verb，一個偏「整份取代」，一個偏「局部修改」；狀態碼看第一位數字就知道類別。
- **L3**：POST 建立成功常回 201；GET 找不到資源回 404；沒有驗證資訊那題想想「需要先 authenticate」。

## AI-ONLY

| # | CRUD | Verb | 合理狀態碼 |
|---|---|---|---|
| 1 | Read | GET | 200 OK（2xx 成功） |
| 2 | Create | POST | 201 Created（2xx 成功；有些 API 也回 200） |
| 3 | Update | PUT（整份取代） | 200 OK |
| 4 | Update | PATCH（局部修改） | 200 OK |
| 5 | Delete | DELETE | 200 OK（亦有 API 回 204 No Content） |
| 6 | Read | GET | 404 Not Found（4xx client error） |

- URI 拆解：scheme = `https`；authority = `sdn.packet.city`；path = `/api/v1/devices/42`。
- 沒帶驗證資訊：**401 Unauthorized**（RFC 9110 定義為缺少有效驗證憑證，屬 4xx client error）。這呼應 **stateless**：server 不記得 client，每個請求都必須自帶驗證資訊。
- 500 是 server error（5xx），不是任何這 6 筆操作的預期結果，僅作干擾項。

**常見錯誤**

- 把 PUT 配成 Create：考試以 PUT/PATCH = Update 為主。
- 把 404 歸為 server error：404 是 4xx（client 請求的資源不存在）。
- 以為 REST 一次登入後永遠有效：REST 是 stateless，每個請求都要帶驗證。
