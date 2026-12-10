[← back to skill-router](../README.md)

# Using skill-router in claude.ai cloud sessions

claude.ai cloud sessions (claude.ai/code, and threads in a claude.ai project)
clone this repository into the container but do not install it as a plugin, so
none of `hooks/hooks.json` runs. This page lists what still works there.

## What works

- **Your real skill list.** Cloud sessions keep the account's skills in
  `~/.claude/skills/synced/<bucket>/<name>/` and directory plugins in
  `~/.claude/plugins/synced/<bucket>/<id>/skills/<name>/`. `build_catalog.py`
  scans both and names them the way the Skill tool expects there:
  `anthropic-skills:<name>` for account skills, `<plugin>:<name>` for plugin
  skills (the name comes from the plugin's `plugin.json`).
- **A route card on demand.** Run

  ```bash
  bash scripts/route_here.sh "<the task, in the user's words>"
  ```

  It rebuilds the catalog and index when they are missing or more than an hour
  old, then prints the card. With no clear match it prints a single
  `no clear route` line. It runs read-only: it writes no pending state, no
  IRON RULE and no learning log.

## What does not work

| Feature | Why |
|---|---|
| Automatic card on every prompt | No `UserPromptSubmit` hook. Someone has to run `route_here.sh`, either the user or the model following a project instruction. |
| IRON RULE / Stop-hook ask | Needs the `PreToolUse` and `Stop` hooks. |
| Sub-agent briefs | Need the `PreToolUse:Task` and `SubagentStart` hooks. |
| Usage-aware ranking, learning, outcomes | The data lives in `~/.claude/skill_router_*`, and the container is rebuilt for each session, so nothing accumulates. |
| Jev / small-model tie-break | Only with `TYPESAFE_API_KEY` / `GEMINI_API_KEY` / `ANTHROPIC_API_KEY` set in the cloud environment, and the hosts allowed by its network policy. Without a key, routing is lexical only: clear prompts ("make a powerpoint deck", "fix the formulas in budget.xlsx") route, and vaguer ones stay silent. |
| Dashboard, launchd jobs, Doppler | They need a local machine. |
| Process skills on the card | The process leg names skills such as `superpowers:*`. Cloud sessions don't have them unless you install them, so the guard drops them from the card. |

## Making it automatic in a project

Add a line like this to the project's instructions:

> Before starting non-trivial work in a thread, run
> `bash /home/claude/skill-router/scripts/route_here.sh "<task>"` and load the
> skill it names, unless it says `no clear route`.

`/home/claude/skill-router` is where project threads clone the repo today. If
the path moves, `find / -name route_here.sh -path '*skill-router*'` finds it.

To get the full hook-driven setup, run Claude Code on your own machine and
install the plugin as the README describes.
