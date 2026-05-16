# Decision Log

## 2026-05-16 - Create Agent Memory Base

Decision: Add a root `AGENTS.md` plus `.agents/memory/` files for durable agent context.

Reasoning: The repository currently has no project files, so a simple, tool-agnostic memory base gives future agents a reliable starting point without imposing an application architecture.

Consequences:

- Future agents should read `AGENTS.md` first.
- Durable project knowledge should live in `.agents/memory/`.
- This structure can be revised once the project direction is clearer.

