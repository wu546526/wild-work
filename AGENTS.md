# Wild-Work AGENTS.md（索引 + 红线版 v2，2026-10-17）

> 一句话：系统托盘 daemon + 系统浏览器 Web UI 的多平台（Win/mac）多渠道账号聚合工具（Go）。
> master=v2.13.x；v0.2.x 在 legacy-wails 分支（不再维护）。
> **全文快照（决议明细/不变量全 26 条/架构/构建细节）：[docs/AGENTS-full-20261123.md](docs/AGENTS-full-20261123.md)**（20261118 为上一版历史快照）；
> **决议 R1–R171 全文（R78/R100/R107/R112 空号；改动相关代码前必读对应条目）：[docs/决议项.md](docs/决议项.md)**。

## 0. 最高纪律（违反即严重缺陷）

**⛔ 严禁穷举/批量探测上游接口（2026-10-16 封号教训）**：验证上游行为用**单发 A/B 对照**（同凭据、同 body、只差一个变量，各 1~2 次定性）；严禁消元矩阵+每格重复；严禁对生产账号压测。优先离线取证（抓包/devdump/参考实现源码，已有证据链直接采纳，不必本机重跑）；确需真实上游只用专用小号、总请求个位数，绝不动主力账号池。风控是账号级可能不可逆的代价——**宁可结论标「未实证」，也不要拿账号试**。判据分层如实标注：实测 > 抓包 > 参考源码 > 推断，**不得把推断写成实测**。

**其他硬红线**：零 token 落盘（调试用假 token）；不推翻已定决议（有强理由则同步更新 docs/决议项.md）；**每次代码变更后重建 dist/wild-work.exe**（CI 不产出该文件）；不模拟 App 登录/跨端伪装触发额度（R32）、不做薅羊毛式自动化（R30）。R71 附带纪律：上游校验的是**头族齐全**非单点；`X-Conversation-ID` 取值形态不被校验（UUIDv4/32hex/裸串均可）。

## 1. 改动前必读（指针 → 全文快照）

- **关键不变量 0–22**：全文 §2。高频五条：0 每次变更重建 `dist/wild-work.exe`；1 PrepareBody 四改写勿动（`$ref` 消毒 R56）；13 兼容层只经 `Gateway.call()` 且读完必须 `res.Close()`；19 401 自愈=refresh+落盘+重试一次；20 凡调 `Upstream.RefreshToken` 必须紧跟 `SaveAtomic`。
- **架构与渠道**：全文 §3。新增渠道六步中 R34 最高频踩坑：**漏 `go xxxSch.Run(sctx)` 自动签到静默不跑**。
- **构建发版**：全文 §4。标准前置：`go build ./... && go vet ./... && go test ./...` 全绿。
- **devdump 上游取证**：全文 §5；docs/ 白名单制：全文 §6.1（新增入库文档须 ① `.gitignore` 加 `!docs/<名>` ② 文档索引表加行）。

### 决议速览（US15 双份契约抽检行，原文取自上游 AGENTS.md）

| 编号 | 摘要 |
|------|------|
| R158 | **新增内建渠道豆包（`doubao/*`，第 24 条）；流式纪律四缺口合并后补修**（2026-11-16，PR #225）：工作模式 `/chat/completion` + 9 真模型 + 扫码登录 + 签到/窗口限额额度 + 工具调用文本协议（R49：不宣告能力）+ 随聊随删会话焚化；合并后补修 4 个真机探针复现的阻塞项（tool 末条被跳过且消息重复 / gate 前缀重复下发 / 空闲看门狗缺失 / 流内错误未分类）及装配层杂项（err 覆盖、注释错位、randDigits panic、取消态、rawStr 测试掩蔽）。详见 [`docs/决议项.md`](docs/决议项.md) R158 |
| R159 | **CodeArts 多账号覆盖修复：UID 改由 refresh_token 的 account_id 决定，删除「复用第一个账号 UID」的方案 B**（2026-11-17，真机事故驱动）：旧 `SaveAuth` 在「上游没给身份字段」时复用该渠道**第一个**已落盘账号的 UID ⇒ 一旦有第二个华为账号，新号凭据必然写进旧号文件（真机事故：老号 3620 变新号 4500，且 refresh_token 是单次轮转票据、覆盖后不可兑回，只能重登）。新证据：STS 响应体确无身份字段，但 refresh_token 是 **JWS**，payload 的 `user_profile` 里带 `account_id`/`principal_id`/`account_name`，`account_id` 是**账号级常量**（同账号多套会话共用）。修法：新增 `codearts.ParseRefreshClaims`（容错，解不出不报错）+ Extra 增三个身份键；优先级改为 **Label → account_id → user_id/domain_id → AK**，删掉 `firstExistingUID`，并加「目标文件属于另一个账号则拒绝写盘」护栏。同账号重登=覆盖自己那条，老文件靠自身 refresh_token 现解 account_id 原地更新（零迁移）。回归 `identity_test.go` + `claims_test.go`（旧 `uid_reuse_test.go` 断言的是被修掉的旧行为，已删除）；4 处变异全部确认变红；`go build && go vet && go test ./...` 55 包全绿。详见 [`docs/决议项.md`](docs/决议项.md) R159 |
| R161 | **CodeArts 渠道支持图片输入：出站保留 text + image_url，模态能力靠「可复现实测 ∪ 静态表」标定**（2026-11-18）：根因是本仓 `internal/codearts/body.go` 的 `textBlocksOnly` 只保留 `type=="text"` 块，图片在出站前被丢弃（R113 的「未覆盖」清单里早有标注）。直连上游 A/B 实测（同账号同模型，仅差 image_url）：`kimi-k3.1-pro` 纯文本 ptok=105、带图 389 且答对 `7319,red` ⇒ 上游本来就支持，是本地丢的。非多模态模型被上游以 `InferHub.001001020.406 not multimodal` 明确拒绝；`glm-5.3` 拒绝而 `glm-5.3-flash` 通过，**不能按名称前缀推断能力**。修法：① `normalizeMessages` → `textAndImageBlocks`，`input_image` 归一成 `image_url`（detail 透传）、空 url 丢弃、audio/file 仍丢，**纯文本形状零变化**；② `modelEntry` 加 `SupportsImages` + `measuredVisionModels`/`measuredNoVisionModels` 两张实测表 + `modelSupportsImages()`，`modelInfos`/`mergeCatalog` 全部接入（R140 口径：上游声明 ∪ 可复现实测）；③ `staticCatalog` 9→16 条，`ContextWindow` 按上游 `defaultLength` 对齐（300000/200000）。实测可识图 4 个（kimi-k3.1-pro/kimi-k3/glm-5.3-flash/deepseek-v4.1-flash），明确拒绝 6 个，`GLM-5.1`/`GLM-5`/`deepseek-v4-flash`/`deepseek-v4-pro` 撞 `TM.000010051` 并发上限属**未定**、不得写死。回归 `vision_test.go` 8 例 + 同步 2 个既有断言；`go test ./...` 全绿（54 包）。详见 [`docs/决议项.md`](docs/决议项.md) R161 |

## 2. 文档索引

| 文档 | 内容 |
|------|------|
| [README.md](README.md) / [DEVELOPMENT.md](DEVELOPMENT.md) | 用户文档 / 开发者文档 |
| [docs/决议项.md](docs/决议项.md) | R1–R171 决议全文（R78/R100/R107/R112 空号；证据链、反例、已知限制） |
| [docs/渠道接入备忘.md](docs/渠道接入备忘.md) | 各渠道协议要点、凭据模型、已知限制与踩坑 |
| [docs/接口参考.md](docs/接口参考.md) | 面板区块规划 + 管理 API 全量清单 |
| [docs/模型降级链定义.md](docs/模型降级链定义.md) | 模型降级链唯一权威定义（R94） |
| [docs/AGENTS-full-20261123.md](docs/AGENTS-full-20261123.md) | 本文件全文快照（升级合并时同步；上一版 20261118） |

> 例外：glm 渠道协议依据**不在本地**——引用一律指向开源仓 [glm2api](https://github.com/ttales430/glm2api)，不要找本地文件。
