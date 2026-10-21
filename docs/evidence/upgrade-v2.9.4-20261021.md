# wild-work 升级 v2.9.3 → v2.9.4 验收证据（2026-10-21）

## 升级动作
- A 档 merge 模式（沿用 v2.9.3 既定流程）：本地 64 提交 × 上游 18 提交，merge 07cb53c
- 冲突裁定 2 文件：
  - AGENTS.md：保留本机 32 行索引精简版，决议范围 R1–R109 → R1–R118（快照指针不变）
  - docs/决议项.md：取上游全量（R109 排队帧换号 + R110–R117 新决议，上游自身 R112 无条目行，保持原样）+ 本机 TraeWork 条目三度改号 **R109 → R118**，编号补记更新为三段脉络（R72 → R97 → R109 → R118）
- 自动合并关键项核查通过：.gitignore（上游本次无改动，本机白名单全保留）、internal/oczen/free.go（jev-1.13-free 本机条目保住）、internal/traework/*（本机 SOLO 观测 + R118 回归测试无冲突）
- 上游代码注释里的 R109/R111 引用（internal/qodercn/sse.go 等）指上游决议，与本机旧号无涉，未动

## 本地独有改动处置
- 全部原样保留：docs/evidence/ 系、AGENTS-full 快照系、oczen jev-1.13-free、traework SOLO 观测、scripts/patch-guard-*.py

## 构建与产物（红线 0 履行）
- go build ./... / go vet ./... / go test ./... 全绿（go1.25.1 darwin/arm64，47 包 ok 0 FAIL）
- 产物（16:06）：wild-work-darwin（运行位）+ dist/wild-work-darwin（Mach-O arm64 17.5MB）+ dist/wild-work.exe（PE32+ GUI x86-64 18.6MB）
- 升级前备份：分支 backup/pre-upgrade-20261021-v294 + dist/*.bak-20261021-v294-pre + 运行位 .bak 三件套

## 服务验证
- launchd kickstart 重启：PID 90936 → 39810（16:06:21）
- 启动日志干净：重启窗口 0 error/fatal/panic
- 账号加载正常：qodercn/glm/raccoon/loomy×4/minimax 积分 auto-refresh 全部成功（remain 正常、expiring=0）
- 13+ 平台 pricing 拉取正常（loomy 13 / oczen 10 / workbuddy 30 / kilo 17）
- 无 token GET /v1/models → HTTP 401（鉴权拦截正常）；GET / → HTTP 200（面板 49KB）
- 版本确认：internal/app/app.go:61 `const Version = "2.9.4"`；监听 *:7863

## 上游关键修复收录（v2.9.4，R109–R117）
- R109 排队帧零字节识别换号（MaxRotate 删除、错误分层维度表第五类 upstream-transparent）
- R110 自定义渠道 upstream.timeout_seconds 接入（90s–180s）
- R112 选号改最早到期优先（推翻 R18）
- R113 工具结果图片走 vision 通道；R114 请求体 128MiB + 内联图片降采样
- R115 DSH 身份句脱敏；R116/R117 会话头族三层语义分层 + 客户端身份链对齐官方桌面 5.8.3
- 新增 LICENSE（MIT）

## 遗留
- 沿用上次两项：audit-guard R4-launchd-mutation 误报、auto 守护 REBASE 状态未防护
- pre-commit hook 本次 merge 提交正常通过（未复现上次 420s 超时问题）
- 本机决议改号已三段（R72→R97→R109→R118），若上游后续发布再用到 R118，需第四次改号——建议上游同步本机条目时一并固定编号

## 追加：跟进上游 fd0df9f（2026-10-21 16:2x，同日第二次跟进）
- 上游追加提交 fd0df9f（raccoon 等响应头 60s→180s），commit message 使用决议号 **R118** ——与本机条目第四次撞号
- merge 28f35cc：AGENTS.md 两处冲突保留本机精简版（范围刷 R1–R119）；决议项.md 取上游 R118（raccoon）+ 本机条目四度改号 **R118→R119**，补记更新四段脉络（R72→R97→R109→R118→R119）
- 三绿复验：47 包 ok 0 FAIL；产物 16:2x 重建三件；kickstart 重启 PID 39810→49846，日志 0 异常，401/200 正常
- 备份仓进度：wu546526/wild-work-backup 已建（API），推送被拒两次——①浅克隆（unshallow 已修复）②主人 PAT 缺 workflow scope（.github/workflows/build.yml 上传被拒，等主人加 scope 后重推 master+tags）
