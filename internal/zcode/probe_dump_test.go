//go:build probe

// probe_dump_test.go 一次性取证探针（-tags probe 才编译；跑完即删，不入库）。
// 目的：抓 client/configs 的真实响应体，确认 builtinModels 数组形态的元素结构。
// 纪律：单发 1 次 GET（只读目录接口）；不打印/落盘任何 token。
package zcode

import (
	"io"
	"net/http"
	"os"
	"testing"

	"wild-work/internal/auth"
)

func TestProbeDumpClientConfigs(t *testing.T) {
	dir := os.Getenv("WILDWORK_AUTHDIR")
	if dir == "" {
		t.Skip("需要 WILDWORK_AUTHDIR 指向账号目录")
	}
	auths, err := auth.LoadZCodeDir(dir)
	if err != nil || len(auths) == 0 {
		t.Fatalf("无 zcode 账号：%v", err)
	}
	a := auths[0]
	c := New()
	req, err := http.NewRequest(http.MethodGet, c.clientConfigsURL(a), nil)
	if err != nil {
		t.Fatal(err)
	}
	req.Header = zcodeHeaders(a, "Bearer "+tokenOf(a), false)
	req.Header.Set("Accept", "application/json")
	resp, err := c.HTTP.Do(req)
	if err != nil {
		t.Fatal(err)
	}
	defer resp.Body.Close()
	raw, _ := io.ReadAll(io.LimitReader(resp.Body, 4<<20))
	out := "/tmp/zcode-client-configs.json"
	if err := os.WriteFile(out, raw, 0o644); err != nil {
		t.Fatal(err)
	}
	t.Logf("HTTP %d，响应 %d 字节，已存 %s", resp.StatusCode, len(raw), out)
}
