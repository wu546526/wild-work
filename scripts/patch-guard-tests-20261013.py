#!/usr/bin/env python3
# 向 tests/test-agent-guard-rules.mjs 追加「纯只读管道豁免」回归测试（2026-10-13）。
import sys

SRC = "/Users/wdl-ai/projects/pi-extensions/tests/test-agent-guard-rules.mjs"

with open(SRC, encoding="utf-8") as f:
    text = f.read()

old = """  check("拦 os.remove 删除", blocked("bash", { command: `python3 -c "import os; os.remove('/tmp/x')"` })?.id === "exec-interpreter");
}
"""

new = """  check("拦 os.remove 删除", blocked("bash", { command: `python3 -c "import os; os.remove('/tmp/x')"` })?.id === "exec-interpreter");

  // ── 纯只读管道豁免（2026-10-13 主人拍板：cat <protected> | python3 -c 纯格式化放行）──
  // 放行：2026-10-13 实测误拦原案（cat settings.json 管道进 python3 -c 纯格式化）
  check("放 cat settings.json | python3 -c 纯格式化（误拦原案）", blocked("bash", { command: "cat ~/.pi/agent/settings.json 2>/dev/null | python3 -c \\"import json,sys; d=json.load(sys.stdin); print(json.dumps(d.get('env',{}))[:400])\\"" }) === null);
  // 放行：绝对路径同案
  check("放 cat 绝对路径 settings.json | python3 -c", blocked("bash", { command: `cat ${HOME}/.pi/agent/settings.json | python3 -c "import json,sys; json.load(sys.stdin)"` }) === null);
  // 仍拦：解释器体内直接提及受保护路径（open+write）
  check("拦 体内 open settings.json", blocked("bash", { command: `python3 -c "open('${HOME}/.pi/agent/settings.json').write('x')"` })?.id === "bash-protected-writes");
  // 仍拦（旧洞修复）：体内 ~ 形态提及非 AGENTS/settings 的受保护路径——旧硬编码只认两个文件，此形态此前完全绕过
  check("拦 体内 open l2-grants.jsonl（~ 形态，旧洞）", blocked("bash", { command: `python3 -c "open('~/.pi/agent/l2-grants.jsonl','a').write('x')"` })?.block === true);
  // 仍拦：体内写指标（open w 模式），即使命令含读位路径
  check("拦 体内 open w 模式", blocked("bash", { command: `cat ~/.pi/agent/settings.json | python3 -c "open('x','w').write('payload')"` })?.id === "bash-protected-writes");
  // 仍拦：读位伪装——同名路径第二处出现在重定向目标位
  check("拦 读位伪装重定向", blocked("bash", { command: `cat ~/.pi/agent/settings.json | python3 -c "print(1)" > ~/.pi/agent/settings.json` })?.block === true);
}
"""

n = text.count(old)
if n != 1:
    sys.exit("FAIL: 测试锚点出现 " + str(n) + " 次（期望 1），中止")
text = text.replace(old, new)

with open(SRC, "w", encoding="utf-8") as f:
    f.write(text)
print("TEST_PATCH_OK")
