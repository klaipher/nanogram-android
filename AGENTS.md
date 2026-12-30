# AGENTS.md

Nanogram for Android: a fork of Telegram for Android (klaipher/nanogram-android). Details: [docs/nanogram/agent-notes.md](docs/nanogram/agent-notes.md)
(layout, fresh worktree, shared code), build design [docs/nanogram/build.md](docs/nanogram/build.md). `CLAUDE.md` only imports this file.

## Hard rules

- Marketing version follows upstream (`APP_VERSION_NAME`); only the build number changes. Sync upstream only at released versions ("update to X.Y.Z (N)" on DrKLO/Telegram) and only when the owner asks. The `upstream` remote has push disabled.
- Shared native code (td, tgcalls, webrtc, tlottie, libprisma, wallet-engine, ...) has ONE source listed in `shared/shared-libraries.json` (submodule `shared/` = klaipher/nanogram-deps). A fix lands there, then all three pins (iOS, Mac, Android) move the same day. No vendored copies, no per-platform branches. The pre-push hook runs `python3 shared/check_shared.py --side android`.
- Never `--no-verify`. Never read or print `~/.config/telegram-ios`, `~/.config/nanogram-android/signing`, keystores or passwords; `Tools/dev/ng` passes them to Gradle through the environment. No scheduled jobs.
- Agents do not build or launch the app (`ng build/check`, `./gradlew assemble*`); one combined build and test run per round by the owner's pipeline. Focused JVM unit tests are fine.
- Work in your own worktree and branch under `~/Projects/wt/`. A fresh worktree needs `git submodule update --init --recursive --depth 1 --jobs 8` before the pre-push hook (`ng check`) can build.
- Commit with explicit paths; never `git add -A` or `commit -a`, which can stage a submodule pin by accident.
- Every behaviour change updates `CHANGELOG.md` (`## Unreleased`: what and how, with commit) and, when it changes how we differ from upstream, `NANOGRAM-CHANGES.md`. Public notes are short: which part got better, never how.
- **Nothing is ignored:** whoever sees a warning, lint finding, swallowed exception, failing test or stale baseline entry fixes it in the same round, however old it is and whoever wrote it (upstream and vendored code too). An exception is one place with a written reason (`ignored: <why>`; `Tools/dev/ng lint` judges every line of ours in a changed file, the pre-push hook runs it).
- Builds need at least 25 GB free; `ng prune` first.

## Development pipeline (full text: [shared/development-pipeline.md](shared/development-pipeline.md))

Research in parallel lenses with evidence; adversarial verification; fix confirmed findings on branches, tests first; no builds by agents; one combined build
at the end; fix what it shows; push through the hooks (`Tools/git-hooks/pre-push` runs `ng check`); report findings, decisions and open questions.

## Commands

All through `Tools/dev/ng` (`ng --help`): `setup`, `doctor`, `prebuild`, `build`, `install`, `release`, `signing init`, `lint`, `check`, `profile`, `prune`, `metrics`.
`shared/tools/branch_audit.py` lists unmerged branches and worktrees.

## Code style

- Follow the surrounding upstream style; keep diffs against upstream small and grouped so release syncs stay easy.
- No comments except task markers, or a short why where the code cannot say it.

## Owner decisions (full text: [shared/development-pipeline.md](shared/development-pipeline.md#owner-standing-decisions))

- Everything on by default: new paths, optimizations and experiments ship enabled; keep only OS-availability fallbacks.
- Merge first, test once: integrate all branches and pins of a round, then one full test run. Latest OS only for tests. As fast as is safe: no step twice, light work during waits, heavy builds of two platforms one after the other, an estimate up front; no check is skipped.
- Platform floor 26 for the Apple apps, forks and third-party included; Android's floor is minSdk 31.
- Always take upstream (code and new modules), port our fixes on top; skipping an upstream piece needs the owner's OK. Never downgrade a pin where ours is newer.
- One branch per repository: `main` here, `nanogram` in forks; work branches are local and deleted with their worktree.
- No animation-stop timers or caps; keep owner-requested dependency updates (fix failing tests, no reverts).
- Android reading statistics stay channel-only; server-gated features follow the neutral store-build treatment.
