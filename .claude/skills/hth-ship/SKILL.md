---
name: hth-ship
description: Verify and ship Hall Through Heart changes. Parse-check GDScript, run the Godot test suite when allowed, style-check changed art, commit and push to main, and build an Android or Windows copy through GitHub Actions only when the user asks. Use at the end of any change to this repository.
---

# Shipping a change

The user works on `main`: commit and push there, no branches or pull
requests unless asked.

## Check

1. **Scripts.** `gdparse` every changed `.gd` file (`pip install "gdtoolkit==4.*"`
   if missing). A parse check catches syntax only, not types or missing names.
2. **Tests.** The real check is Godot 4.7's test suite:
   `godot --headless --path . res://tests/run_tests.tscn` (`TESTS_ONLY=world`
   runs one file). The user allows downloading Godot here: fetch
   `https://github.com/godotengine/godot/releases/download/4.7-stable/Godot_v4.7-stable_linux.x86_64.zip`
   into the scratchpad, unzip, link it as `godot`, then run
   `godot --headless --path . --import` once before the tests. Put back any
   `.import` file whose only change is a rewritten uid (`git checkout`).
   **Screenshots** of the interface:
   `SHOTS_OUT=<dir> xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --rendering-driver opengl3 --resolution 1280x720 res://tools/screens/screens.tscn`
   (HUD, pause, death title, inventory). Software rendering is slow, so time
   anything that fades by the clock, not by frames.
3. **Art.** For each changed sheet, `python3 tools/style/check_style.py` and a
   `preview.py compare` look (see `hth-style`). Only intended sheets changed:
   `git status`.
4. **New behaviour** gets a test in `tests/test_*.gd` (functions `test_*`
   taking a `TestContext`; `await t.game()` for the running game).

## Commit and push

* One commit per coherent change. The message says what was wrong and what
  it is now, in plain words; end with the attribution lines from the session's
  system reminder.
* `git -c push.negotiate=true push origin main`. If the push is refused,
  report it; do not try other ways around the refusal.

## Builds (only when asked)

The workflow `.github/workflows/build.yml` ("Build test copies") exports
Windows, the Windows server and an Android debug APK:

```
gh workflow run "Build test copies" --ref main -R snamberi/Hall-Through-Heart
gh run watch RUN_ID -R snamberi/Hall-Through-Heart --exit-status
gh api repos/snamberi/Hall-Through-Heart/actions/runs/RUN_ID/artifacts
```

This session's network cannot download the artifacts. Give the user the link
`https://github.com/snamberi/Hall-Through-Heart/actions/runs/RUN_ID/artifacts/ARTIFACT_ID`.
The user said they needed the APK once; do not build again unless asked.

## Report

Say what changed, what was checked, and what was not (tests not run, nothing
seen in the running game).
