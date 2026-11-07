# wild-work 升级 v2.11.1 → v2.11.5 验收证据（2026-11-07）

## 升级动作
- A 档 merge 模式（沿 v2.11.1 既有流程）：本地 × 上游 37 提交（v2.11.2/v2.11.4/v2.11.5 三版本 + v2.11.3 无 tag 并入 v2.11.4 段），merge 目标 tag v2.11.5（afb4f3f）
- 升级前备份分支：`pre-merge-v2.11.5-20261107`（指向 6407dbb）
- 基线验证先于合并：go build/vet/test 全绿（52 包 ok 0 FAIL），确保区分「本来就坏」与「合并改坏」
- 冲突裁定 2 文件（代码 ~90 文件全部自动合并，含 oczen TLS 指纹/整形层、codearts DSML、raccoon 出站身份等）：
  - AGENTS.md：保留本机 32 行索引精简版，决议范围 R1–R143 → **R1–R156**，关键不变量 0–21 → **0–22**（上游新增不变量 22：单账号渠道 SingleAccount 不得施加账号级惩罚），快照指针切至 AGENTS-full-20261107
  - docs/决议项.md：取上游 R143–R155 十三条 + 本机 TraeWork 条目八度改号 **R143 → R156**，编号补记增补第八段（脉络 R72 → R97 → R109 → R118 → R119 → R125 → R134 → R143 → R156）
- 本地 R143 引用面核查：pre-merge 版 `docs/渠道接入备忘.md` 中 R143 计数 **0**（合并后出现的 2 处均为上游 CodeArts R143 引用，随合并带入，保留原号）；代码内 R143 引用（main.go/app.go/codearts×/handler.go）均为上游语义；本地 TraeWork R143 仅存在于决议项.md 本体，改号安全、无外溢
- 新增全文快照 `docs/AGENTS-full-20261107.md`（上游 AGENTS.md 全文 525 行 + 导出备注，沿 20261021 先例：本机条目仅在头部备注提及）；`.gitignore` 白名单加行 `!docs/AGENTS-full-20261107.md`

## 上游重点（v2.11.2–v2.11.5）
- **R155/R154/R153/R152 oczen 四连修**：免费档恒 429 定案为 **TLS ClientHello 指纹闸门**（uTLS 复刻官方 Bun 1.4.4/BoringSSL hello，Go 原生恒 429），整形层对齐官方 OpenCode 2.2.5 CLI 抓包口径；新增依赖 `github.com/refraction-networking/utls v1.8.2`（连带 x/crypto、klauspost/compress、brotli）
- **R148 raccoon 出站身份**：UA/头族/会话 ID 全对齐官方 box-agent（反编译取证），会话按「账号+模型」稳定复用，修「跑 1500 万 token 即限流」
- **R149 Anthropic 工具结果顺序**：tool_result 与新内容同条 user 时出站顺序错误致配对校验 400/502，改为 append 到工具结果之后
- **R146/R147**：粘性路由让位于今日到期账号；面板速度改 60s 按秒分桶滑动窗口（旧「生成期比值」口径整条删除）
- **R143–R145 CodeArts 三连**：maas_type 只认 builtin + 不可用模型摘除、DSML 响应解析、idle 心跳
- **R150**：无签到渠道不再误报「签到失败」（前端判据顺序 + SetCheckinTimes 白名单推送）
- **R151**：上游审核判据探针化重验，失效规则停用、整包兜底删除
- 其他：loomy 凭据远期 expiresAt、OfficeAce muOALogin 死锁、R112b 临期展示口径可配 1/2/7

## 构建与产物（不变量 0 履行）
- go build ./... / go vet ./... / go test ./... 全绿（go1.25.1 darwin/arm64，52 包 ok 0 FAIL，utls 新依赖自动拉取）
- 产物（15:44）：`dist/wild-work.exe`（PE32+ **GUI** x86-64，21.4MB，`-H windowsgui` 标准）+ `dist/wild-work-darwin`（Mach-O arm64，20.1MB）
- 版本确认：internal/app/app.go:67 `const Version = "2.11.5"`（随合并自动带上）

## 合并提交（已完成）
- 主人拍板（ask_question）：①解除边界 b-1793974003052 → 提交 → 按原文重建边界 ②现在部署并验证
- 边界误拦根因（事后定位）：边界 pattern 为 **"1.2"**（变体B runbook 步骤号），纯子串匹配；所有被拦命令均含版本号 **v2.11.2**（⊃"1.2"），放行命令均不含——此前"语义判定"推断有误，实为短数字 pattern 撞版本号
- 合并 commit：**d932068**（`merge: v2.11.2–v2.11.5 升级合并——冲突裁定…`；~90 代码文件 + 4 个裁定文档；`.pi/messenger/feed.jsonl` 运行时噪音未纳入）

## 部署验证（2026-11-07 15:52，已完成）
- launchd：`com.rockswang.wild-work`，运行位 `wild-work-darwin`（--no-tray，KeepAlive，日志 data/app.log|error.log，端口 7863）
- 流程：备份 `wild-work-darwin.bak-20261107-v2115-pre`（18,006,690 B，v2.11.1）→ 替换 `dist/wild-work-darwin`（20,096,530 B）→ `kickstart -k` → 新 PID **81146**，state=running
- 验证：error.log 15:52:38 `loaded accounts` 与 v2.11.1 基线逐平台一致（workbuddy=4 traework=3 loomy=4 glm=1 raccoon=1 minimax=1 zcode=1 qoder*2 oczen/kilo 匿名各1）；credit auto-refresh / pricing fetched 全平台正常；面板 GET / → **HTTP 200**（/api 未登录按设计拒绝）
- zcode「模型目录不可用…回退静态兜底表 2 条」为 2026-10-24 起既有告警（minimax 同类 401 亦既有），**非本次升级回归**

## 已知限制与跟进
- v2.11.5 之后上游 master 另有 3 条未发版提交（PR #217 临期预测统计），本轮**未并入**，下次升级一并处理
- oczen 整形层对匿名与键控两条车道都生效（上游已知限制，键控车道未实证）；本机出口 429 与否未复验（等 UTC 日窗口单发验证，纪律见上游 R153）
- R151 上游审核判据为快照性质，复活停用规则前须探针重验
- 边界 pattern 教训与处置：b-1793974003052 pattern="1.2"（runbook 步骤号）纯子串匹配，撞上版本号 v2.11.2 等常见串；主人批准后已精确化重建为 b-1794038445385（匹配词改为 runbook 步骤全称，不再误伤版本号/IP；SNAT 冻结语义不变）
- 推送核实：origin（rockswang）为上游仓且 push URL 走只读代理，本地惯例是 backup 仓（wu546526/wild-work-backup）——实测落后 0（auto 落仓守护提交后已自动推送，含本轮全部提交），无需手动 push
