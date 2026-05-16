from dataclasses import dataclass


@dataclass
class EmotionalState:
    frustration: float = 0.0
    curiosity: float = 0.5
    confidence: float = 0.7
    consecutive_failures: int = 0
    total_steps: int = 0

    def on_success(self):
        self.consecutive_failures = 0
        self.total_steps += 1
        self.frustration = max(0.0, self.frustration - 0.15)
        self.confidence = min(1.0, self.confidence + 0.08)

    def on_failure(self):
        self.consecutive_failures += 1
        self.total_steps += 1
        self.frustration = min(1.0, self.frustration + 0.20)
        self.confidence = max(0.0, self.confidence - 0.08)

    def on_novel_info(self):
        self.curiosity = min(1.0, self.curiosity + 0.20)

    def on_redundant_info(self):
        self.curiosity = max(0.0, self.curiosity - 0.10)
        self.frustration = min(1.0, self.frustration + 0.05)

    def on_contradiction(self):
        self.curiosity = min(1.0, self.curiosity + 0.15)
        self.confidence = max(0.0, self.confidence - 0.12)

    @property
    def should_switch_strategy(self) -> bool:
        return self.consecutive_failures >= 3 or self.frustration > 0.65

    @property
    def should_explore_tangents(self) -> bool:
        return self.curiosity > 0.75

    @property
    def should_verify_carefully(self) -> bool:
        return self.confidence < 0.35

    @property
    def should_give_up(self) -> bool:
        return self.frustration > 0.85 and self.consecutive_failures >= 4

    def _label(self, v: float) -> str:
        if v > 0.7:
            return "HIGH"
        if v > 0.4:
            return "moderate"
        return "low"

    def describe(self) -> str:
        return (
            f"frustration={self.frustration:.2f}({self._label(self.frustration)}) "
            f"curiosity={self.curiosity:.2f}({self._label(self.curiosity)}) "
            f"confidence={self.confidence:.2f}({self._label(self.confidence)})"
        )

    def to_prompt_block(self) -> str:
        lines = [
            "<emotional_state>",
            f"  frustration: {self.frustration:.2f}  # {'HIGH — try a different approach' if self.frustration > 0.5 else 'normal'}",
            f"  curiosity:   {self.curiosity:.2f}  # {'HIGH — follow interesting tangents' if self.curiosity > 0.7 else 'normal'}",
            f"  confidence:  {self.confidence:.2f}  # {'LOW — verify carefully before proceeding' if self.confidence < 0.4 else 'normal'}",
            "</emotional_state>",
        ]

        guidance = []
        if self.should_give_up:
            guidance.append(
                "ALERT: Frustration is critically high after repeated failures. "
                "Report partial findings now rather than continuing to fail."
            )
        elif self.should_switch_strategy:
            guidance.append(
                "NOTE: You are frustrated. Try a meaningfully different search strategy "
                "instead of repeating what already failed."
            )
        if self.should_explore_tangents:
            guidance.append(
                "NOTE: High curiosity. Investigating unexpected angles is appropriate."
            )
        if self.should_verify_carefully:
            guidance.append(
                "NOTE: Low confidence. Double-check information before building on it."
            )

        if guidance:
            lines.append("")
            lines.extend(guidance)

        return "\n".join(lines)
