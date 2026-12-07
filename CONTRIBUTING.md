# Contributing to CableScope

Thanks for considering a contribution! This document covers local setup, a one-minute tour of the codebase, PR guidelines, and the project's wording rules. Rules that can be checked automatically are checked — run `make check` before pushing.

## Local development

Requires macOS 14+ and a Swift 5.10+ toolchain (Xcode 15+).

```bash
make help                              # all shortcuts (build / test / run / bundle / xcodegen)
make check                             # layering + localization + repo contracts
swift test                             # all test targets
swift run CableScopeCLI pretty         # human-readable snapshot of the current state
swift run CableScopeApp                # menu bar app (unbundled)
```

The complete list of checks and what each enforces is in the "Checks" table of [AGENTS.md](AGENTS.md) — that table is the single source of truth, so it is not duplicated here.

## The codebase in one minute

```
Sources/CableKit/     # System I/O adapter layer — THE ONLY LAYER THAT TOUCHES IOKIT
├── Models/           #   Value-type data contracts (Codable + Sendable snapshots)
├── Services/         #   IOKit / system_profiler wrappers (USB, power, displays,
│                     #   Thunderbolt, USB-C port controllers, registry inspector)
├── Monitor/          #   CableMonitor: snapshot composition + AsyncStream
├── Rating/           #   Pure rating engine + RatingStore (persistence)
└── Diagnostics/      #   Pure diagnostics functions (bottleneck attribution, headlines)
Sources/CableScopeCLI/  # CLI — consumes CableKit value types only
Sources/CableScopeApp/  # SwiftUI menu bar app — consumes CableKit value types only
```

The layering rule is simple: **all system access lives in CableKit**. The CLI and the App only consume value types. New system reads belong in a CableKit service, with the parsing isolated in a pure function that can be unit-tested against captured samples. `./scripts/check_layering.sh` enforces the boundary in CI.

## Pull requests

- **New parsing logic must ship with fixture tests built from real-device samples.** See `Tests/CableKitTests/` (`PortParsingTests`, `PowerParsingTests`) for the pattern: capture the real IORegistry properties, embed them as fixtures, assert the parsed result. If you could not capture a real sample, say so in the PR description.
- **Keep both READMEs in sync**: user-facing changes to `README.md` must be mirrored in `README.zh-CN.md` (same information, Chinese wording), and vice versa. Update `Docs/` when behavior or data sources change.
- Run `make check` and `swift test` before pushing; all tests must pass.
- **Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/)**: `<type>(<scope>): <description>`. Types used in this repo: `feat`, `fix`, `docs`, `test`, `build`, `chore` (add `refactor`/`perf` when applicable); scope is the affected area (`kit`, `app`, `cli`, `widget`, `design`, `roadmap`, …), omitted only for cross-cutting changes. Descriptions are written in Chinese, matching existing history. A breaking change adds `!` after the type/scope and/or a `BREAKING CHANGE:` footer.

### Adding user-facing strings

English translations live in hand-maintained classic tables keyed by the Chinese source string:

- `Sources/CableKit/Resources/en.lproj/Localizable.strings`
- `Sources/CableScopeApp/Resources/en.lproj/Localizable.strings`
- `Sources/CableScopeWidget/Resources/en.lproj/Localizable.strings`

`./scripts/check_localization.py` fails when a Chinese literal has no entry, when an entry is unused, and when a key is duplicated. The remaining trap it cannot see is the type channel: localization only happens when a value is a `LocalizedStringKey` (or goes through `AppLocalization`/`KitLocalization`) — the moment its static type degrades to `String`, the lookup is skipped silently. See AGENTS.md「Localization」for the full list of traps.

### Vendor database entries (`usb-vendors.json`)

The VID → vendor-name database is community-maintained. The file has a top-level `source` field recording where the table came from, and one record per real, assigned VID:

```json
{ "vid": "0424", "name": "Microchip Technology, Inc. (formerly SMSC)" }
```

- Never add placeholder or "just in case" entries, and do not invent, guess, or "improve" vendor names — use the name exactly as your source spells it.
- `./scripts/check_contracts.py` validates the schema (4-digit uppercase hex VID, non-empty name, no duplicates, no placeholders).

### Wording red lines

The tool must never claim to know more than it read from hardware: no "fake cable" verdicts, lower-bound phrasing ("supports at least …") for anything inferred, and no compound assertions that weld an inference to an unmeasured fact. These rules are stated in AGENTS.md「Wording red lines」and enforced by `./scripts/check_contracts.py` where they can be.

## Reporting issues

Please include:

1. Mac model and chip (Apple Silicon or Intel), and the exact macOS version.
2. What is connected (cables, chargers, docks, displays).
3. IORegistry output of the relevant classes, for example:

   ```bash
   swift run CableScopeCLI properties IOUSBHostDevice --json
   swift run CableScopeCLI properties AppleSmartBattery
   swift run CableScopeCLI properties IOThunderboltPort --json
   ```

   (or the matching `ioreg` output). Feel free to redact serial numbers and device names — we don't need them.

---

## 简短中文说明

欢迎参与贡献！要点：

- **本地跑**：`make help` 列出常用命令；`make check` 跑分层 / 本地化 / 契约检查；`swift test` 跑全部测试。冒烟测试不假设任何外设存在，空机器也能跑通。
- **分层红线**：只有 `CableKit` 允许碰 IOKit / 系统接口；CLI 与 App 只消费值类型；`./scripts/check_layering.sh` 自动检查。
- **PR 要求**：新增解析逻辑必须带真机 fixture 测试；`usb-vendors.json` 一条记录一个真实 VID（文件顶部的 `source` 记录来源）；`README.md` 与 `README.zh-CN.md` 必须同步修改；推送前跑 `make check` 与 `swift test`。
- **提交信息**：遵循 [Conventional Commits](https://www.conventionalcommits.org/)，格式 `<type>(<scope>): <description>`；type 用 `feat`/`fix`/`docs`/`test`/`build`/`chore`（视情况可加 `refactor`/`perf`），scope 为改动模块（`kit`/`app`/`cli`/`widget`/`design`/`roadmap` 等），description 沿用现有习惯写中文；破坏性变更在 type/scope 后加 `!` 并/或补 `BREAKING CHANGE:` footer。
- **措辞红线**：不给"假线"判决；凡非直读的能力结论一律用"至少支持 / 可能"表述；不要把推断与未直读的事实写进同一句。可机械检查的部分由 `./scripts/check_contracts.py` 守住，完整规则见 AGENTS.md。
- **报 bug**：请附机型与芯片、macOS 版本，以及相关 IOKit 类的输出（`cablescope properties <类名> --json`，源码目录下为 `swift run CableScopeCLI properties <类名> --json`）。
