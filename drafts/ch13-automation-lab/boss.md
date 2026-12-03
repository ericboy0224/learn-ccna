---
id: ch13-boss
title: Boss 戰：Hex 的自動化劫持
xp: 150
stages: 4
pass: 全部 4 關通過
---

```
╔═ 第 13 章 · 自動化實驗室 · BOSS ═╗
        Hex 的自動化劫持
╚══════════════════════════════════╝
```

## 劇情

封包城的 SDN controller 今晚被 Hex 盯上。他不碰任何一台路由器，而是在 controller 的資料裡偷偷塞了一台不存在的交換器 `SW-HEX`，並且把設備清單的 JSON 弄壞，讓你的自動化腳本全部當掉。

Rooty 把你推到 controller 前面：「一百台設備不能手動修。順序：先看懂事故在哪個 plane、再修好資料、再用 REST API 清掉他、最後規劃以後怎麼不再發生。」

**題目與選項為英文（模擬考試）；你的解說可以用中文或英文。**

```
 [ 監控 App ] ──NBI(REST)──▶ [ Controller ] ──SBI──▶ R1 R2 SW1 SW2 ...
                                    ▲
                               Hex 在這裡偷塞 SW-HEX
```

---

## 關卡 1：Plane Detection

The controller's audit log records five events during Hex's intrusion.

**1-1.** Classify each event into the **Data plane**, **Control plane**, or **Management plane**:
1. Logging into the controller's administrative interface over SSH using stolen credentials.
2. Injecting forged routing information so the controller computes an invalid path.
3. Evaluating an ACL on a router interface to permit Hex's transit packets.
4. Changing the NTP server configured on network devices to a rogue time source.
5. An external monitoring server polling interface counters via SNMP.

**1-2.** Explain why poisoning route computation in a centralized SDN controller has a wider immediate blast radius than compromising a single router in a traditional distributed network.

**驗收條件**
- 5 項 plane 分類全部正確（`Data` / `Control` / `Management`）。
- 正確說明傳統分散式 control plane 與 SDN 集中式 control plane 的影響範圍差異。

**提示**
- L1：先問「它是搬運使用者資料、算路徑建表，還是管理設備本身？」
- L2：路由計算屬於會被 SDN 集中的那個 plane。
- L3：SSH、NTP、SNMP 同屬一個 plane；ACL 放行發生在轉送過程。

---

## 關卡 2：Repair the Corrupted Inventory JSON

Your automation script crashes with a parse error when reading the inventory payload below:

```text
{
  "site": "PacketCity",
  "devices": [
    {"id": 41, "hostname": "SW1", "managed": true,  "ip": "10.0.0.11"},
    {"id": 42, "hostname": "SW2", "managed": true,  "ip": 10.0.0.12},
    {"id": 99, "hostname": "SW-HEX", "managed": false, "ip": "10.0.9.66",}
  ]
}
```

**2-1.** Identify and fix **both** JSON syntax errors so the payload conforms to RFC 8259.

**2-2.** After repairing the JSON, answer:
- What is the JSON data type of `devices`?
- Which device has `"managed": false`, and what is its `id`?
- What is the JSON data type of the value of `managed`?

**驗收條件**
- 指出並修正全部 2 處語法錯誤，修正後須為合法 JSON。
- 正確回答 `devices` 型態（`array`）、異常設備（`SW-HEX`，`id: 99`）與 `managed` 型態（`boolean`）。

**提示**
- L1：檢查每個 string value 是否都有雙引號，以及物件最後一組 key-value pair 後面有沒有多餘標點。
- L2：IPv4 位址有多個小數點，不是合法的 JSON number。
- L3：一處錯誤在 SW2 的 `ip`，另一處在 SW-HEX 物件的結尾。

---

## 關卡 3：Purge Hex via Northbound REST API

The inventory is readable again. Use the controller's northbound REST API to inspect, quarantine, and delete `SW-HEX` (`id: 99`).
- Base URI: `https://ctrl.packet.city/api/v1`
- Authentication header: `X-Auth-Token`

**3-1.** For each action below, specify the **CRUD operation**, **HTTP verb**, and **URI path**:
1. Read the full details of `SW-HEX` (device ID `99`).
2. Partially update only the `quarantined` field to `true` (do not replace the entire device record).
3. Delete device ID `99` from the controller inventory.

**3-2.** Hex sends `GET /api/v1/devices/99` **without** an `X-Auth-Token` header. Which HTTP status code and class should the controller return, and which REST constraint does this demonstrate?

**3-3.** Next, an authenticated script sends `GET /api/v1/devices/12345` for a device ID that does not exist. Which HTTP status code and class is expected?

**3-4.** Hex attempts to send the JSON body `{"quarantined": "true"}` instead of `{"quarantined": true}`. What is the difference between the two values?

**驗收條件**
- 3-1 的三個操作之 CRUD、HTTP verb（`GET`、`PATCH`、`DELETE`）與 path（`/api/v1/devices/99`）全部正確。
- 3-2 與 3-3 的狀態碼與類別（`401 Unauthorized` 4xx、`404 Not Found` 4xx）與 `stateless` 說明正確。
- 3-4 正確區分 `string` 與 `boolean`。

**提示**
- L1：對照 CRUD ↔ HTTP verb 表與 4xx 狀態碼語意。
- L2：局部修改用 `PATCH`（整份覆寫才是 `PUT`）；未附憑證與資源不存在對應不同的 4xx 狀態碼。
- L3：`"true"` 有雙引號，沒有引號的 `true` 才是另一種型態。

---

## 關卡 4：Build the Long-Term Automation Defense

Rooty：「Hex 不會只來一次。給我一份長期方案。」Choose the best fit for each requirement and explain why.

| Requirement | Options |
|---|---|
| A. Push an identical ACL/NTP template weekly to 100 existing routers using YAML playbooks over SSH with **no agent** installed on the routers | Ansible / Puppet / Chef / Catalyst Center |
| B. Provide a single campus dashboard with network-wide visibility, SD-Access policy enforcement (underlay/overlay fabric), and a northbound REST API | Manual CLI / SDN controller (Cisco Catalyst Center) |
| C. Establish a dynamic traffic baseline from historical telemetry to detect anomalies and predict link congestion | Predictive AI / Generative AI |
| D. Generate a draft Python automation script from a text prompt (also state one mandatory precaution before running it in production) | Predictive AI / Generative AI |
| E. List two key benefits of network automation over manual CLI management | Open response |

**驗收條件**
- A–D 選項與理由皆正確；D 必須提及「使用前須人工審查與測試，因為 generative AI 可能產生 **hallucination**」。
- E 至少列出兩項自動化好處（如減少人為錯誤／typo、政策一致對抗 configuration drift、降低 OpEx、提升擴充性 scalability）。

**提示**
- L1：先分辨「批次推送設定（configuration management）」與「集中式園區控制器（SDN controller）」。
- L2：A 的三個關鍵字（agentless、SSH push、YAML playbook）直指單一工具。
- L3：C 看歷史預測未來；D 創造新內容（程式碼）。

---

## 通關

```
★ BOSS DEFEATED ★   Hex 的自動化劫持
```

Hex 的留言：「……下一次，我會從你最信任的地方進來。」（伏筆：最終章。）

---

## AI-ONLY

### 關卡 1 答案

中文大意：將 5 起入侵事件歸類至 Data／Control／Management plane，並說明 SDN 集中控制平面被污染的影響。

| 項目 | Plane |
|---|---|
| 1. SSH 登入管理介面 | Management plane |
| 2. 偽造路由資訊讓控制器算出錯誤路徑 | Control plane |
| 3. 路由器介面以 ACL 放行轉送封包 | Data plane |
| 4. 竄改 NTP 伺服器來源 | Management plane |
| 5. SNMP 輪詢介面計數器 | Management plane |

說明：傳統網路的 control plane 為分散式（每台設備獨立運算）；SDN 將控制或編排集中到 controller，一旦 controller 被污染，錯誤路由或政策會迅速推播到整片受控網路，因此控制器本身成為高價值目標，必須嚴格強化管理平面安全。

### 關卡 2 答案

中文大意：找出並修正 JSON 清單的 2 處語法錯誤，並判讀 `devices`、異常設備與 `managed` 型態。

- 錯誤 1：SW2 的 `"ip": 10.0.0.12` 缺少雙引號，IPv4 位址含多個小數點，不是合法 JSON number，必須改為 string `"10.0.0.12"`。
- 錯誤 2：SW-HEX 最後一個 pair `"ip": "10.0.9.66",}` 後有多餘尾端逗號（trailing comma），RFC 8259 禁止尾端逗號。

修正後合法 JSON（已用 `python3 -I` `json.loads` 驗證）：
```json
{
  "site": "PacketCity",
  "devices": [
    {"id": 41, "hostname": "SW1", "managed": true, "ip": "10.0.0.11"},
    {"id": 42, "hostname": "SW2", "managed": true, "ip": "10.0.0.12"},
    {"id": 99, "hostname": "SW-HEX", "managed": false, "ip": "10.0.9.66"}
  ]
}
```

- `devices` 的型態：**array**（有序陣列，元素為 object）。
- `managed` 為 `false` 的設備：**`SW-HEX`**，`id` 為 **`99`**（number）。
- `managed` 的值型態：**boolean**（小寫 `true` / `false`，無引號）。

### 關卡 3 答案

中文大意：用北向 REST API 讀取、局部更新並刪除裝置 99，並回答 401／404 狀態碼、stateless 與 `"true"` vs `true` 的差異。

| 步驟 | CRUD | HTTP verb | URI path |
|---|---|---|---|
| 1. 查看詳細資料 | Read | `GET` | `/api/v1/devices/99` |
| 2. 局部標記 `quarantined` | Update | `PATCH` | `/api/v1/devices/99`，body `{"quarantined": true}` |
| 3. 刪除紀錄 | Delete | `DELETE` | `/api/v1/devices/99` |

```http
PATCH /api/v1/devices/99 HTTP/1.1
Host: ctrl.packet.city
Content-Type: application/json
X-Auth-Token: <token>

{"quarantined": true}
```

- 3-2：未帶 `X-Auth-Token` → **`401 Unauthorized`**（**4xx** client error，RFC 9110 表示缺少有效驗證憑證）。這展現 REST 的 **stateless** 限制：伺服器不保存前次請求狀態，每次請求都必須自帶憑證。
- 3-3：資源不存在 → **`404 Not Found`**（**4xx** client error）。
- 3-4：`"true"` 是 **string**（字串），`true` 才是 **boolean**（布林值）；若 API 預期布林值卻收到字串，將導致型態驗證失敗或邏輯錯誤。
- 補充：成功的 `GET`/`PATCH` 常見回 `200 OK`（2xx）；成功的 `DELETE` 常見回 `200 OK` 或 `204 No Content`（2xx）。

### 關卡 4 答案

中文大意：為四項長期自動化與 AI 需求選出最佳方案並說明理由，另舉兩項自動化好處。

- A：**Ansible**（agentless、SSH push、YAML playbook）。Puppet／Chef 預設需 agent 且為 pull 模式；Catalyst Center 屬於 SDN 控制器而非單純 SSH 推送工具。
- B：**SDN controller（Cisco Catalyst Center）**：集中式園區管理、SD-Access（underlay/overlay/fabric）政策編排、全網視野與北向 REST API。
- C：**Predictive AI**（以歷史遙測資料建立動態 baseline、異常偵測與壅塞預測，對應 Catalyst Center 的 AI Network Analytics）。
- D：**Generative AI**；使用前必須人工審閱並在實驗環境驗證測試，因為模型可能發生 **hallucination**（一本正經產出錯誤語法或不存在的指令）。
- E：任兩項即可：減少人為錯誤（typo）、全網政策一致（防止 configuration drift）、降低 OpEx、提升擴充性（scalability）、縮短部署與排錯時間。

### 通關評分

- 4 關全過且未用 L3 → 150 XP；用了 L3 → XP 減半，並將對應主題加入 `weak_topics`。
- 常見弱點標記：planes 分類、JSON 型態（string vs boolean）、HTTP 狀態碼 401 vs 403 vs 404、SBI vs NBI。
