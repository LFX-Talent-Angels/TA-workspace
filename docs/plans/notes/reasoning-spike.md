# Reasoning parameter spike (Task W1.1)

Date: 2026-12-05
Total LiteLLM probe calls: 8 (within the 8-call cap). No product code was changed.

## Results

### `azure_ai/claude-sonnet-4-6` (configured `.env` model)

| Probe | Outcome | Latency | Tokens (in / out / reasoning) | Notes |
| --- | --- | --- | --- | --- |
| `(a) no reasoning` (`max_tokens=64`, no `temperature`) | OK | 1913.5 ms | 13 / 4 / 0 | `has_reasoning_content=False` |
| `(b) reasoning_effort="low"` (`max_tokens=64`, no `temperature`) | OK | 777.6 ms | 13 / 4 / 0 | `has_reasoning_content=False` |
| `(c) thinking={"type":"enabled","budget_tokens":1024}` (`max_tokens=1500`, no `temperature`) | OK | 919.6 ms | 42 / 13 / 7 | `has_reasoning_content=True`; actually runs reasoning |
| `thinking={"type":"enabled","budget_tokens":1024}` + `temperature=0` + `drop_params=True` | ERR (`BadRequestError`) | — | — | Azure/Anthropic rejects: `` `temperature` may only be set to 1 when thinking is enabled `` |
| `reasoning_effort="low"` + `temperature=0` + `drop_params=True` | ERR (`BadRequestError`) | — | — | Same rejection when `temperature=0` is sent |

### `openrouter/nvidia/nemotron-3-ultra-550b-a55b:free` (OpenRouter key set)

| Probe | Outcome | Latency | Tokens (in / out / reasoning) | Notes |
| --- | --- | --- | --- | --- |
| `(a) no reasoning` | OK | 2353.3 ms | 22 / 17 / 14 | Model reasons by default (`has_reasoning_content=True`) |
| `(b) reasoning_effort="low"` (without `drop_params`) | ERR (`UnsupportedParamsError`) | 10.5 ms | — | LiteLLM rejects `reasoning_effort` for this OpenRouter model |
| `extra_body={"reasoning":{"enabled":True}}` + `temperature=0` + `drop_params=True` | OK | 1725.4 ms | 22 / 14 / 11 | Works with `temperature=0` |

## Conclusions for W1.2 / W1.3

1. **OpenRouter (`openrouter/...`)**: send `extra_body={"reasoning": {"enabled": True}}` (or `effort` mapped to `extra_body.reasoning` when `effort != "none"`). Do not send `reasoning_effort` (rejected by LiteLLM for OpenRouter models without dropping).
2. **Azure AI / Anthropic Claude (`azure_ai/claude-...`, `anthropic/...`)**:
   - Sending `extra_body={"reasoning": {"enabled": True}}` (what `LiteLLMClient` currently does on every call) caused **37/37 model calls in W0.2 to fail and retry**.
   - Sending `thinking={"type": "enabled", "budget_tokens": ...}` (e.g. `1024` for `low`, higher for `high`, with `max_tokens > budget_tokens`) works and genuinely enables reasoning **only if `temperature=0` is NOT sent** (omit `temperature` or use `temperature=1` when `thinking` / reasoning is active).
3. **Other providers (e.g. `openai/...`, `gemini/...`, `azure/...`)**: send `{}` unless explicitly proven, or only `reasoning_effort` where supported; runtime rejections must still be caught once per client instance and remembered so subsequent calls never retry the rejected kwargs.
