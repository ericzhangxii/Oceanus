# Agent Memory Base

This directory is the durable memory layer for AI agents operating in this repository. It should help future agents understand the project quickly without redoing context discovery.

## Files

- `project.md`: Stable project overview, goals, constraints, and local setup notes.
- `decisions.md`: Dated decisions and why they were made.
- `tasks.md`: Open work, known issues, and next actions.
- `handoffs.md`: Short end-of-session notes for the next agent.
- `commands.md`: Useful commands, verification steps, and environment notes.

## How To Maintain Memory

- Add only information that is likely to help future work.
- Date meaningful updates using `YYYY-MM-DD`.
- Keep entries short enough to scan.
- Move completed tasks out of active sections or mark them done with the completion date.
- If a note becomes stale, correct it in place and mention the date of the correction.

## Suggested End-Of-Session Handoff

Use this shape when finishing substantial work:

```md
## YYYY-MM-DD - Short Title

- Changed:
- Verified:
- Remaining:
- Watchouts:
```

