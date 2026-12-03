---
id: ch08-c04
type: calc
xp: 30
topics: [eui-64, solicited-node, link-local, ipv6-address]
---

# 挑戰 4：從 MAC 推出 IPv6 位址

## 任務

**English task:** Calculate modified EUI-64 global unicast addresses, matching link-local addresses (`fe80::`), and solicited-node multicast addresses (`ff02::1:ffXX:XXXX`) directly from interface MAC addresses and `/64` prefixes.

Rooty 要你上線前先「預測」路由器的位址：「看一眼介面的 MAC，不下任何 show ipv6 指令，告訴我 `ipv6 address <prefix>/64 eui-64` 之後，介面會長出什麼位址，還有對應的 link-local 與 solicited-node multicast。」

## 拓樸

純計算題。給 prefix 與介面 MAC。

## 驗收條件

**English check:** Score at least 5 out of 6 across 3 EUI-64 global unicast calculations, 1 EUI-64 link-local calculation, and 2 solicited-node multicast calculations.

AI 出 **6 題**（EUI-64 全位址 3、link-local 位址 1、solicited-node 2），答對 **5 題以上** 通關。

## 提示

**L1：** 三步驟：切半、夾 `fffe`、翻第 7 bit。
**L2：** 第 7 bit 在 MAC 第一個 byte 的第二個 hex 字元：做 XOR 2（`0↔2、1↔3、4↔6、5↔7、8↔a、9↔b、c↔e、d↔f`；注意 2 會變 0，不是變 4，所以不是「加 2」）。
**L3：** solicited-node 只看最後 6 個 hex 字元（24 bit），前面固定 `ff02::1:ff`。

## AI-ONLY

<!-- AI-ONLY -->
**題目產生規則**

1. 隨機挑 MAC（`xxxx.xxxx.xxxx`），第一個 byte 的第二個 hex 字元要涵蓋 0、1、2、3、4、5、6、7、8、9、a、b、c、d、e、f。
2. 隨機挑 `/64` prefix（global 或 `fd` 開頭）。
3. 答案 = prefix + interface ID（縮寫格式、小寫）；link-local = `fe80::` + 同一個 interface ID；solicited-node = `ff02::1:ff` + 該位址最後 6 hex。
4. 一律用腳本驗算：把 MAC 前 3 byte + `fffe` + 後 3 byte，第一個 byte XOR 0x02。

**已驗算範例**

| Prefix | MAC | EUI-64 全位址 | Link-local | Solicited-node |
|---|---|---|---|---|
| `2001:db8:0:1::/64` | `0012.7f00.a1c2` | `2001:db8:0:1:212:7fff:fe00:a1c2` | `fe80::212:7fff:fe00:a1c2` | `ff02::1:ff00:a1c2` |
| `2001:db8:acad:10::/64` | `0d2a.4fa3.00b1` | `2001:db8:acad:10:f2a:4fff:fea3:b1` | `fe80::f2a:4fff:fea3:b1` | `ff02::1:ffa3:b1` |
| `2001:db8:0:1::/64` | `1234.5678.90ab` | `2001:db8:0:1:1034:56ff:fe78:90ab` | `fe80::1034:56ff:fe78:90ab` | `ff02::1:ff78:90ab` |
| `fd12:3456:789a:1::/64` | `c201.0a1c.0000` | `fd12:3456:789a:1:c001:aff:fe1c:0` | `fe80::c001:aff:fe1c:0` | `ff02::1:ff1c:0` |
| `2001:db8:cafe:5::/64` | `5254.00ab.cd01` | `2001:db8:cafe:5:5054:ff:feab:cd01` | `fe80::5054:ff:feab:cd01` | `ff02::1:ffab:cd01` |
| `2001:db8:1:2::/64` | `fa16.3e12.3456` | `2001:db8:1:2:f816:3eff:fe12:3456` | `fe80::f816:3eff:fe12:3456` | `ff02::1:ff12:3456` |
| `2001:db8:ffff::/64` | `0200.1234.5678` | `2001:db8:ffff::12ff:fe34:5678` | `fe80::12ff:fe34:5678` | `ff02::1:ff34:5678` |

**補充範例（solicited-node，直接給 unicast）**

| Unicast | Solicited-node |
|---|---|
| `2001:db8::78:9abc` | `ff02::1:ff78:9abc` |
| `2001:db8::1` | `ff02::1:ff00:1` |
| `2001:db8:1:1:abcd:ef01:2345:6789` | `ff02::1:ff45:6789` |
| `2001:db8::36:8500` | `ff02::1:ff36:8500` |

**逐步示範（第 1 列）**：MAC `0012.7f00.a1c2` → 切半 `00127f` / `00a1c2` → 夾 `fffe` → `0012:7fff:fe00:a1c2` → 第一個 byte `00` XOR `02` = `02` → `0212:7fff:fe00:a1c2` → 縮寫 `212:7fff:fe00:a1c2`。

**常見錯誤：**
- 忘記翻第 7 bit，或翻錯方向（記住：第二個字元 0→2、1→3、2→0、3→1…）。
- `fffe` 夾在尾端或開頭。
- 最後輸出沒有縮寫（`0212` 應省成 `212`）。
- Solicited-node 把整個 interface ID 都放進去（只取最後 24 bit）。
- 玩家用 MAC 的前導 `0` 位置算錯 `0d2a` → 第一個 byte 是 `0d`，XOR 02 = `0f`，所以是 `0f2a`，縮寫成 `f2a`。
<!-- /AI-ONLY -->
