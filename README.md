# ADHD Daily Planner 📝🧠 — Hermes Agent port

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.1.1%2Bhermes.2-green)]()

> **Fork notice:** This is a fork of [jankutschera/adhd-daily-planner](https://github.com/jankutschera/adhd-daily-planner) by Jan Kutschera ([ADHD-founder.com](https://adhd-founder.com)), MIT-licensed. The planning method, texts and templates are his work. This fork removes the OpenClaw coupling and adapts the skill for [Hermes Agent](https://hermes-agent.nousresearch.com) — see [Changes in this fork](#changes-in-this-fork).

**A bullet journal style planner that works WITH your ADHD brain, not against it.** Built by [ADHD-founder.com](https://adhd-founder.com) -- German Engineering for the ADHD Brain.

> Traditional planners fail ADHD brains: rigid time slots we ignore, fixed layouts that create guilt, and no way to carry tasks forward without feeling like a failure. This planner uses swim lanes (energy-based, not time-based), task migration (strategy, not failure), and rapid logging to match how your brain actually works.

## Changes in this fork

- **Based on v1.1.1**, the author's latest published release (the original repository is still at v1.0).
- **No OpenClaw coupling:** storage in `~/.hermes/data/adhd-daily-planner/` (override: `ADHD_PLANNER_DIR`); OpenClaw metadata and install instructions removed; the skill is named `adhd-daily-planner` again, matching the repository.
- **Hermes runtime rules** (SKILL.md): daily files are merged, never overwritten; explicit task states (`[ ]` `[x]` `[>]` `[<]` `[~]`) so nothing is carried over twice; migration across skipped days; hand-off to body doubling.
- **Bug fixes in `scripts/plan.sh`:** `today` always crashed; `log`/`done` without a task died with "unbound variable".
- **LICENSE file added:** the original declares MIT (SKILL.md, README) but ships no license file; this fork adds the standard MIT text with the original copyright holder.
- **Windows support (1.1.1+hermes.2):** `scripts/plan.py` added — a cross-platform port of `plan.sh` (Python 3.8+ standard library only, runs in cmd/PowerShell/Git Bash, UTF-8 console handling for Windows, locale-independent date labels, no crash on empty input). Storage and date assumptions documented; see [Windows](#windows).

## Install (Hermes Agent)

```bash
hermes skills install weixelbaumer/adhd-daily-planner/ --category productivity
```

## Quick Start

```
/adhd-daily-planner plan      # Morning intent + rapid log + swim lanes
/adhd-daily-planner today     # View today's swim lanes (match your energy)
/adhd-daily-planner reflect   # Evening reflection (what worked, what didn't)
/adhd-daily-planner migrate   # Carry unfinished tasks forward (no guilt)
```

Plain language works too ("plan my day").

Or run standalone:
```bash
python scripts/plan.py plan      # cross-platform: macOS, Linux, Windows (any shell)
./scripts/plan.sh plan           # bash variant: macOS/Linux default; Git Bash/WSL on Windows
```

## Windows

The skill runs unchanged on a Windows machine (e.g. the Hermes Desktop PC) — nothing in it is Mac-only:

| Component | Windows status |
|-----------|----------------|
| Skill flow via the Hermes agent (slash commands, plain language) | ✅ works — the agent does the file operations itself |
| `scripts/plan.py` (Python 3.8+, standard library only) | ✅ works in any shell: cmd, PowerShell, Git Bash |
| `scripts/plan.sh` | ⚠️ needs a POSIX shell — Git Bash or WSL; not runnable from plain cmd/PowerShell |

Notes:

- Storage default on Windows: `%USERPROFILE%\.hermes\data\adhd-daily-planner` (override: `ADHD_PLANNER_DIR`; `HERMES_HOME` honored, same as `plan.sh`).
- Day/month names in `plan.py` output are fixed English and locale-independent; `plan.sh` takes them from the system locale (a German system prints German day names).
- `plan.py` switches the Windows console to UTF-8 on start so the emoji output does not garble (Windows Terminal recommended either way).
- There are no macOS-specific integrations (no osascript/clipboard/LaunchAgents) — no feature is silently skipped on Windows.

Verify with one real run (PowerShell, throwaway storage dir):

```powershell
git clone https://github.com/weixelbaumer/adhd-daily-planner.git
cd adhd-daily-planner
$env:ADHD_PLANNER_DIR = "$env:TEMP\adhd-planner-test"
python scripts\plan.py log "Windows-Test"
python scripts\plan.py done "Windows-Test"
python scripts\plan.py today     # expect: ✅ Marked complete + Progress line counting it
python scripts\plan.py plan      # optional: full interactive morning flow
```

## How It Works

### Morning: Set Your ONE Thing
```
/adhd-daily-planner plan
```
1. "What ONE thing must happen for today to be a success?"
2. Energy check (1-10) -- suggests which swim lane to start in
3. Brain dump everything on your mind (rapid logging)
4. Auto-sort into swim lanes by energy level
5. Pick your dopamine reward for completing the ONE thing

### During the Day: Match Your Energy
```
/adhd-daily-planner today
```
No rigid time slots. Work in whichever swim lane matches your CURRENT energy:

```
🎯 MUST HAPPEN   → Today's ONE thing
🔥 HIGH ENERGY   → Deep work, creative tasks
💧 MEDIUM ENERGY → Standard tasks, calls
❄️ LOW ENERGY    → Admin, easy wins
🚫 NOT TODAY     → Captured but deferred
```

### Evening: Learn From the Day
```
/adhd-daily-planner reflect
```
List wins, note what worked, migrate unfinished tasks, capture one lesson for tomorrow.

## Commands

| Command | What It Does |
|---------|-------------|
| `/adhd-daily-planner plan` | Morning intent setting + rapid log |
| `/adhd-daily-planner today` | View today's swim lanes and progress |
| `/adhd-daily-planner reflect` | Evening reflection + migration |
| `/adhd-daily-planner migrate` | Carry unfinished tasks forward |
| `/adhd-daily-planner log [task]` | Quick add to today's rapid log |
| `/adhd-daily-planner done [task]` | Mark task complete |
| `/adhd-daily-planner dopamine` | Show dopamine menu rewards |
| `/adhd-daily-planner founder` | ADHD-founder.com premium info |

## Key Symbols

| Symbol | Meaning |
|--------|---------|
| `•` | Task |
| `×` | Completed |
| `>` | Migrated to tomorrow |
| `<` | Scheduled for future date |
| `★` | Today's ONE thing |
| `☆` | If-energy (nice to have) |
| `💀` | Dread task (needs extra support) |

## Core Principles

- **Migration is success, not failure** -- carrying tasks forward is intentional prioritization
- **Swim lanes, not time blocks** -- match tasks to energy, not the clock
- **Relative time, not absolute time** -- "morning block" instead of "9am"
- **Plans are hypotheses, not promises** -- adapt as the day unfolds
- **Intent > Schedule** -- your ONE thing matters more than your todo list

## Works Great With

Pair with [adhd-body-doubling](https://github.com/weixelbaumer/adhd-body-doubling) (Hermes port of [the original](https://github.com/jankutschera/adhd-body-doubling)) for full ADHD support:

```
/adhd-daily-planner plan        → Pick your ONE thing
/adhd-body-doubling start 50    → Work on it with accountability
/adhd-body-doubling done        → Session autopsy
/adhd-daily-planner reflect     → Evening reflection
/adhd-daily-planner migrate     → Carry tasks forward
```

## File Structure

```
~/.hermes/data/adhd-daily-planner/   # override: $ADHD_PLANNER_DIR
├── daily/YYYY-MM-DD.md     # Daily logs
├── monthly/YYYY-MM.md      # Monthly overviews
├── collections/             # Custom lists (ideas, dread tasks, etc.)
└── templates/               # Reusable templates
```

---

## About ADHD-founder.com (original author)

**"German Engineering for the ADHD Brain"**

This planner is a free, fully functional daily planning system. It's also part of what [ADHD-founder.com](https://adhd-founder.com) builds for founders 50+ who need systems, not life hacks.

- **[Founder Circle Mastermind](https://adhd-founder.com/founder-circle)** -- High-ticket accountability for serious founders
- **Executive Consulting** -- Operational systems for ADHD entrepreneurs
- **Operating System Course** -- Build your own ADHD business framework

**No rigid schedules. No time-shaming. Just flexible, dopamine-friendly planning.**

🔗 **[adhd-founder.com](https://adhd-founder.com)**

---

## Contributing

Issues and PRs welcome. Ideas for the planning method itself are best shared with the original at [jankutschera/adhd-daily-planner](https://github.com/jankutschera/adhd-daily-planner).

## License

MIT -- see [LICENSE](LICENSE). Original work © 2026 ADHD-founder.com (Jan Kutschera); changes in this fork © 2026 Stefan Weixelbaumer.

---

*Your worth is not measured by completed tasks. Migration is strategy, not failure.*
