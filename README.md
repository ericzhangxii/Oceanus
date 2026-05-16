# Oceanus — Emotional Agent

An LLM agent that maintains a live emotional state — frustration, curiosity, confidence — and uses it to govern its own behavior. The emotions are not cosmetic: they change what the model is told to do, and when thresholds are crossed they trigger hard behavioral shifts.

## Quick start

```bash
pip install -r requirements.txt
# add ANTHROPIC_API_KEY=sk-ant-... to .env
python3 main.py
python3 main.py --failure-rate 0.5   # more failures → more frustration
python3 main.py --failure-rate 0.0   # always succeeds → curiosity-driven run
python3 main.py --seed 99            # different random draw
```

## How it works

### The agent loop (`src/agent.py`)

Each iteration of the loop:

1. Rebuilds the system prompt with the **current emotional state** injected
2. Calls the Claude API with that prompt and the full message history
3. Executes any tool calls the model makes
4. **Classifies each tool result** (failed / novel / redundant / contradictory)
5. Updates the emotional state based on that classification
6. Repeats until the agent calls `finish` or hits `max_steps`

The system prompt is rebuilt from scratch on every step, so the model always sees the freshest emotional state.

### Emotional state (`src/emotions.py`)

Three dimensions, each a float clamped to `[0.0, 1.0]`:

| Dimension | Default | Role |
|-----------|---------|------|
| `frustration` | 0.0 | Tracks repeated failure; drives strategy switching and eventual give-up |
| `curiosity` | 0.5 | Tracks novelty of information; drives exploratory behaviour |
| `confidence` | 0.7 | Tracks consistency of results; drives verification behaviour |

#### Update rules

Each tool result fires one or more update methods:

| Event | frustration | curiosity | confidence |
|-------|------------|-----------|------------|
| Tool fails | +0.20 | — | −0.08 |
| Tool succeeds (any) | −0.15 | — | +0.08 |
| Result is **novel** | — | +0.20 | — |
| Result is **redundant** | +0.05 | −0.10 | — |
| Result is **contradictory** | — | +0.15 | −0.12 |

On success, `consecutive_failures` resets to zero. On failure, it increments. The counter feeds into the behavioural thresholds below.

#### Behavioural thresholds

Four boolean properties gate behavioural guidance injected into the system prompt:

| Property | Condition | Guidance injected |
|----------|-----------|-------------------|
| `should_switch_strategy` | `frustration > 0.65` or `consecutive_failures ≥ 3` | "Try a meaningfully different approach instead of repeating what failed." |
| `should_explore_tangents` | `curiosity > 0.75` | "Investigating unexpected angles is appropriate." |
| `should_verify_carefully` | `confidence < 0.35` | "Double-check information before building on it." |
| `should_give_up` | `frustration > 0.85` AND `consecutive_failures ≥ 4` | "Report partial findings now rather than continuing to fail." |

`should_give_up` overrides `should_switch_strategy` — the ALERT fires instead of the softer NOTE.

### Prompt injection (`src/prompts.py`)

`build_system_prompt(state)` composes a static base prompt with an `<emotional_state>` XML block appended. The block contains the raw numeric values with inline labels at thresholds, followed by any active guidance lines. Example at high frustration and high curiosity:

```
<emotional_state>
  frustration: 0.72  # HIGH — try a different approach
  curiosity:   0.81  # HIGH — follow interesting tangents
  confidence:  0.64  # normal
</emotional_state>

NOTE: You are frustrated. Try a meaningfully different search strategy instead of repeating what already failed.
NOTE: High curiosity. Investigating unexpected angles is appropriate.
```

The model reads this as part of its instructions on every turn and adjusts its tool-call strategy accordingly.

### Tools and result classification (`src/tools.py`)

The demo uses four tools:

| Tool | Effect on emotion |
|------|-------------------|
| `search(query)` | Classified as failed / novel / redundant / contradictory based on knowledge base lookup |
| `take_note(title, content)` | Plain success — frustration decreases, confidence rises |
| `list_notes()` | Plain success |
| `finish(answer)` | Plain success; terminates the loop |

`search` drives almost all emotional movement. The `SimulatedSearchEngine` maintains a set of already-seen entry keys; returning the same entry a second time marks the result redundant. Entries flagged `contradictory=True` in the knowledge base always trigger `on_contradiction()` when found.

The `failure_rate` parameter (default 0.30) gives each search a random chance of returning empty — the primary source of frustration.

## File map

```
src/
  emotions.py   EmotionalState dataclass — all update logic and prompt generation
  tools.py      Knowledge base, SimulatedSearchEngine, ToolSet, ToolResult, TOOL_SCHEMAS
  prompts.py    build_system_prompt() — composes base prompt + emotional state block
  agent.py      EmotionalAgent — the main loop and tool execution
main.py         CLI entry point (argparse)
requirements.txt
```

## Tuning

| Parameter | Where | Effect |
|-----------|-------|--------|
| `failure_rate` | `main.py --failure-rate` | Controls frustration pressure (0.0 = no failures, 1.0 = always fails) |
| `seed` | `main.py --seed` | Fixes the random draw for reproducible runs |
| `max_steps` | `EmotionalAgent(max_steps=...)` | Hard cap on API calls |
| Update deltas | `src/emotions.py` | How fast each dimension responds to events |
| Threshold values | `src/emotions.py` properties | When behavioural guidance fires |
| Guidance text | `src/emotions.py to_prompt_block()` | What the model is told at each threshold |

## Extending to real tools

The demo uses a simulated knowledge base. To connect real tools (web search, code execution, etc.), replace `ToolSet.execute()` and `TOOL_SCHEMAS` in `src/tools.py`. The only contract the agent loop requires is that each tool call returns a `ToolResult` with `success`, `novel`, `redundant`, and `contradictory` flags set appropriately — the emotional update logic is entirely in the agent, not in the tools themselves.
