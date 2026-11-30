---
id: ch13-l09
title: 實戰：對 Catalyst Center 送出 REST 請求並讀回 JSON
days: [61]
videos: [Luei0p-2h10]
exam: [6.5, 6.7]
xp: 10
---

## 故事鉤子

Rooty 遞給你一個空白的 Postman 視窗：「別怕。你現在要對 controller 說兩句話：第一句，『我是誰，給我通行證』；第二句，『把你管的設備名單給我』。」

## 比喻

叮！像進大樓：先到櫃檯**換訪客證**（POST 取 token），之後每次進門都**把訪客證掛在脖子上**（`X-Auth-Token` header），警衛（server）就讓你查名冊（GET 設備清單）。

> 比喻在此為止：token 是 server 簽發的字串，會過期，外洩的話別人也能冒用；而且 REST 的重點是「server 不保留你的連線狀態，每個請求都要自己帶驗證資訊」，不是「警衛記得你的臉」。

## 正式說明

逐字稿的流程使用 **Cisco DevNet**（思科開發者計畫）的免費 always-on DNA Center 沙箱環境（sandbox）與 **Postman**（用來建構與送出 API 請求的平台）（DevNet 是 Cisco 的開發者計畫，有課程、labs、sandbox、文件；另有 DevNet 認證路線）。網址、帳密以 DevNet 教學頁當下為準。

### 第 1 次呼叫：取得驗證權杖（token）

- Method：**POST**（建立一個 token）
- Authorization：**基本驗證（Basic Authentication，簡稱 Basic Auth）**（填 DevNet 提供的帳密）
- 成功回 **200 OK**，body 是 JSON，內含 token。

```http
POST /dna/system/api/v1/auth/token HTTP/1.1
Host: sandboxdnac.cisco.com
Authorization: Basic <base64 of username:password>
Content-Type: application/json
```

```json
{
  "Token": "eyJ0eXAiOiJKV1QiLCJhbGciOi...（示意，實際很長）"
}
```

### 第 2 次呼叫：取得設備清單

- Method：改成 **GET**，換成設備清單的 URL。
- 加一個 header：key `X-Auth-Token`，value 貼上剛拿到的 token。

```http
GET /dna/intent/api/v1/network-device HTTP/1.1
Host: sandboxdnac.cisco.com
Accept: application/json
X-Auth-Token: <剛拿到的 token>
```

回應 **200 OK**，body 是 JSON；以下是**依逐字稿描述改寫的簡化示意**（實際欄位很多、很長）：

```json
{
  "response": [
    {
      "family": "Switches and Hubs",
      "role": "ACCESS",
      "hostname": "leaf1.abc.com",
      "platformId": "C9300-24U",
      "upTime": "12 days, 3:21:05.00"
    }
  ],
  "version": "1.0"
}
```

怎麼讀：
- 外層是 object，`response` 的 value 是 **array**，每個元素是一台設備（object）。
- `family` 為 Switches and Hubs（集線器已很少見，所以是交換器）；`role` 是 ACCESS = 接入層交換器；`platformId` C9300-24U 代表 Catalyst 9300 機型；`hostname` 是 leaf1.abc.com；`upTime` 是開機至今的時間。

## 考試會怎麼考

1. **哪個 verb 取資料？** GET；取得 token 那一步（建立 token）用 POST。
2. **解讀 JSON 回應**：判斷 `response` 是 array、裡面元素是 object；用路徑找出 hostname。
3. **header 的用途**：`X-Auth-Token` 夾帶驗證資訊；`Accept` 指定想收的資料格式。
4. 陷阱：因為 REST 是 stateless，**每次請求**都要附上驗證資訊（token），不是「登入一次永遠有效」。
5. 陷阱：回應 body 是資料（JSON），HTTP 狀態碼在**回應的 status line**，不是在 JSON 裡面。

## Exam Keywords

| English term | 中文 | One-line definition |
|---|---|---|
| authentication token | 驗證權杖 | A string issued by the server after authentication that the client presents with later requests. |
| Basic authentication | 基本驗證 | An HTTP authentication scheme in which the client sends a username and password in the Authorization header. |
| request header | 請求標頭 | Additional information sent with an HTTP request, such as Accept or X-Auth-Token. |
| Accept header | Accept 標頭 | Informs the server which data formats, such as JSON or XML, the client can accept. |
| response body | 回應本文 | The data returned by the server, such as a JSON-formatted device inventory. |
| 200 OK | 200 OK | The status code indicating that the request succeeded. |

## 記憶口訣

**「POST 換證，GET 查名冊，證件掛 header」**。

## Check-in

**Q1.** 對 controller 查設備清單，應用哪個 verb？token 要放哪裡？

**Q2.** 上面範例中，要取得第一台設備的 hostname，路徑怎麼說？

**Q3.** 為什麼第二次請求還要再帶一次 token？

<!-- AI-ONLY -->
**A1.** GET；token 放在 request header（Cisco DNA Center 為 `X-Auth-Token`）。

**A2.** 進入 `response` 這個 array 的第一個元素（位置 0），再取 `hostname`，值為 `leaf1.abc.com`。

**A3.** 因為 REST 是 stateless，server 不記得上一個請求，每次都需要驗證資訊。
<!-- /AI-ONLY -->
