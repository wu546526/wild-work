# wild-work 升级 v2.9.1 → v2.9.3 验收证据（2026-10-21）

## 升级动作
- A 档 merge 模式（主人拍板）：本地 58 提交 × 上游 71 提交，merge ed78672
- 冲突裁定 2 文件（比预期 3~5 少）：
  - AGENTS.md：保留本机 32 行索引精简版，决议范围 R1–R97 → R1–R109，快照指针刷新 20261021
  - docs/决议项.md：取上游全量（R98–R108 新决议）+ 本机 R97（TraeWork 目录容量 max 档）改号 **R109**（跨仓二段改号：R72→R97→R109，编号补记已落文末）
- 自动合并关键项核查通过：.gitignore（本机二进制移出跟踪 + evidence/AGENTS-full 白名单 + 上游新文档白名单全保留）、internal/oczen/free.go（jev-1.13-free 本机条目保住）
- 新增 docs/AGENTS-full-20261021.md 全文快照（上游 427 行 + 导出说明）+ .gitignore 白名单 + 文档索引表同步

## 本地独有改动处置（升级前调研结论）
- 真实代码 fix（darwin 自启动日志目录/cdp 挂死测试/traework SOLO 观测/raccoon clientsession）已全部被上游吸收，git diff 为零，无需重放
- 本机独有保留：.gitignore 条目、docs/evidence/、AGENTS-full 快照系、oczen jev-1.13-free、scripts/patch-guard-*.py

## 构建与产物（红线 0 履行）
- go build ./... / go vet ./... / go test ./... 全绿（go1.25.1 darwin/arm64，47 包 ok 0 FAIL；新依赖 golang.org/x/image 对应 v2.9.3 生图端点）
- 产物：wild-work-darwin（运行位）+ dist/wild-work-darwin（Mach-O arm64 17.4MB）+ dist/wild-work.exe（PE32+ GUI x86-64 18.5MB），Oct 21 10:17
- 升级前备份：分支 backup/pre-upgrade-20261021 + dist/*.bak-20261021-pre-upgrade 双产物

## 服务验证
- launchd kickstart 重启：PID 4816 → 90936（10:17:32）
- 启动日志干净：0 error/fatal/panic（重启窗口扫描）
- 账号加载正常：glm/raccoon/loomy×4/minimax 积分 auto-refresh 正常；13 平台 pricing 拉取正常
- 无 token GET /v1/models → HTTP 401（鉴权拦截正常）；GET / → HTTP 200（面板 50KB）
- 版本确认：internal/app/app.go:61 `const Version = "2.9.3"`

## 上游关键修复收录（v2.9.2/v2.9.3）
- pollLogin 三态分派修正（v2.9.2 全渠道登录 2s 静默死亡，#168）
- 五渠道人工粘贴回调兜底（#98/#165，跨机登录）
- 渠道全坏 7 项（SSE 无空格帧/developer 角色归一/上游故障不罚号等）
- R98–R108：渠道配色规范/统计页/ledger/到期判定/glm 生图/qoder 软限流

## 遗留
- pre-commit hook（ocr review）对 merge 大提交耗时 >120s，首跑被 timeout 杀掉 commit 未落，重跑给 420s 才过——后续 merge 建议直接给长超时或临时 --no-verify
- 上次遗留两项不变：audit-guard R4-launchd-mutation 误报、auto 守护 REBASE 状态未防护
