import anthropic

from .emotions import EmotionalState
from .prompts import build_system_prompt
from .tools import ToolResult, ToolSet, TOOL_SCHEMAS

_DIM_WIDTH = 60


class EmotionalAgent:
    def __init__(
        self,
        task: str,
        model: str = "claude-sonnet-4-6",
        failure_rate: float = 0.30,
        seed: int = 42,
        max_steps: int = 40,
        verbose: bool = True,
    ):
        self.task = task
        self.model = model
        self.max_steps = max_steps
        self.verbose = verbose
        self.emotions = EmotionalState()
        self.tools = ToolSet(failure_rate=failure_rate, seed=seed)
        self.client = anthropic.Anthropic()
        self.messages: list[dict] = []
        self.step = 0

    def _log(self, *args, **kwargs):
        if self.verbose:
            print(*args, **kwargs)

    def _bar(self, value: float, width: int = 20) -> str:
        filled = round(value * width)
        return "[" + "█" * filled + "·" * (width - filled) + f"] {value:.2f}"

    def _print_state(self):
        e = self.emotions
        self._log(
            f"  😤 frustration {self._bar(e.frustration)}  "
            f"🔍 curiosity {self._bar(e.curiosity)}  "
            f"💪 confidence {self._bar(e.confidence)}"
        )

    def run(self) -> str:
        self._log("=" * _DIM_WIDTH)
        self._log(f"TASK: {self.task}")
        self._log("=" * _DIM_WIDTH)
        self._log("Initial emotional state:")
        self._print_state()

        self.messages = [{"role": "user", "content": self.task}]

        while self.step < self.max_steps and not self.tools.is_finished:
            self.step += 1
            self._log(f"\n{'─' * _DIM_WIDTH}")
            self._log(f"Step {self.step}")
            self._print_state()

            response = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                system=build_system_prompt(self.emotions),
                tools=TOOL_SCHEMAS,
                messages=self.messages,
            )

            self.messages.append({"role": "assistant", "content": response.content})

            tool_results = []
            for block in response.content:
                if block.type == "text" and block.text.strip():
                    self._log(f"\nAgent: {block.text.strip()}")
                elif block.type == "tool_use":
                    result = self._execute_tool(block.name, block.input)
                    tool_results.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": result.content,
                        }
                    )

            if tool_results:
                self.messages.append({"role": "user", "content": tool_results})

            if response.stop_reason == "end_turn" and not tool_results:
                self._log("\nAgent stopped without calling finish.")
                break

        self._log(f"\n{'=' * _DIM_WIDTH}")
        self._log("FINAL EMOTIONAL STATE:")
        self._print_state()

        answer = self.tools.final_answer or "Task incomplete — agent did not call finish."
        self._log(f"\nANSWER:\n{answer}")
        self._log("=" * _DIM_WIDTH)
        return answer

    def _execute_tool(self, name: str, tool_input: dict) -> ToolResult:
        args_display = ", ".join(f"{k}={repr(v)[:60]}" for k, v in tool_input.items())
        self._log(f"\n  → {name}({args_display})")

        result = self.tools.execute(name, tool_input)

        if not result.success:
            self.emotions.on_failure()
            tag = "FAILED"
        else:
            self.emotions.on_success()
            if result.novel:
                self.emotions.on_novel_info()
                tag = "novel"
            elif result.redundant:
                self.emotions.on_redundant_info()
                tag = "redundant"
            elif result.contradictory:
                self.emotions.on_contradiction()
                tag = "contradictory"
            else:
                tag = "ok"

        preview = result.content[:120].replace("\n", " ")
        self._log(f"  ← [{tag}] {preview}{'...' if len(result.content) > 120 else ''}")
        self._print_state()

        return result


