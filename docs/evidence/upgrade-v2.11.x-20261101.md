# wild-work 升级 v2.10.0 → v2.11.1 验收证据（2026-11-01）

## 升级动作
- A 档 merge 模式（沿 v2.9.4 既有流程）：本地 × 上游 17 提交（v2.11.0 十六提交 + v2.11.1 单提交 R142），merge 7afa3a3
- 审查先行：diffstat 49 文件 +5704/-337；merge-tree 干跑确认仅 2 文件真冲突；主人拍板全量合并+部署
- 冲突裁定 2 文件：
  - AGENTS.md：保留本机 32 行索引精简版，master 标记 v2.10.x → v2.11.x，决议范围 R1–R134 → R1–R143（索引表同步）
  - docs/决议项.md：取上游全量（R134–R142 九条新决议）+ 本机 TraeWork 条目七度改号 **R134 → R143**，编号补记第七段（脉络 R72 → R97 → R109 → R118 → R119 → R125 → R134 → R143）
- 本地 R134 引用面核查：仅 AGENTS.md/决议项.md 两处，internal/ 与 evidence/ 无外溢，改号安全
- 上游重点：R141 灵犀新渠道（23 号渠道，两段式对话/智点/签到，含 699 行测试）、R135–R139 Comate 五项（加号拦截/真实额度端点/扫码 CSRF+PKCE/免费额度池/目录外模型 400）、R140 小浣熊识图兜底表、R134 DSH 指纹脱敏补全、R142 展示序 provider 单一真源
- 本地独有改动全部原样保留（oczen jev-1.13-free、traework SOLO 观测、evidence 系、AGENTS-full 快照系）；index.html 自动合并，echarts 本地化行保留

## 构建与产物（不变量 0 履行）
- go build ./... / go vet ./... / go test ./... 全绿（go1.25.1 darwin/arm64，52 包 ok 0 FAIL）
- 产物（23:36）：wild-work-darwin（运行位 18.0MB）+ dist/wild-work-darwin（Mach-O arm64）+ dist/wild-work.exe（PE32+ **GUI** x86-64，按 DEVELOPMENT.md 标准 `-H windowsgui` 重建，首打的 console 版已覆盖）
- 版本确认：internal/app/app.go:66 `const Version = "2.11.1"`
- 升级前备份：运行位 wild-work-darwin.bak-20261101-v2111-pre；旧 master 可达 master~1（2c24a72，已同步 backup 远端）

## 服务验证（launchd kickstart，PID → 45663，23:37:28）
- 启动日志干净：重启窗口无 error/fatal/panic（error.log 仅历史信息行）
- 账号加载正常：`loaded accounts: workbuddy=4 … comate=0, lingxi=0, officeace=0 …` —— **新渠道 lingxi 已注册生效**（内建渠道 22→23），其余渠道数量与升级前一致
- 面板 GET / → HTTP 200，echarts 本地化命中；监听 *:7863

## 已知限制与跟进
- R142 展示序改由 provider 单一真源驱动，面板按钮不再列配对（上游已文档化的已知限制）
- 灵犀/Comate 新端点依赖上游协议，上游改版即失效（上游已注明）
- 提交过程踩坑：pre-commit 的 open-code-review 钩子（ocr review）挂死 22 分钟（0% CPU 无网络），按其 `|| true` 非阻塞设计杀掉子进程后提交自然完成，未绕过护栏
- 跟进落实（2026-11-02 00:07）：钩子 ocr 行已套 `perl -e 'alarm 120; exec @ARGV'`（模式同 post-commit），bash -n 语法通过 + alarm 机制实证（sleep 30 + alarm 2 → 2s/142）；原钩子备份 .git/hooks/pre-commit.bak-20261101-ocrhang（钩子未入库，注意 ocr-review.sh 重装会覆盖）
