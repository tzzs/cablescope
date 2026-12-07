# AGENTS.md

Guidance for AI coding agents (Claude Code and other AGENTS.md-compatible tools) working in this repository.

**This file only contains what a script cannot enforce.** Every rule that *can* be checked is checked — see "Checks" below. If a rule is not backed by a check, it is judgement, and it is stated here in the shortest correct form.

## What this is

CableScope: a macOS menu bar tool that inspects connected USB-C/Thunderbolt cables for charging speed, data transfer speed, video capability, and a derived cable rating. macOS 14+, Swift 5.10+ (Xcode 15+).

## Checks

All of these run in CI. Run `make check` locally before pushing.

| command | enforces |
| --- | --- |
| `./scripts/check_layering.sh` | no IOKit / CoreGraphics / `system_profiler` / `Process()` outside `Sources/CableKit` |
| `python3 scripts/check_localization.py` | every Chinese UI literal has an English entry; no dead entries |
| `python3 scripts/check_contracts.py` | repo contracts not covered by the two above (rule names are the script's function names): no `throws` in service protocols, no `.xcstrings`, every `en.lproj` has a real table, the CLI has no table of its own, no `String(format:)` in App/Widget, every `.formatted()` carries a `.locale(...)`, `system_profiler` reads go through `TTLCache`, `usb-vendors.json` is well formed, release-please's load-bearing settings, the CLI formula installs into `libexec`, the two READMEs mirror each other, the rating engine's evidence chain, wording red lines |
| `python3 scripts/check_coverage.py` | ≥80% line coverage over the deterministic logic — **the scope list lives in the script**, not here |

`make help` lists the day-to-day commands (`swift build`, `swift test`, `swift run CableScopeCLI <subcommand>`, bundling, `xcodegen`).

## Architecture

- **All system access lives in `Sources/CableKit`.** The CLI, the App and the Widget consume only CableKit's value types. A new system read belongs in a CableKit service, and its parsing must be a pure function so it can be unit-tested against captured real-device fixtures.
- Service protocols never declare `throws`: every service already degrades internally, so a failing read returns an empty array / nil and the degradation must be visible in the returned snapshot. The compiler flags a `try?` around a call that cannot throw, which is the other half of this rule.
- Logic needed by more than one product surface belongs in CableKit as a pure function — the Widget is an Xcode-only target that `swift test` never compiles, so logic living there has *zero* coverage. `ChargingOverviewBuilder` is the precedent.
- `CableMonitor`'s lifecycle and ownership rationale (why `DispatchSemaphore` over an `AsyncStream` race, notification-port teardown order) is in the doc comment at the top of `Sources/CableKit/Monitor/CableMonitor.swift`. Read it before touching that file.
- A new `system_profiler`-backed read must go through `Services/TTLCache.swift` (enforced). The monitor re-samples every poll interval, so an uncached read turns into a permanent CPU cost in a 24/7 menu bar app.
- **5A evidence chain:** only the PD contract (`AdapterDetails.AdapterVoltage × Current`) proves a cable's current capability. `WinningPowerSourceOption` is a PDO upper bound, not the negotiated current, and battery-side `Amperage` lives in a different voltage domain (battery 12.6 V ≠ adapter 20 V). Enforced in `CableRatingEngine`, fixture-tested in `PowerParsingTests`.
- **`PowerSnapshot.watts` is battery-side** (battery voltage × battery current), not adapter output or cable power — macOS exposes no per-port power reading. Diagnostics may only say whether the contract reached the charger's highest advertised tier.
- Multi-cable sessions are inferred, not enumerable: `portKey = locationID >> 20` groups a root port and everything hubbed off it; an active port-controller port becomes a card on its own (a pure PD charging cable enumerates no device at all, so the port session is the only way it becomes visible); Thunderbolt devices key off `receptacle_N_tag`. The rules live in `PortGrouping.swift`.

## Localization

- English tables are hand-maintained classic `.strings`, keyed by the Chinese source string, one per module: `Sources/{CableKit,CableScopeApp,CableScopeWidget}/Resources/en.lproj/Localizable.strings`. The CLI has **no** table of its own — its strings live in CableKit's table and go through `L(...)`. A missing translation produces no error anywhere (every lookup falls back to the key, i.e. the Chinese text), which is why `check_localization.py` exists.
- **Never reintroduce `.xcstrings`** (enforced): the classic SwiftPM build engine that CI and the release workflow use copies the raw JSON, so `en.lproj` never exists and every English lookup silently falls back to the Chinese key — build, tests and packaging all stay green while English users see a half-Chinese UI.
- A `String` interpolated into a `LocalizedStringKey` is substituted as `%@` and is **not** looked up again; localize it explicitly via `AppLocalization`/`KitLocalization`.
- Localization only happens on the `LocalizedStringKey` type channel: the moment a value's static type degrades to `String`, the lookup is skipped with no diagnostic. **Exception — window title bars:** `navigationTitle`/`navigationSubtitle` resolve against the *system* language, ignoring `\.locale`, so look the string up yourself with `AppLocalization` and pass the resulting `String`.
- Display text must not be baked into a snapshot: CableKit value types are `Codable` data, and a pre-rendered string freezes the language at aggregation time, so the App's language switch cannot touch it. Snapshots carry structured fields (`kind` / `portKey` / `physicalPortID` / `portType`) and the display name is computed at render time from the caller's `Locale` (`CableSession.portLabel(locale:)`, `CableSpeedClass.label(locale:)`, `DisplaySnapshot.displayLabel(locale:)`). When a string genuinely has to be stored (`ThunderboltDeviceSnapshot.generation`), store the Chinese source sentence — which is also the `.strings` key — and translate on the way out (`generationLabel(locale:)`).
- The bare `swift run` executable has no English UI — expected, not a bug: `Bundle.main` is `.build/debug/`, which contains no `en.lproj`. Verify UI language on the bundled app (`./scripts/bundle_app.sh debug && open build/CableScope.app`) — the same build that notifications require.
- System-provided names are not ours to localize and do not follow the in-app language switch: `NSScreen.localizedName` follows System Settings → Language & Region, and an external display's name is the vendor's EDID product name, shown verbatim in every language.
- Terminology, casing and the "one key per sentence, no `Text + Text` fragments" rule: `Docs/05-术语表.md`.

## Wording red lines

The tool must never claim to know more than it read from hardware.

- Never output a "fake/counterfeit cable" verdict. If e-marker data looks unusual (zero VID, reserved bit values, unlisted VID), describe what was read ("VID not reported", "unusual value"). Enforced.
- Capability claims not read directly from hardware use lower-bound phrasing ("supports at least …" / "may …"); inferred ratings are inferences from negotiation peaks, never certificates. Enforced.
- Never weld an inference and an unmeasured fact into one phrase. The canonical case — "5A e-marker cable" — asserts both "is 5A" (inferred from a negotiation peak) and "contains an e-marker chip" (never read on that code path). It reads "supports at least 5A" everywhere; the e-marker's own data has its own display path (`EMarkerSnapshot` → `eMarkerChips`). Enforced.
- Never let a UI keep a slot the data can no longer fill. When a service's contract changes, sweep the consumers for the now-impossible states.
- A limit that silently truncates must be visible: `RegistryService` caps enumeration at `maxEntries` and the result carries `truncated` so callers can say so. The truncation probe counts **raw** entries, not successfully-read ones — entries whose property read failed still consumed the enumeration budget.

## Testing

- Fixture tests (`Tests/CableKitTests`) parse captured real-device IORegistry samples and are deterministic regardless of what is plugged in. **New parsing logic must ship with a fixture test built from a real-device sample**; if you could not capture one, say so explicitly in the PR description. The real-device quirks worth encoding as fixtures are recorded in `Docs/03-数据获取指南.md`.
- Smoke tests (`RealEnvironmentSmokeTests`) call the real services and must not assume any hardware is present — they exercise the "no device / no data" degrade path and must pass on an empty machine.
- App-layer tests (`Tests/CableScopeAppTests`, `@testable import CableScopeApp`) cover the pure logic above CableKit. A test that touches `UserDefaults.standard` must back up and restore every key it uses; the `MonitorViewModel` smoke test injects a temp `ratingsURL` so it never touches the real `~/Library/Application Support/CableScope/ratings.json`.
- Resource-bundle behavior differs between SwiftPM build engines and CI uses the classic one: when touching resources or localization, verify with **both** `swift test` and `swift test --build-system native --scratch-path /tmp/native-check`.
- A new file inside the coverage scope must ship with tests in the same PR (the coverage script fails when a scope file never reaches the report).
- Logic that decides what the user sees belongs in a pure function, separate from the mechanism that delivers it: `NotificationComposer.draft(...)` decides the wording, `NotificationController` decides whether to deliver; likewise `UpdateChecker.dialogContent(...)` vs. the `NSAlert` presenter, and `WidgetRefresher`'s injectable reload/bundle hooks.

## Release

Two independent workflows: `release-please.yml` (on push to `main`) maintains a standing release PR and tags it; `release.yml` (on a `v*` tag) builds, signs, notarizes, uploads the DMG + CLI binary onto the existing Release, and syncs the Homebrew tap. It never creates the Release itself. The file name `release.yml` must stay — GitHub tracks a workflow's run history by file path, so renaming it orphans every past run.

- Two release-please settings are load-bearing and are now **enforced** by `check_contracts.py`: `skip-github-release` must stay off (it suppresses the tag along with the Release, and every later push then aborts with "untagged, merged release PRs outstanding", so no release PR is ever opened again) and `include-component-in-tag` must stay `false` (otherwise tags come out as `CableScope-vX.Y.Z`, matching neither the `v*` trigger nor the version derivation).
- `RELEASE_PLEASE_TOKEN` is required, not optional: with the default `GITHUB_TOKEN` the tag push does not trigger `release.yml` (recursive-trigger protection), so a release PR would merge, look successful, and never publish anything. The workflow fails explicitly when the secret is missing — unlike `release.yml`'s signing/notarization secrets, which stay skip-when-missing by design so unsigned builds still work.
- **A tag-triggered workflow runs the workflow file as of the tagged commit**, so fixing `release.yml` on `main` does nothing for tags that already exist. Re-publish a botched or superseded release with a manual dispatch (`gh workflow run release.yml -f tag=v0.2.0`), which takes the workflow from the default branch and the source from the given tag. Two guards make that safe: a manual dispatch skips the tap sync unless the given tag is the latest release (syncing an older tag would downgrade every user), and the tap step skips any template the checked-out tag does not carry.
- PR titles are commit messages here (the repo merges PRs with merge commits, and release-please represents each merged PR by its title). A non-conventional title makes release-please drop that batch of commits and exit *success* — no release PR, no alert. Two defenses already exist: `scripts/check_conventional_commits.sh` runs in the release-please workflow, and CI has a PR-title job, so the author fixes the title before merge. The guard only rejects *unparseable* commits; unknown but parseable types like `design` pass.
- An unnotarized DMG is never synced to the Homebrew tap (a cask install of it is blocked by Gatekeeper), and an unnotarized Release gets a bilingual notice appended to its body telling users to allow the app in System Settings → Privacy & Security, or install the CLI formula instead. Never remove that notice: shipping an unnotarized build silently is what it exists to prevent.

## Homebrew distribution

Three packages, two trust models: `Casks/cablescope.rb` (notarized DMG → `/Applications`), `Formula/cablescope-app.rb` (source tarball → the keg, the user symlinks it) and `Formula/cablescope-cli.rb` (source tarball → `bin`).

- The app has both a cask and a formula because the cask subsystem deliberately applies `com.apple.quarantine` with no way to opt out, so an unnotarized cask installs an app macOS refuses to open; a locally built formula bundle carries no quarantine attribute at all, so `bundle_app.sh`'s ad-hoc signature is enough. The formula's trade-off: Homebrew only writes inside its own prefix, so `caveats` prints the `ln -s` the user runs.
- The three names are deliberately different and must not be "unified": package token `cablescope-cli` (must not collide with the cask's `cablescope` token inside one tap), command name `cablescope` (short to type), SwiftPM target `CableScopeCLI` (a source identifier that should never appear in a user's install command).
- The CLI formula must install the executable **and** `CableScope_CableKit.bundle` into the same directory (`libexec`), never `bin` directly (enforced): when the binary is invoked through the symlink in `bin`, `Bundle.main` does not resolve it, so `CableKitResourceBundle.probe()` only lands on `libexec/` via the `Bundle(for:).resourceURL` candidate — and the other candidates fail *silently*, degrading brew-installed CLIs to Chinese with no vendor names.
- `cablescope-app` drives `scripts/bundle_app.sh` rather than reimplementing the bundling; the script takes `APP_VERSION` and `SWIFT_BUILD_FLAGS` from the environment (the formula passes `--disable-sandbox` through the latter, because SwiftPM's own build sandbox conflicts with Homebrew's).
- Lint both templates with Homebrew's own linter before changing them: `brew style Packaging/homebrew/cablescope-cli.rb Packaging/homebrew/cablescope.rb`. `Style/FrozenStringLiteralComment` is a known false positive here (it fires only because these files live in `Packaging/homebrew/` instead of a tap's `Formula/`/`Casks/` directory); everything else it reports is real.

## PR checklist

- Layering, localization, contracts and coverage: the checks above, all in CI.
- `usb-vendors.json`: one record per real, assigned VID — never a placeholder or a guessed name (the file's top-level `source` field records where the table came from).
- Keep `README.md` and `README.zh-CN.md` in sync (mirrored in both languages; the mirror check catches structural drift), and update `Docs/` when behavior or data sources change.
- Commit messages follow Conventional Commits, `<type>(<scope>): <description>`, with the description written in Chinese to match the existing history. The type may be any word (`feat`, `fix`, `docs`, `test`, `build`, `chore`, `design`, …) and the scope is the affected area (`kit`, `app`, `cli`, `widget`, `design`, `roadmap`), omitted for cross-cutting changes. A breaking change adds `!` after the type/scope and/or a `BREAKING CHANGE:` footer.
