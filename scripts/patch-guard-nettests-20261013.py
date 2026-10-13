#!/usr/bin/env python3
# 修正 2 个过期测试断言：1.7② 回环豁免（整改方案拍板项 2）生效后，
# 127.0.0.1/::1/localhost 的敏感端口访问属合法形态应放行（NET-LOOPBACK-ALLOW 留痕），
# 原断言仍期望拦截 → 与已拍板行为矛盾（2026-10-13 发现，非本次放宽引入）。
import sys

SRC = "/Users/wdl-ai/projects/pi-extensions/tests/test-agent-guard-rules.mjs"

with open(SRC, encoding="utf-8") as f:
    text = f.read()

old = '''  check("拦 localhost + 5432", netBlock(`curl http://localhost:5432/`)?.id === "net-sensitive-target");
  check("拦 127.0.0.1 + 27017", netBlock(`curl 127.0.0.1:27017`)?.id === "net-sensitive-target");'''
new = '''  // 1.7② 回环豁免（整改方案拍板项 2）：本机回环敏感端口访问放行（NET-LOOPBACK-ALLOW 留痕），
  // 2026-10-13 断言对齐已拍板行为（原「拦」断言为豁免落地前的过期预期）
  check("放 localhost + 5432（1.7② 回环豁免）", netBlock(`curl http://localhost:5432/`) === null);
  check("放 127.0.0.1 + 27017（1.7② 回环豁免）", netBlock(`curl 127.0.0.1:27017`) === null);'''

n = text.count(old)
if n != 1:
    sys.exit("FAIL: 锚点出现 " + str(n) + " 次，中止")
text = text.replace(old, new)
with open(SRC, "w", encoding="utf-8") as f:
    f.write(text)
print("NETTEST_FIX_OK")
