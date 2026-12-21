# Environment

- 35B main: OpenRouter `qwen/qwen4-35b-a3b`, provider pinned to `coreweave` (BF16), `allow_fallbacks=false`, `temperature=0`, `seed=46819`, `reasoning: {"effort":"none"}`; reasoning tokens verified 0.
- P2-Plus: OpenRouter `tencent/hy4-flash` pinned to Tencent FP8; `deepseek/deepseek-v4.1-flash-1214` pinned to SiliconFlow FP8; same temperature/seed/reasoning settings.
- P0a: `Qwen/Qwen3.5-4B` official F16, llama.cpp build 10672, 8192 context, `-ub` 128/256/512, cache off.
- P0b: vLLM 0.35.0+rocm101, Python 3.14.11, torch 2.13.0+rocm10.1.0, ROCm gfx1100; official `Qwen/Qwen3-4B`; `--enable-prefix-caching` vs `--disable-prefix-caching`; 16 sources, 104 calls per arm.
- P3 MiniCheck: official `lytang/MiniCheck-Flan-T5-Large`; scores were generated with transformers 4.46.3 / torch 2.13.0+rocm10.0.0 / nltk 3.10.4 on gfx1100; the older three panels were computed in a different environment. Treat `scores_cal.jsonl` as the frozen P3 score snapshot.
- No credentials are included. API re-runs require your own `OPENROUTER_API_KEY` and model weights; This package supports offline re-analysis of the released verification results and selected serving measurements; it does not reproduce every table or the ARC decomposition from source data.
