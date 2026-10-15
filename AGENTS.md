# Wild-Work 项目提示词（AGENTS.md 精简版 2026-10-16）

> 多平台（Win/mac）多渠道账号聚合工具：系统托盘 daemon + 浏览器 Web UI（v2.0.x 大改版弃 Wails）。
> master = v2.0.x；v0.2.x 在 `legacy-wails` 分支（不再维护）。
> **完整版规范（115KB，含全部 24 条关键不变量正文、渠道细节、托盘/WebUI 设计、devdump）：
> `docs/AGENTS-full-20261016.md`。改 `internal/` 代码前必读其 §6。**

## 目录边界
- 允许改：`cmd/`、`internal/`、`docs/`、面板静态资源；dist/ 产物不入 git。
- 禁止改：`legacy-wails` 分支；RELEASES.md 只能末尾追加。

## 关键不变量索引（正文见完整版 §6，此处为一句话版）

**已定决议项（R1-R41）正文：`docs/decisions-20261016.md`（活文档，新拍板追加于此）。**
0. 每次代码变更后必须本地重建 `dist/wild-work.exe`（CI 不产出该文件）
1. PrepareBody 四改写勿动 ｜ 2. 日志/面板零 token ｜ 3. auth 嵌套格式一致
4. config.listen 兼容新旧格式 ｜ 5. state-*.json 只增不减字段 ｜ 6. 托盘回调 goroutine 化
7. config.example.json 与 Default() 同步 ｜ 8. 上游 ≥400 错误原样透传
9. 定价缓存持久化 1h 刷新 ｜ 10. 无桌面 Linux 必须 --no-tray
11. 粘性路由 pickWithSticky（50 次成功/错误冷却，不用 credits 阈值）
12. internal/server 主链路不得绕过 ｜ 13. 兼容层只能经 Gateway.call() ｜ 14. pipeRW.Flush 空操作是刻意的
15. 429 分类优先于 hardMarkers ｜ 16. 脱敏层只做文本替换
17. 积分可用/不可用拆分（TraeWork 判据 available_endpoint==1；pid==209 判据已撤回）
18. 到期时间字段因渠道而异，UTC+8 解析，缺失不显示
19. 401 必须自愈（refresh+落盘+重试一次）｜ 20. 调 RefreshToken 必须紧跟 SaveAtomic
21. 匿名渠道虚拟账号不得进入可删除路径 ｜ 22. 单账号渠道不施账号级惩罚（402 走模型级冷却，PR #113）
23. Qoder 签到只走 campaigns（legacy claim 端点恒 409 假成功）

## 构建（标准流程：go build/vet/test 全绿后构建）
```bash
GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -ldflags "-H windowsgui" -o dist/wild-work.exe ./cmd/wild-work
GOOS=darwin GOARCH=arm64 go build -o dist/wild-work-darwin ./cmd/wild-work
# 构建后字节计数核对版本号已进二进制（完整版 §8）
```
发版：push `v*` tag 触发 CI；release note 用根目录 `RELEASES.md` 末尾追加段落（见完整版 §8）。
devdump：编译期 `-tags devdump` + 运行期 `WILDWORK_DUMP_DIR` 双开关，接线点唯一 `cmd/wild-work/transport.go wrapDumps`。

## 最近变更
- 2026-10-16 规范瘦身：全文外迁 docs/AGENTS-full-20261016.md，本文件压缩为索引版（内容无损）。
