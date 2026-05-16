import random
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ToolResult:
    content: str
    success: bool
    novel: bool = False
    redundant: bool = False
    contradictory: bool = False


@dataclass
class KBEntry:
    title: str
    content: str
    tags: list[str]
    contradictory: bool = False


KNOWLEDGE_BASE: dict[str, KBEntry] = {
    "fermi_overview": KBEntry(
        title="The Fermi Paradox",
        content=(
            "The Fermi Paradox describes the apparent contradiction between high estimates "
            "for the prevalence of extraterrestrial civilizations and the complete lack of "
            "evidence for them. Enrico Fermi famously asked 'Where is everybody?' The Drake "
            "Equation suggests millions of technological civilizations should exist in the "
            "Milky Way alone, yet we have detected none despite decades of searching."
        ),
        tags=["fermi", "paradox", "overview", "drake", "equation"],
    ),
    "great_filter": KBEntry(
        title="The Great Filter",
        content=(
            "Robin Hanson's Great Filter hypothesis argues that somewhere on the path from "
            "simple chemistry to space-colonizing civilization, there is an extremely "
            "improbable step. The crucial question: is this filter behind us (making us "
            "rare survivors) or ahead of us (meaning extinction awaits)? Finding simple life "
            "on Mars would be alarming — it would suggest the filter lies ahead."
        ),
        tags=["great filter", "hanson", "filter", "mars", "extinction"],
    ),
    "dark_forest": KBEntry(
        title="The Dark Forest Theory",
        content=(
            "Liu Cixin's Dark Forest theory: the universe is a dark forest where every "
            "civilization is a silent hunter. Resources are finite, communication is slow, "
            "and chains of suspicion mean any detected civilization is a potential existential "
            "threat. The rational strategy is to destroy others before they can destroy you. "
            "This arms race of preemptive silence and strikes explains cosmic quiet. Critics "
            "argue cooperative solutions should be stable and that not all civilizations need "
            "be hostile."
        ),
        tags=["dark forest", "liu cixin", "three body", "game theory", "silence"],
    ),
    "rare_earth": KBEntry(
        title="The Rare Earth Hypothesis",
        content=(
            "Ward and Brownlee argue in 'Rare Earth' (2000) that complex multicellular life "
            "requires an extraordinarily unlikely set of conditions: the right type of star, "
            "position in the galactic habitable zone, a large moon stabilizing axial tilt, "
            "Jupiter shielding from asteroid impacts, plate tectonics recycling carbon, and "
            "long-term climate stability. Microbial life may be common; complex life may be "
            "nearly unique."
        ),
        tags=["rare earth", "ward", "brownlee", "complex life", "moon", "jupiter"],
    ),
    "zoo_hypothesis": KBEntry(
        title="The Zoo Hypothesis",
        content=(
            "John Ball (1973) proposed that advanced civilizations deliberately avoid "
            "interfering with Earth, preserving us like a nature reserve or zoo. A variant "
            "is the 'Planetarium Hypothesis' — aliens constructed a false sky to make us "
            "think the universe is empty. Both require all civilizations to coordinate their "
            "silence, which faces a 'rogue civilization' problem: why would every single "
            "civilization comply?"
        ),
        tags=["zoo", "ball", "planetarium", "contact", "non-interference"],
    ),
    "transcension": KBEntry(
        title="The Transcension Hypothesis",
        content=(
            "John Smart argues that rather than expanding outward across stars, advanced "
            "civilizations invariably turn inward — toward miniaturized, localized, high-density "
            "computation and experience. This 'transcension' into inner space makes them "
            "undetectable via traditional SETI methods. The hypothesis predicts black holes "
            "may be the destination of advanced civilizations, as they offer maximum "
            "computational density."
        ),
        tags=["transcension", "smart", "inner space", "computation", "black hole"],
    ),
    "aestivation": KBEntry(
        title="The Aestivation Hypothesis",
        content=(
            "Sandberg, Drexler, and Ord (2017) propose that advanced civilizations hibernate "
            "('aestivate') and defer computation to the far future, when the universe is "
            "cooler. Because computation efficiency scales with temperature, a civilization "
            "that waits trillions of years gains exponentially more processing. We see an "
            "empty universe because everyone is dormant, waiting for cosmic cooling."
        ),
        tags=["aestivation", "sandberg", "drexler", "computation", "temperature", "future"],
    ),
    "seti_limits": KBEntry(
        title="Limits of SETI Searches",
        content=(
            "SETI has searched only a tiny fraction of parameter space: a small number of "
            "star systems, a narrow band of frequencies, and a limited range of signal types. "
            "The Wow! signal (1977) remains unexplained. Critically, SETI assumes radio or "
            "laser communication — but advanced civilizations might use neutrinos, "
            "gravitational waves, or quantum channels we cannot yet detect. The absence of "
            "evidence is weak evidence of absence given these limitations."
        ),
        tags=["seti", "search", "wow signal", "radio", "limits", "frequency"],
    ),
    "berserker": KBEntry(
        title="The Berserker Hypothesis",
        content=(
            "Inspired by Fred Saberhagen's fiction: self-replicating Von Neumann probes "
            "programmed to destroy any life they detect. A single civilization that launched "
            "berserkers could sterilize the galaxy within tens of millions of years. The "
            "silence could mean berserkers already eliminated everyone — or are watching us, "
            "waiting for signs of technological threat. A dark variant of the Great Filter."
        ),
        tags=["berserker", "saberhagen", "von neumann", "probes", "self-replicating"],
    ),
    "interstellar_difficulty": KBEntry(
        title="The Practical Difficulty of Interstellar Travel",
        content=(
            "Even at 1% of light speed, crossing the Milky Way takes 10 million years. "
            "The energy required is staggering. However, self-replicating Von Neumann probes "
            "could colonize the entire galaxy within 10 million years at modest speeds — "
            "yet we see no evidence of them. This makes the silence all the more puzzling: "
            "the galaxy should be colonized by now if anyone started even 100 million years ago."
        ),
        tags=["travel", "interstellar", "von neumann", "colonization", "energy"],
    ),
    "great_filter_debate": KBEntry(
        title="The Great Filter: Disputed Evidence",
        content=(
            "CONTRADICTING VIEW: Some astrobiologists dispute that the Great Filter is "
            "necessarily a single bottleneck. The discovery of extremophiles on Earth "
            "suggests life arises easily under harsh conditions — potentially pushing the "
            "filter forward (bad news for humanity). But others argue the Cambrian explosion's "
            "uniqueness makes complex life the filter. No consensus exists. The filter could "
            "be distributed across many small improbabilities rather than one dramatic barrier."
        ),
        tags=["great filter", "extremophiles", "cambrian", "debate", "astrobiologist"],
        contradictory=True,
    ),
    "simulation": KBEntry(
        title="The Simulation Hypothesis",
        content=(
            "If we inhabit a simulation, the Fermi Paradox dissolves: the simulators simply "
            "did not populate the universe with other civilizations. Bostrom's trilemma "
            "argues one of three things must be true: civilizations go extinct before "
            "simulating ancestors, they choose not to run simulations, or we are likely "
            "simulated. Connection to Fermi is speculative but philosophically significant — "
            "it reframes the question from astronomy to metaphysics."
        ),
        tags=["simulation", "bostrom", "virtual", "metaphysics"],
    ),
}

TOOL_SCHEMAS = [
    {
        "name": "search",
        "description": (
            "Search for information on a topic. Returns relevant findings. "
            "May return empty results — this is normal. Try different search terms if stuck."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "The search query"},
            },
            "required": ["query"],
        },
    },
    {
        "name": "take_note",
        "description": "Save an important finding or insight for later reference.",
        "input_schema": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Short title for the note"},
                "content": {"type": "string", "description": "The note content"},
            },
            "required": ["title", "content"],
        },
    },
    {
        "name": "list_notes",
        "description": "List all saved notes to review what you have found so far.",
        "input_schema": {
            "type": "object",
            "properties": {},
        },
    },
    {
        "name": "finish",
        "description": "Submit your final synthesized answer and complete the task.",
        "input_schema": {
            "type": "object",
            "properties": {
                "answer": {
                    "type": "string",
                    "description": "The complete, synthesized answer to the task",
                },
            },
            "required": ["answer"],
        },
    },
]


class SimulatedSearchEngine:
    def __init__(self, failure_rate: float = 0.30, seed: int = 42):
        self._rng = random.Random(seed)
        self._failure_rate = failure_rate
        self._seen: set[str] = set()

    def search(self, query: str) -> ToolResult:
        if self._rng.random() < self._failure_rate:
            return ToolResult(
                content="No results found for that query. Try different search terms.",
                success=False,
            )

        query_words = set(query.lower().split())
        scored: list[tuple[int, str, KBEntry]] = []
        for key, entry in KNOWLEDGE_BASE.items():
            score = sum(1 for tag in entry.tags if any(w in tag for w in query_words))
            score += sum(1 for w in query_words if w in entry.title.lower())
            if score > 0:
                scored.append((score, key, entry))

        if not scored:
            return ToolResult(
                content="No results matched that query. Try broader or different terms.",
                success=False,
            )

        scored.sort(key=lambda x: x[0], reverse=True)
        top = [s for s in scored if s[0] == scored[0][0]]
        _, key, entry = self._rng.choice(top)

        novel = key not in self._seen
        self._seen.add(key)

        return ToolResult(
            content=f"[{entry.title}]\n{entry.content}",
            success=True,
            novel=novel,
            redundant=not novel and not entry.contradictory,
            contradictory=entry.contradictory,
        )


class ToolSet:
    def __init__(self, failure_rate: float = 0.30, seed: int = 42):
        self._engine = SimulatedSearchEngine(failure_rate, seed)
        self._notes: dict[str, str] = {}
        self._finished = False
        self._final_answer: Optional[str] = None

    def execute(self, name: str, tool_input: dict) -> ToolResult:
        if name == "search":
            return self._engine.search(tool_input["query"])
        elif name == "take_note":
            title = tool_input["title"]
            self._notes[title] = tool_input["content"]
            return ToolResult(content=f"Note '{title}' saved.", success=True)
        elif name == "list_notes":
            if not self._notes:
                return ToolResult(content="No notes saved yet.", success=True)
            lines = [f"• {k}: {v[:120]}{'...' if len(v) > 120 else ''}" for k, v in self._notes.items()]
            return ToolResult(content="\n".join(lines), success=True)
        elif name == "finish":
            self._finished = True
            self._final_answer = tool_input["answer"]
            return ToolResult(content="Task complete.", success=True)
        else:
            return ToolResult(content=f"Unknown tool: {name}", success=False)

    @property
    def is_finished(self) -> bool:
        return self._finished

    @property
    def final_answer(self) -> Optional[str]:
        return self._final_answer
