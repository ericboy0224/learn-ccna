---
id: ch13-boss
title: Boss 戰：Hex 的自動化劫持
xp: 150
stages: 4
---

```
╔═ 第 13 章 · 自動化實驗室 · BOSS ═╗
        Hex 的自動化劫持
╚══════════════════════════════════╝
```

## 劇情

封包城的 SDN controller 今晚被 Hex 盯上。他不碰任何一台路由器，而是在 controller 的資料裡偷偷塞了一台不存在的交換器 `SW-HEX`，並且把設備清單的 JSON 弄壞，讓你的自動化腳本全部當掉。

Rooty 把你推到 controller 前面：「一百台設備不能手動修。順序：先看懂事故在哪個 plane、再修好資料、再用 REST API 清掉他、最後規劃以後怎麼不再發生。」

```
 [ 監控 App ] ──NBI(REST)──▶ [ Controller ] ──SBI──▶ R1 R2 SW1 SW2 ...
                                    ▲
                               Hex 在這裡偷塞 SW-HEX
```

---

## 關卡 1：Plane 偵測

Controller 的事件紀錄顯示 Hex 做了下列事情。把每一項歸類到 **Data / Control / Management plane**：

1. 用被盜的帳號 SSH 進 controller 管理介面。
2. 偽造一份路由資訊，讓 controller 計算出錯誤路徑。
3. 在某台設備上以 ACL 把 Hex 的流量放行。
4. 把設備的 NTP 來源改成自己架的伺服器。
5. 監控 App 用 SNMP 發現流量暴增。

**驗收條件**
- 5 項分類全部正確。
- 說出「為什麼偽造路由資訊對 SDN 的影響比對傳統網路更集中」（提示：control plane 在哪裡？）。

**提示**
- L1：先問「它是搬資料、算路徑，還是管理設備？」
- L2：路由計算屬於會被 SDN 集中的那個 plane。
- L3：SSH、NTP、SNMP 同屬一個 plane；ACL 放行屬於轉送過程。

---

## 關卡 2：修復被破壞的設備清單

腳本讀到下面這份資料就崩潰了：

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

**驗收條件**
- 指出所有語法錯誤並修好（共 2 處）。
- 修好後回答：`devices` 是什麼型態？哪台設備是 Hex 塞進去的（依 `managed` 判斷）？它的 `id` 是多少？
- 說出 `managed` 的值是什麼資料型態。

**提示**
- L1：看每個 value 是否都有該有的引號，以及最後一組 pair 後面。
- L2：IP 位址含有小數點的多段數字，不是合法的 JSON number。
- L3：一處是 SW2 的 `ip`，另一處是 SW-HEX 那行結尾。

---

## 關卡 3：用 REST API 清除 Hex

資料修好了。現在用 REST API 清理。Controller 的 API 基底：`https://ctrl.packet.city/api/v1`，驗證用 `X-Auth-Token` header。

**任務**
1. 查看 `SW-HEX`（id 99）的詳細資料。
2. 先只把它標記 `quarantined` 為 `true`（局部修改，不要整份覆寫）。
3. 確認後，把這筆紀錄刪除。
4. Hex 想玩花招：他送 `GET /api/v1/devices/99` 但不帶 token。你預期 server 回應哪個狀態碼與類別？
5. Hex 又送 `GET /api/v1/devices/12345`（不存在的設備，且帶了合法 token）。預期回應？
6. Hex 送來 body：`{"quarantined": "true"}`。這跟你要送的有何不同？

**驗收條件**
- 為 1、2、3 寫出 HTTP verb、URI path、對應 CRUD 動作。
- 4、5 的狀態碼與類別正確。
- 說得出第 6 題兩個值的資料型態差異，以及 REST 為何要每個請求都帶驗證。

**提示**
- L1：CRUD ↔ HTTP verb 對照表。
- L2：局部修改用 PATCH；沒驗證與資源不存在是兩種不同的 4xx。
- L3：`"true"` 有雙引號，`true` 沒有。

---

## 關卡 4：最終防線

Rooty：「Hex 不會只來一次。給我一份長期方案。」針對每個需求，選出最適合的做法並說明：

| 需求 | 可選 |
|---|---|
| A. 一百台路由器每週自動套用同一份 ACL/NTP 標準設定，免裝 agent，用 YAML 描述 | Ansible／Puppet／Chef／Catalyst Center |
| B. 全園區集中看拓樸、集中下政策，並提供 REST API 給 App | 傳統逐台 CLI／SDN controller（例如 Catalyst Center） |
| C. 提早發現「流量與平常基準不同」的異常，並預測未來壅塞 | Predictive AI／Generative AI |
| D. 想請 AI 草擬一份 Python script 來批次更新設備 | Predictive AI／Generative AI（並說出使用前該做的事） |
| E. 說明自動化相較於手動逐台設定的兩項好處 | 自由回答 |

**驗收條件**
- A、B、C、D 選擇與理由正確；D 要提到「先驗證再套用，因為 AI 可能 hallucination」。
- E 至少兩項好處（例如：減少 typo、全網一致性、降低 OpEx、更好擴充）。

**提示**
- L1：先判斷「推送設定」還是「集中控制」。
- L2：A 的三個關鍵字（免 agent、YAML、批次）直指單一工具。
- L3：C 看的是「從歷史資料預測」；D 看的是「產生新內容」。

---

## 通關

```
★ BOSS DEFEATED ★   Hex 的自動化劫持
```

Hex 的留言：「……下一次，我會從你最信任的地方進來。」（伏筆：最終章。）

---

## AI-ONLY

### 關卡 1 答案

| 項目 | Plane |
|---|---|
| 1 SSH 進管理介面 | Management |
| 2 偽造路由資訊 | Control |
| 3 ACL 放行 Hex 流量 | Data |
| 4 改 NTP 來源 | Management |
| 5 SNMP 監控 | Management |

說明：SDN 把 control plane 集中到 controller，所以污染 controller 的路由計算會一次影響全網；傳統網路中每台設備各自計算，影響較分散。（集中帶來便利，也讓 controller 成為高價值目標，要特別保護。）

### 關卡 2 答案

錯誤 1：SW2 的 `"ip": 10.0.0.12` 缺少雙引號，IP 位址必須是 string（`10.0.0.12` 不是合法 JSON number）。
錯誤 2：SW-HEX 最後一行 `"ip": "10.0.9.66",}` 在最後一個 pair 後有多餘逗號。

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

- `devices` 是 array（元素為 object）。
- Hex 塞入的是 `SW-HEX`（`managed` 為 `false`），`id` 為 99。
- `managed` 是 boolean（`true`/`false` 不加引號）。

### 關卡 3 答案

| 步驟 | CRUD | Verb | Path |
|---|---|---|---|
| 1 查看 | Read | GET | /api/v1/devices/99 |
| 2 局部標記 | Update | PATCH | /api/v1/devices/99，body `{"quarantined": true}` |
| 3 刪除 | Delete | DELETE | /api/v1/devices/99 |

```http
PATCH /api/v1/devices/99 HTTP/1.1
Host: ctrl.packet.city
Content-Type: application/json
X-Auth-Token: <token>

{"quarantined": true}
```

- 4：不帶 token → **401 Unauthorized**（4xx client error）。REST 是 stateless，每個請求都必須自帶驗證資訊。
- 5：資源不存在 → **404 Not Found**（4xx client error）。
- 6：`"true"` 是 string；`true` 才是 boolean。controller 若期待 boolean，送 string 就是資料型態錯誤（應拒絕或造成邏輯錯誤）。
- 成功的 PATCH/GET 預期 2xx（常見 200 OK）。DELETE 成功常見 200 或 204。

### 關卡 4 答案

- A：**Ansible**（agentless、push、YAML playbook）。Puppet/Chef 需 agent 且 pull；Catalyst Center 是 SDN controller，不是這個需求。
- B：**SDN controller（Catalyst Center）**：全網視野、集中政策、提供 REST API（NBI）。
- C：**Predictive AI**（以歷史資料建立 baseline，偵測異常、預測壅塞；對應 Catalyst Center 的 AI Network Analytics）。
- D：**Generative AI**；使用前必須人工檢閱/測試，因為可能 hallucination，不可直接套進正式網路。
- E：任兩項即可：減少人為錯誤、更好擴充、全網政策一致（對抗 config drift）、降低 OpEx、縮短變更與排錯時間。

### 通關評分

- 4 關全過且未用 L3 → 150 XP；用了 L3 → XP 減半，並把該主題加入 `weak_topics`。
- 常見弱點標記：planes 分類、JSON 型態（string vs boolean）、HTTP 狀態碼 401 vs 404、SBI vs NBI。
