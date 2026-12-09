#!/usr/bin/env python3
"""ADHD Daily Planner v1.0 — cross-platform port of scripts/plan.sh.

Bullet Journal style planning for ADHD brains. Faithful port of the bash
version: same commands, same prompts, same file formats (daily/monthly
files written by plan.sh and plan.py are interchangeable).

Runs anywhere Python 3.8+ runs — macOS, Linux, Windows (cmd, PowerShell,
Git Bash) — with no dependencies outside the standard library. On Windows
it switches the console to UTF-8 so the emoji output does not garble.
"""

import os
import sys
from datetime import date, datetime, timedelta

# --- Platform weiche: UTF-8 console output on Windows -----------------------
if sys.platform == "win32":
    for _stream in (sys.stdout, sys.stderr):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    try:
        import ctypes

        ctypes.windll.kernel32.SetConsoleOutputCP(65001)
    except Exception:
        pass

# Locale-independent English labels (plan.sh takes these from the system
# locale via `date +%A` / `%B`; fixed tables keep output identical on a
# German Windows, a German Linux and an English Mac).
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
            "Saturday", "Sunday"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]

PLANNER_DIR = os.environ.get("ADHD_PLANNER_DIR") or os.path.join(
    os.environ.get("HERMES_HOME", os.path.expanduser(os.path.join("~", ".hermes"))),
    "data", "adhd-daily-planner")
PLANNER_DIR = os.path.expanduser(PLANNER_DIR)
DAILY_DIR = os.path.join(PLANNER_DIR, "daily")
MONTHLY_DIR = os.path.join(PLANNER_DIR, "monthly")
COLLECTIONS_DIR = os.path.join(PLANNER_DIR, "collections")
TEMPLATE_DIR = os.path.join(PLANNER_DIR, "templates")

for _d in (DAILY_DIR, MONTHLY_DIR, COLLECTIONS_DIR, TEMPLATE_DIR):
    os.makedirs(_d, exist_ok=True)

NOW = datetime.now()
TODAY = NOW.date()
TODAY_FILE = os.path.join(DAILY_DIR, TODAY.isoformat() + ".md")
MONTH_FILE = os.path.join(MONTHLY_DIR, TODAY.strftime("%Y-%m") + ".md")
DAY_NAME = WEEKDAYS[TODAY.weekday()]
DAY_MONTH = "{} {:02d}".format(MONTHS[TODAY.month - 1], TODAY.day)
TIME_OF_DAY = NOW.hour

# Determine time of day label
if 5 <= TIME_OF_DAY < 12:
    TIME_LABEL = "morning"
    GREETING = "\U0001F305 Good morning!"
elif 12 <= TIME_OF_DAY < 17:
    TIME_LABEL = "afternoon"
    GREETING = "\U0001F31E Good afternoon!"
elif 17 <= TIME_OF_DAY < 22:
    TIME_LABEL = "evening"
    GREETING = "\U0001F319 Good evening!"
else:
    TIME_LABEL = "night"
    GREETING = "\U0001F989 Working late?"


def ask(prompt):
    """input() that degrades gracefully on EOF (piped/closed stdin)."""
    try:
        return input(prompt)
    except EOFError:
        print("")
        print("(no more input — continuing with what was collected)")
        return ""


def read_lines(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read().splitlines()


def write_file(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def after(lines, needle, count):
    """grep -A <count> equivalent: the first match's following lines."""
    for i, line in enumerate(lines):
        if needle in line:
            return lines[i + 1:i + 1 + count]
    return []


def show_help():
    print("ADHD Daily Planner \U0001F4DD\U0001F9E0")
    print("")
    print("Usage: python scripts/plan.py [command]")
    print("")
    print("Commands:")
    print("  today       - View today's swim lanes")
    print("  plan        - Morning intent setting + rapid log")
    print("  reflect     - Evening reflection")
    print("  migrate     - Carry unfinished tasks forward")
    print("  log [task]  - Quick add a task")
    print("  done [task] - Mark task complete")
    print("  dopamine    - Show dopamine menu")
    print("  monthly     - View monthly overview")
    print("")
    print("Examples:")
    print("  python scripts/plan.py plan")
    print("  python scripts/plan.py log 'Call dentist'")
    print("  python scripts/plan.py done 'Email client'")
    print("")
    sys.exit(0)


def create_daily_file():
    if not os.path.isfile(TODAY_FILE):
        write_file(TODAY_FILE, f"""# {DAY_NAME}, {DAY_MONTH} \U0001F4DD

## \U0001F3AF TODAY'S ONE THING
_What ONE thing must happen for today to be a success?_

**ONE THING:** _________________________________

---

## \U0001F3CA SWIM LANES

### \U0001F3AF MUST HAPPEN (The ONE thing)
- [ ]

### \U0001F525 HIGH ENERGY (Deep work, creative)
- [ ]
- [ ]

### \U0001F4A7 MEDIUM ENERGY (Standard tasks)
- [ ]
- [ ]

### \u2744\uFE0F LOW ENERGY (Admin, easy wins)
- [ ]
- [ ]

### \U0001F6AB NOT TODAY (Captured but deferred)
- [ ]

---

## \U0001F4DD RAPID LOG
_Capture everything as it comes:_

-

---

## \U0001F381 DOPAMINE MENU (Today's Rewards)

When I complete the ONE thing:
- [ ] _________________________________

When I finish a swim lane:
- [ ] _________________________________

---

## \U0001F319 EVENING REFLECTION
_Fill in at end of day:_

### \u2705 Today's Wins
-

### \U0001F4CA What Worked?
-

### \U0001F4CA What Didn't?
-

### \U0001F504 Migrated Tasks
-

### \U0001F31F One Thing for Tomorrow
-

---

**Created:** {TODAY}
**Time:** {TIME_LABEL}
""")


def cmd_today():
    create_daily_file()

    print("\u2550" * 55)
    print("  " + GREETING)
    print("  {}, {}".format(DAY_NAME, DAY_MONTH))
    print("\u2550" * 55)
    print("")

    if os.path.isfile(TODAY_FILE):
        lines = read_lines(TODAY_FILE)
        print("\U0001F4CB TODAY'S SWIM LANES")
        print("")

        print("\U0001F3AF MUST HAPPEN (Today's ONE thing):")
        for line in after(lines, "### \U0001F3AF MUST HAPPEN", 2):
            print(line)
        print("")

        for lane in ("\U0001F525 HIGH ENERGY", "\U0001F4A7 MEDIUM ENERGY",
                     "\u2744\uFE0F LOW ENERGY"):
            print(lane + ":")
            for line in after(lines, "### " + lane, 3):
                print("  " + line)
            print("")

        completed = sum(1 for l in lines
                        if l.startswith("- [x]") or l.startswith("- [X]"))
        open_count = sum(1 for l in lines if l.startswith("- [ ]"))
        total = open_count + completed

        print("\U0001F4CA Progress: {}/{} tasks".format(completed, total))

        if TIME_LABEL == "morning":
            print("\U0001F4A1 Try the \U0001F525 HIGH ENERGY lane while you're fresh!")
        elif TIME_LABEL == "afternoon":
            print("\U0001F4A1 Energy dip? Try the \U0001F4A7 MEDIUM ENERGY lane.")
        else:
            print("\U0001F4A1 Winding down? Stick to \u2744\uFE0F LOW ENERGY tasks.")
    else:
        print("No plan for today yet. Run: python scripts/plan.py plan")

    print("")
    print("Edit: " + TODAY_FILE)


def cmd_plan():
    print("\u2550" * 55)
    print("  \U0001F305 MORNING PLANNING SESSION")
    print("  {}, {}".format(DAY_NAME, DAY_MONTH))
    print("\u2550" * 55)
    print("")

    # Step 1: ONE thing
    print("\U0001F3AF STEP 1: TODAY'S ONE THING")
    print("What ONE thing must happen for today to be a success?")
    print("(Be specific. This is your \u2605 priority.)")
    one_thing = ask("> ")
    print("")
    if not one_thing.strip():
        print("\u26D4 No ONE thing given — plan not saved, files unchanged.")
        return

    # Step 2: Energy check
    print("\U0001F9E0 STEP 2: ENERGY CHECK")
    print("How's your energy right now? (1-10)")
    energy = ask("> ")

    swim_lane = "\U0001F4A7 MEDIUM ENERGY"
    try:
        energy_num = int(energy)
    except ValueError:
        energy_num = 5
    if energy_num >= 8:
        swim_lane = "\U0001F525 HIGH ENERGY"
        energy_msg = "You're feeling sharp! Tackle the hard stuff."
    elif energy_num <= 4:
        swim_lane = "\u2744\uFE0F LOW ENERGY"
        energy_msg = "Low energy day. Be gentle with yourself."
    else:
        energy_msg = "Moderate energy. Good for standard tasks."
    print(energy_msg)
    print("")

    # Step 3: Rapid log
    print("\U0001F4DD STEP 3: RAPID LOG")
    print("Brain dump - list EVERYTHING on your mind.")
    print("(Type each item, ENTER. Empty line when done.)")

    rapid_log = []
    while True:
        item = ask("> ")
        if not item:
            break
        rapid_log.append("- [ ] " + item)

    # Step 4: Dopamine menu
    print("")
    print("\U0001F381 STEP 4: DOPAMINE MENU")
    print("What will you do when you complete the ONE thing?")
    print("1. Movement (walk, stretch)")
    print("2. Sensory (coffee, snack)")
    print("3. Social (text friend)")
    print("4. Creation (doodle, music)")
    print("5. Nature (step outside)")
    print("6. Novelty (read/watch something)")
    print("7. Other")
    dopamine_choice = ask("Pick (1-7): ")

    rewards = {
        "1": "Movement break (10 min)",
        "2": "Special coffee/snack",
        "3": "Social connection",
        "4": "Creative play",
        "5": "Nature time",
        "6": "Novelty break",
    }
    if dopamine_choice in rewards:
        reward = rewards[dopamine_choice]
    else:
        print("Custom reward:")
        reward = ask("> ")

    # Create the file (same behavior as plan.sh: this is the one command
    # that overwrites today's file; the Hermes agent itself must merge).
    write_file(TODAY_FILE, f"""# {DAY_NAME}, {DAY_MONTH} \U0001F4DD

## \U0001F3AF TODAY'S ONE THING
_What ONE thing must happen for today to be a success?_

**ONE THING:** {one_thing}

**Status:** \u2B1C Not started | \U0001F7E1 In progress | \u2705 Complete

---

## \U0001F3CA SWIM LANES
_These are context/energy based, NOT time-based_
_Work in whatever lane matches your CURRENT energy_

### \U0001F3AF MUST HAPPEN (The ONE thing)
- [ ] \u2605 {one_thing}

### \U0001F525 HIGH ENERGY (Deep work, creative)
- [ ]
- [ ]

### \U0001F4A7 MEDIUM ENERGY (Standard tasks)
- [ ]
- [ ]

### \u2744\uFE0F LOW ENERGY (Admin, easy wins)
- [ ]
- [ ]

### \U0001F6AB NOT TODAY (Captured but deferred)
- [ ]

---

## \U0001F4DD RAPID LOG
_Capture everything as it comes:_
{chr(10).join(rapid_log)}

---

## \U0001F381 DOPAMINE MENU (Today's Rewards)

When I complete the ONE thing:
- [ ] {reward}

When I finish a swim lane:
- [ ]

---

## \U0001F319 EVENING REFLECTION
_Fill in at end of day:_

### \u2705 Today's Wins
-

### \U0001F4CA What Worked?
-

### \U0001F4CA What Didn't?
-

### \U0001F504 Migrated Tasks
-

### \U0001F31F One Thing for Tomorrow
-

---

**Planned:** {TODAY} {TIME_LABEL}
**Energy Start:** {energy}/10
**Suggested Lane:** {swim_lane}
**File:** {TODAY_FILE}
""")

    print("")
    print("\u2550" * 55)
    print("  \u2705 PLAN CREATED!")
    print("\u2550" * 55)
    print("")
    print("\U0001F3AF ONE THING: " + one_thing)
    print("\u26A1 Energy: {}/10 \u2192 {} lane".format(energy, swim_lane))
    print("\U0001F381 Reward: " + reward)
    print("")
    print("File: " + TODAY_FILE)


def cmd_reflect():
    create_daily_file()

    print("\u2550" * 55)
    print("  \U0001F319 EVENING REFLECTION")
    print("  {}, {}".format(DAY_NAME, DAY_MONTH))
    print("\u2550" * 55)
    print("")

    # Get wins
    print("\u2705 STEP 1: TODAY'S WINS")
    print("List everything you completed (even tiny things!):")
    wins = []
    while True:
        win = ask("Win: ")
        if not win:
            break
        wins.append("- \u00D7 " + win)

    # What worked
    print("")
    print("\U0001F4CA STEP 2: WHAT WORKED?")
    print("What helped you today? (techniques, conditions, etc.)")
    worked = []
    while True:
        item = ask("> ")
        if not item:
            break
        worked.append("- " + item)

    # What didn't
    print("")
    print("\U0001F4CA STEP 3: WHAT DIDN'T?")
    print("What got in the way? (distractions, blockers, etc.)")
    didnt = []
    while True:
        item = ask("> ")
        if not item:
            break
        didnt.append("- " + item)

    # Migration
    print("")
    print("\U0001F504 STEP 4: MIGRATION CHECK")
    print("Any incomplete tasks to carry forward?")
    print("(List them, we'll decide what to do with each)")

    migrated = []
    while True:
        task = ask("Task (empty to finish): ")
        if not task:
            break
        print("  > Migrate to tomorrow (>)")
        print("  < Schedule for future date")
        print("  x Complete it now")
        print("  ~ Drop it (not happening)")
        action = ask("Action (>/<x/~): ")
        if action == ">":
            migrated.append("- > " + task + " (\u2192 tomorrow)")
        elif action == "<":
            target = ask("Date (YYYY-MM-DD): ")
            migrated.append("- < " + task + " (\u2192 " + target + ")")
        elif action == "x":
            migrated.append("- \u00D7 " + task + " (completed now!)")
        elif action == "~":
            migrated.append("- ~ \u007E\u007E" + task + "\u007E\u007E (dropped)")
        else:
            migrated.append("- ? " + task)

    # Tomorrow
    print("")
    print("\U0001F31F STEP 5: ONE THING FOR TOMORROW")
    print("What's one thing you'll do differently tomorrow?")
    tomorrow_lesson = ask("> ")

    # Append a reflection section to the daily file
    def section(items, empty):
        return ("\n" + "\n".join(items)) if items else ("\n" + empty)

    with open(TODAY_FILE, "a", encoding="utf-8", newline="\n") as f:
        f.write(f"""
---

## \U0001F319 EVENING REFLECTION (completed)

### \u2705 Today's Wins
{section(wins, '- (none recorded)')}

### \U0001F4CA What Worked?
{section(worked, '- (none recorded)')}

### \U0001F4CA What Didn't?
{section(didnt, '- (none recorded)')}

### \U0001F504 Migrated Tasks
{section(migrated, '- (none)')}

### \U0001F31F One Thing for Tomorrow
- {tomorrow_lesson or '(not set)'}

---

**Reflected:** {date.today().isoformat()} {TIME_LABEL}
""")

    print("")
    print("\u2550" * 55)
    print("  \u2705 REFLECTION COMPLETE & SAVED!")
    print("\u2550" * 55)
    print("")
    print("\U0001F4CA Summary:")
    print("  Wins: {}".format(len(wins)))
    print("  What worked: {}".format(len(worked)))
    print("  Migrated: {}".format(len(migrated)))
    print("")
    print("Remember: Migration is strategy, not failure!")
    print("")
    print("Saved to: " + TODAY_FILE)


def cmd_migrate():
    print("\u2550" * 55)
    print("  \U0001F504 TASK MIGRATION")
    print("\u2550" * 55)
    print("")

    yesterday = (TODAY - timedelta(days=1)).isoformat()
    yesterday_file = os.path.join(DAILY_DIR, yesterday + ".md")

    if os.path.isfile(yesterday_file):
        print("Yesterday's file found: " + yesterday_file)
        print("")
        print("Incomplete tasks from yesterday:")
        open_tasks = [l for l in read_lines(yesterday_file)
                      if l.startswith("- [ ]")]
        if open_tasks:
            for line in open_tasks:
                print(line)
        else:
            print("  (none found)")
        print("")
        print("Mark tasks with:")
        print("  > - Migrate to today")
        print("  < - Schedule for future")
        print("  ~ - Drop it")
        print("")
        print("Edit {} to process, then run:".format(yesterday_file))
        print("  python scripts/plan.py plan (to add migrated tasks to today)")
    else:
        print("No file found for yesterday ({})".format(yesterday))
        print("")
        print("Migration workflow:")
        print("1. Review yesterday's incomplete tasks")
        print("2. Decide: migrate (>), schedule (<), or drop (~)")
        print("3. Today's planning includes migrated tasks")


def cmd_log(task):
    if not task:
        print("Usage: python scripts/plan.py log 'task description'")
        sys.exit(1)

    create_daily_file()

    # Append to rapid log
    with open(TODAY_FILE, "a", encoding="utf-8", newline="\n") as f:
        f.write("\n- [ ] " + task + "\n")

    print("\U0001F4DD Added to rapid log: " + task)


def cmd_done(task):
    if not task:
        print("Usage: python scripts/plan.py done 'task description'")
        print("Or edit " + TODAY_FILE + " directly")
        sys.exit(1)

    create_daily_file()

    text = open(TODAY_FILE, "r", encoding="utf-8").read()
    needle = "[ ] " + task
    if needle in text:
        write_file(TODAY_FILE, text.replace(needle, "[x] " + task, 1))
        print("\u2705 Marked complete: " + task)
    else:
        # Add to wins section
        with open(TODAY_FILE, "a", encoding="utf-8", newline="\n") as f:
            f.write("\n- \u00D7 " + task + " (added retroactively)\n")
        print("\u2705 Added to wins: " + task)


def cmd_dopamine():
    print("\u2550" * 55)
    print("  \U0001F9E0 DOPAMINE MENU")
    print("  Quick rewards for ADHD brains")
    print("\u2550" * 55)
    print("")
    print("Pick ONE. Do it. Back to work.")
    print("")
    print("1. \U0001F3C3 MOVEMENT (2-5 min)")
    print("   - 10 jumping jacks")
    print("   - Stretch")
    print("   - Walk around the room")
    print("")
    print("2. \u2615 SENSORY (2-5 min)")
    print("   - Make coffee/tea")
    print("   - Eat a snack")
    print("   - Splash water on face")
    print("")
    print("3. \U0001F4AC SOCIAL (2-5 min)")
    print("   - Text a friend")
    print("   - Check social (set timer!)")
    print("   - Call someone quick")
    print("")
    print("4. \U0001F3A8 CREATION (2-5 min)")
    print("   - Doodle")
    print("   - Play one song")
    print("   - Organize a drawer")
    print("")
    print("5. \U0001F33F NATURE (2-5 min)")
    print("   - Step outside")
    print("   - Look at a plant")
    print("   - Open a window")
    print("")
    print("6. \u2728 NOVELTY (2-5 min)")
    print("   - Read something new")
    print("   - Watch a short video")
    print("   - Change your environment")
    print("")
    print("7. \u2705 COMPLETION (instant)")
    print("   - Check off a small task")
    print("   - Make a 'done' list")
    print("   - Celebrate the win!")
    print("")


def create_monthly_file():
    if not os.path.isfile(MONTH_FILE):
        write_file(MONTH_FILE, f"""# {MONTHS[TODAY.month - 1]} {TODAY.year} \U0001F4C5

## \U0001F3AF Monthly Theme/Intent
_What is this month about?_

**THEME:** _________________________________

---

## \U0001F4CA Weekly Tracker

| Week | ONE Thing | Completed | Avg Energy | Key Win |
|------|-----------|-----------|------------|---------|
| W1   |           |           |            |         |
| W2   |           |           |            |         |
| W3   |           |           |            |         |
| W4   |           |           |            |         |
| W5   |           |           |            |         |

---

## \U0001F504 Recurring Tasks
_Tasks that repeat this month:_

- [ ]

---

## \U0001F3C6 Monthly Goals

- [ ]

---

## \U0001F4A1 Ideas & Capture
_Don't forget these:_

-

---

Created: {TODAY}
""")


def cmd_monthly():
    create_monthly_file()

    print("\u2550" * 55)
    print("  \U0001F4C5 MONTHLY OVERVIEW")
    print("  " + TODAY.strftime("%Y-%m"))
    print("\u2550" * 55)
    print("")

    if os.path.isfile(MONTH_FILE):
        with open(MONTH_FILE, "r", encoding="utf-8") as f:
            print(f.read(), end="")
    else:
        print("No monthly overview yet.")
        print("Edit: " + MONTH_FILE)


# Main command dispatcher
def main():
    command = sys.argv[1] if len(sys.argv) > 1 else "today"
    if command == "today":
        cmd_today()
    elif command == "plan":
        cmd_plan()
    elif command == "reflect":
        cmd_reflect()
    elif command == "migrate":
        cmd_migrate()
    elif command == "log":
        cmd_log(sys.argv[2] if len(sys.argv) > 2 else "")
    elif command == "done":
        cmd_done(sys.argv[2] if len(sys.argv) > 2 else "")
    elif command in ("dopamine", "menu"):
        cmd_dopamine()
    elif command == "monthly":
        cmd_monthly()
    elif command in ("--help", "-h", "help"):
        show_help()
    else:
        print("Unknown command: " + command)
        print("")
        show_help()


if __name__ == "__main__":
    main()
