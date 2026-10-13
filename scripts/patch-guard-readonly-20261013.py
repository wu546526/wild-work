#!/usr/bin/env python3
# agent-guard-rules.mjs 放宽补丁（2026-10-13 主人拍板）：
# 解释器分支「提及受保护路径就拦」→ 纯只读管道形态放行（isReadOnlyProtectedPipeline）。
# 精确子串替换，找不到目标即报错退出，不静默。改完由 pi-extensions sync.sh 部署。
import sys

SRC = "/Users/wdl-ai/projects/pi-extensions/extensions/lib/agent-guard-rules.mjs"

with open(SRC, encoding="utf-8") as f:
    text = f.read()

# ── 替换 1：在 PROTECTED_PATH_ALT .join("|") 后插入豁免判定函数 ──
old1 = '  .join("|");\n'
new1 = '''  .join("|");

// ── 纯只读管道豁免（2026-10-13，主人拍板放宽）──────────────────────────────
// 背景：解释器分支「命令文本提及受保护路径就拦」把 `cat <protected> | python3 -c
// 'json.load(stdin)+print'` 这类纯只读格式化也拦了（实测误拦，绕路多耗 3 轮）。
// 豁免判据（全部满足才放行，任一不满足维持原拦截，安全默认不变）：
//   ① 候选集含受保护路径的 ~ 简写形态（顺带修旧洞：旧硬编码只认 AGENTS/settings
//     的 ~ 形态，体内 `open('~/.pi/agent/l2-grants.jsonl','a')` 此前完全绕过）；
//   ② -c/-e 引号体内不提及任何受保护路径、且无写指标
//     （write/unlink/rename/truncate/shutil/os.system/subprocess/open(...,'w')）；
//   ③ 引号体提不出来（引号不成对）→ 保守拦；
//   ④ 受保护路径每一次出现都位于只读命令参数位（cat/grep/… 的文件参数），
//     且间隙不含重定向/管道符（防 `cat x > <protected>` 借读位伪装）。
const _READ_CMD = String.raw`\\b(?:cat|head|tail|grep|egrep|fgrep|rg|awk|sed|wc|jq|diff|less|more|nl|cut|sort|uniq|strings|file)\\b`;
const _WRITE_HINT = /\\b(?:write|unlink|rename|truncate|shutil|os\\.system|os\\.popen|subprocess)\\b|\\bopen\\s*\\([^)]*['"][wax]\\b/;
function _protectedCandidates() {
  const tilde = PROTECTED_WRITES
    .filter((p) => p.startsWith(_HOME_PREFIX))
    .map((p) => "~/".concat(p.slice(_HOME_PREFIX.length)));
  return [...PROTECTED_WRITES, ...tilde];
}
function protectedMentionAny(cmd) {
  return _protectedCandidates().some((p) => cmd.includes(p));
}
function isReadOnlyProtectedPipeline(cmd) {
  const hit = _protectedCandidates().filter((p) => cmd.includes(p));
  if (hit.length === 0) return false;
  // ②③ 解释器引号体检查（体内提及受保护路径或含写指标 → 拦）
  const bodies = [...cmd.matchAll(/(?:^|\\s)-{1,2}[ce]\\s*(["'])([\\s\\S]*?)\\1/g)].map((m) => m[2]);
  if (bodies.length === 0) return false;
  for (const b of bodies) {
    if (hit.some((p) => b.includes(p))) return false;
    if (_WRITE_HINT.test(b)) return false;
  }
  // ④ 每处提及都必须是「只读命令 ... <path>」形态；消解后不允许残留
  let rest = cmd;
  for (const p of hit) {
    const esc = p.replace(/[.*+?${}()|[\\]\\\\]/g, "\\\\$&");
    const re = new RegExp(_READ_CMD + "[^|;&<>]*?" + esc);
    let consumed = false;
    let m;
    while ((m = re.exec(rest)) !== null) {
      rest = rest.slice(0, m.index) + "\\u0000".repeat(m[0].length);
      consumed = true;
    }
    if (!consumed || rest.includes(p)) return false;
  }
  return true;
}
'''

# ── 替换 2：解释器 case 接入豁免 ──
old2 = '''      case "python": case "python3": case "node": case "deno": case "perl": case "ruby":
        // 解释器一行执行（-c/-e）：exec-interpreter 规则带 isSafeDataProcessing 豁免
        // （不匹配 EXEC_DANGER 即视为"数据处理"），而写治理层文件恰好不触发那些危险词。
        // 取舍：只要命令文本提及受保护路径就拦（terminate:false 可授权）。
        //   agent 无需用解释器碰治理层文件——读用 read/cat/grep（不被拦），写走主人执行或建卡。
        // 例：python3 -c "open('<protected>','a').write('x')" → 拦
        if (flags.some((f) => /^-[a-z]*[ce]/.test(f))) {
          if (PROTECTED_WRITES.some((b) => c.includes(b)) || /~\\/\\.pi\\/agent\\/(AGENTS\\.md|settings\\.json)/.test(c)) {
            return true;
          }
        }
        break;
'''
new2 = '''      case "python": case "python3": case "node": case "deno": case "perl": case "ruby":
        // 解释器一行执行（-c/-e）：exec-interpreter 规则带 isSafeDataProcessing 豁免
        // （不匹配 EXEC_DANGER 即视为"数据处理"），而写治理层文件恰好不触发那些危险词。
        // 取舍：命令文本提及受保护路径默认拦（terminate:false 可授权）；2026-10-13 起
        //   「纯只读管道」形态放行（isReadOnlyProtectedPipeline，主人拍板）——
        //   cat/grep 等把受保护文件送进解释器做纯格式化不再误拦（判据见函数注释）。
        // 例：python3 -c "open('<protected>','a').write('x')" → 拦（体内提及/写指标）
        //     cat <protected> | python3 -c 'json.load(sys.stdin)' → 放行
        if (protectedMentionAny(c) && flags.some((f) => /^-[a-z]*[ce]/.test(f))) {
          if (!isReadOnlyProtectedPipeline(c)) return true;
        }
        break;
'''

edits = [(old1, new1, "helper 插入"), (old2, new2, "解释器 case 接入")]
for old, new, label in edits:
    n = text.count(old)
    if n != 1:
        sys.exit("FAIL [" + label + "]: 目标出现 " + str(n) + " 次（期望 1），中止不写入")
    text = text.replace(old, new)

with open(SRC, "w", encoding="utf-8") as f:
    f.write(text)
print("PATCH_OK: 2 处替换完成")
