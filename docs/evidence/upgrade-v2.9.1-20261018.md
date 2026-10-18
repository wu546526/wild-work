# wild-work 升级 v2.8.0 → v2.9.1 验收证据（2026-10-18）

## 升级动作
- 合并上游 128 提交（v2.9.1）× 本地 52 提交，干净 merge a7486f4（脏中间提交已重建清理，backup/dirty-history-20261018 留档）
- 冲突裁定 3 文件：AGENTS.md 保留本机 31 行索引精简版（决议范围 R1–R97、快照指针 20261018）；docs/决议项.md 取上游 R1–R96 + 本机 R72 改号 R97（跨仓重号）；internal/oczen/free.go 保留 jev-1.13-free（远程增量经核实已在本地 fork）
- 新增 docs/AGENTS-full-20261018.md 全文快照 + .gitignore 白名单
- 构建：go build/vet/test 全绿（go1.25.1）；产物 dist/wild-work-darwin + 根目录运行位 + dist/wild-work.exe（PE32+，红线 0 履行）
- 服务：launchd kickstart 重启，新 PID 加载账号正常（qodercn 0→1 佐证新版生效），/v1/models 401 鉴权拦截=服务正常

## 附带完成
- auto 守护 [R98] MERGE_HEAD 防护（pi-system-archive scripts 三副本 md5 一致，CHANGELOG 20261018-F + evidence-r98-mergewall.md）
- 本机推送实测：keychain 凭证链通（ACL 已授权）但 wu546526 无 rockswang/wild-work push 权限（403）→ 主人拍板 A 档：本机维持「上游消费+本地定制」模式不推送

## UI 自检截图
- upgrade-v2.9.1-panel-20261018.png：v2.9.1 面板（127.0.0.1:7863）登录页正常渲染，18+2 渠道按钮齐全（含新增 MiniMax/LobsterAI/ZCode/Gemini/CodeArts/自定义模型），前端静态资源服务正常
- 受限说明：深层面板页需 admin_password 登录，本截图仅覆盖未登录可见面；功能级验收以 build/vet/test + 服务日志为准

## 遗留
- audit-guard R4-launchd-mutation 误报（bootout→长间隔→bootstrap 被 5 分钟窗口拆散）修法待拍板
- auto 守护 REBASE 进行中状态未防护（同型风险，待踩到再补）
