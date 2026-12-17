@AGENTS.md

# Claude Code notes

Everything above is the shared rule set. This file holds only what is specific to Claude Code. Do not add rules here: add them to `AGENTS.md`.

- `.claude/skills/<name>/SKILL.md` and `.claude/agents/<name>.md` are stubs that point at `.agents/skills/` and `.agents/roles/`. Edit the files in `.agents/`, never the stubs. The stub's `description` must match the canonical one.
- Subagents run with read-only tools and a smaller model, set in each agent stub.
- Screen control of Maschine: use `mouse_move`, then `left_mouse_down`, then `left_mouse_up` when a plain click does not register, and call `app_release` before full-screen tools. See `docs/maschine/spike.md`.
