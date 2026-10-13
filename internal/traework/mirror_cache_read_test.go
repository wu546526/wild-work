package traework

import (
	"encoding/json"
	"testing"
)

// mirrorCacheReadToOpenAI 回归（2026-10-13）：pi 的 parseChunkUsage 只认
// prompt_tokens_details.cached_tokens，SOLO 上游只报 cache_read_input_tokens →
// traecode 渠道族 cacheRead 恒 0。镜像后 OpenAI 口径客户端可见命中数。
func TestMirrorCacheReadToOpenAI(t *testing.T) {
	t.Run("anthropic字段镜像为openai字段", func(t *testing.T) {
		u := map[string]any{
			"prompt_tokens":           float64(1531),
			"cache_read_input_tokens": float64(1472),
		}
		mirrorCacheReadToOpenAI(u)
		d, ok := u["prompt_tokens_details"].(map[string]any)
		if !ok {
			t.Fatalf("prompt_tokens_details 未创建: %v", u)
		}
		if d["cached_tokens"] != float64(1472) {
			t.Fatalf("cached_tokens = %v, want 1472", d["cached_tokens"])
		}
		// 原字段保留
		if u["cache_read_input_tokens"] != float64(1472) {
			t.Fatalf("原字段被改: %v", u["cache_read_input_tokens"])
		}
	})

	t.Run("已有cached_tokens不覆盖", func(t *testing.T) {
		u := map[string]any{
			"cache_read_input_tokens": float64(1472),
			"prompt_tokens_details":   map[string]any{"cached_tokens": float64(99)},
		}
		mirrorCacheReadToOpenAI(u)
		d := u["prompt_tokens_details"].(map[string]any)
		if d["cached_tokens"] != float64(99) {
			t.Fatalf("已有值被覆盖: %v", d["cached_tokens"])
		}
	})

	t.Run("无cache_read字段不动", func(t *testing.T) {
		u := map[string]any{"prompt_tokens": float64(100)}
		mirrorCacheReadToOpenAI(u)
		if _, exists := u["prompt_tokens_details"]; exists {
			t.Fatalf("不应创建 details: %v", u)
		}
	})

	t.Run("nil安全", func(t *testing.T) {
		mirrorCacheReadToOpenAI(nil) // 不 panic 即通过
	})

	t.Run("流式帧端到端JSON", func(t *testing.T) {
		// 模拟上游 token_usage 原文 → 镜像 → 客户端可解析
		raw := `{"prompt_tokens":1531,"cache_read_input_tokens":1472,"completion_tokens":10}`
		var usage map[string]any
		if err := json.Unmarshal([]byte(raw), &usage); err != nil {
			t.Fatal(err)
		}
		mirrorCacheReadToOpenAI(usage)
		out, _ := json.Marshal(usage)
		var back map[string]any
		if err := json.Unmarshal(out, &back); err != nil {
			t.Fatal(err)
		}
		details, ok := back["prompt_tokens_details"].(map[string]any)
		if !ok || details["cached_tokens"] != float64(1472) {
			t.Fatalf("端到端镜像失败: %s", out)
		}
	})
}
