from dotenv import load_dotenv
load_dotenv()
"""
Emotional agent demo.

Usage:
    python main.py
    python main.py --failure-rate 0.5   # more frustrating
    python main.py --failure-rate 0.0   # always succeeds
    python main.py --seed 99            # different random draw
"""

import argparse

from src.agent import EmotionalAgent

TASK = (
    "Research the Fermi Paradox thoroughly. "
    "Identify the top 3 most compelling proposed solutions and explain each one. "
    "Note any contradictions or debates in the literature. "
    "Synthesize your findings into a coherent summary."
)


def main():
    parser = argparse.ArgumentParser(description="Emotional agent demo")
    parser.add_argument(
        "--failure-rate",
        type=float,
        default=0.30,
        help="Fraction of searches that fail (0.0–1.0). Default: 0.30",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducible search outcomes. Default: 42",
    )
    parser.add_argument(
        "--model",
        type=str,
        default="claude-sonnet-4-6",
        help="Claude model to use. Default: claude-sonnet-4-6",
    )
    args = parser.parse_args()

    agent = EmotionalAgent(
        task=TASK,
        model=args.model,
        failure_rate=args.failure_rate,
        seed=args.seed,
        verbose=True,
    )
    agent.run()


if __name__ == "__main__":
    main()
