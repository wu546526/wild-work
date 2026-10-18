# 20261016 traework 目录容量字段实测与根因修复（R72）

## 任务
主人质疑 pi 侧 wildwork 模型参数「traework ctx 1M→200K / maxTok 131072→32K 看着不合理」→ 单发探测验证 → 根因修复（主人拍板 A 方案）。

## 时间线
1. 2026-10-16 21:45 起 Trae 目录**首次**下发 `context_window_tokens`（此前恒缺——sync 日志 10-09/10-15 两轮均未校准 traework ctx 可证）
2. solo_work_lite 车道只报 `dev=200000`、max 档缺失 → wild-work metaOf「max 优先、缺省回落 dev」透传 200000
3. 21:56 pi 侧 sync（v1.4）忠实校准快照 → 1M/131072 → 200K/32000
4. 22:0x 主人质疑 → 实探测伪 → 拍板根因修复

## 实测证据（单发 5 次，§0.1 纪律内，经本机网关 traework/glm-5.3）
| # | 输入/参数 | 结果 | 判定 |
|---|---|---|---|
| 1 | 270,000 字符 → 54,019 tok | HTTP 200, 4.4s | 校准：换算比 0.2001 tok/char |
| 2 | 239,896 tok | HTTP 200, 18.4s | **>目录声明 200K 仍被接受** |
| 3 | 599,716 tok | HTTP 200, 40.2s | **≈1M 档 60% 被接受 → 实际上限远超 200K** |
| 4 | max_tokens=131072（超声明 32K） | HTTP 200, 2.4s, ct=130 | 参数不被拒（不足以证伪输出 clamp） |
| 5 | max_tokens=32000（对照） | HTTP 200, 2.6s, ct=137 | 应然 |

- 积分零扣费：9/10 月 traework credit 流水全部为「每日签到」+「存量额度」，对话走用量口径（R17 双流水不强关联）
- 旁证：同上游 traecode（solo_agent）同日目录报 1000000；modelmeta_test.go 测试样例 `{dev:200000, max:1000000}` 即协议常态双档
- 历史佐证：9 月 traework 渠道有 294,001 tok 输入成功记录（deepseek-v4.1-flash）

## 修复内容
1. **wild-work metaOf**（internal/traework/client.go）：ContextWindow 只认 max 档，max 缺失时**不填**（保持未知），不再回落 dev 档——对齐「不把未知当确定值展示」既有口径
2. **modelmeta_test.go**：dev-only 用例期望 `{0,0,false,false}`
3. **pi 快照**（models.json）：traework ctx 回 1000000（实测依据）；maxTokens=32000（上游声明，证据不足不臆断）
4. 备份：wild-work-darwin.bak-backup-20261016-222843（运行位旧二进制）、models.json.20261016-222001.bak（快照）

## 验证
- go build ./... ✓ / go vet ./... ✓ / go test ./... 35 包全绿 0 FAIL
- 构建核对：二进制含 2.8.0、不含 2.7.3 → PASS
- 重启后 /v1/models：traework/glm-5.3(-flash) ctx=None（不再报 200000）→ PASS
- 下游 1M 兜底链：扩展 DEFAULT_CTX_BY_CHANNEL=1M / sync DEFAULT_CTX_BY_CHANNEL=1M / 快照=1M

## 已知限制
- Trae 真实下调配额（执行层收窄）时，本渠道 ctx 不再透传，下游停留 1M 兜底偏大——超长请求会被上游拒，可接受（真降配额时 Trae 大概率恢复完整 max 档）
- maxTokens=32000 是否输出层 clamp 未实证（测了要烧 131K 输出）；历史最大输出 14,431 tok，实际影响≈0
