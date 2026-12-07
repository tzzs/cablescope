#!/usr/bin/env python3
"""强制本仓库里"曾经只靠 AGENTS.md 散文维持"的硬规则。

这里每条规则都对应 AGENTS.md / CONTRIBUTING.md 里的一条散文陈述：散文被删掉之后，
规则由本脚本继续执行。规则只做**机械可判定**的检查——凡是还需要人判断的（例如
"新解析逻辑要配真机 fixture 测试"），一律不进这里，避免脚本假装自己能验证。

每条规则以 `RULE_NAME` 命名，失败时按名字报出来，便于直接定位。
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "Sources"

# 文案红线：真伪判决词。出现在**用户可见文案**里即为越线——
# 工具只能描述读到了什么，不能替线缆/充电器下真伪结论。
VERDICT_WORDS = ("假线", "劣质", "山寨", "仿冒", "假冒", "counterfeit", "fake cable")
# 复合断言：5A 能力来自协商峰值推断，e-marker 芯片本身在该路径上从未直读，
# 把两件事写进同一句就等于断言了一个没读到的事实（"5A e-marker 线"）。
COMPOSITE_PATTERNS = (
    re.compile(r"5A.{0,12}e-?marker|e-?marker.{0,12}5A", re.IGNORECASE),
)


class Failure(Exception):
    """一条规则被违反。"""


def swift_files(relative_dir: str):
    return sorted((ROOT / relative_dir).rglob("*.swift"))


def code_lines(path: Path):
    """去掉注释后的代码行——散文里说的"某标识符不得出现"指的是代码，不是注释。"""
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        stripped = line.strip()
        if stripped.startswith("//") or stripped.startswith("*"):
            continue
        code = line.split("//", 1)[0]
        yield lineno, code


def user_visible_literals():
    """用户可见文案的来源：Swift 字符串字面量（跳过注释）+ 英文译文表的两侧文本。"""
    from check_localization import string_literals  # 复用同一套字面量识别规则

    for path in SOURCES.rglob("*.swift"):
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for literal in string_literals(line):
                yield f"{path.relative_to(ROOT)}:{lineno}", literal
    for path in sorted(SOURCES.rglob("*.strings")):
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for match in re.finditer(r'"((?:[^"\\]|\\.)*)"', line):
                yield f"{path.relative_to(ROOT)}:{lineno}", match.group(1)


# ---------------------------------------------------------------- 规则


def rule_service_protocols_never_throw():
    """服务协议不得声明 throws：契约里没有真实失败路径，加 throws 只会逼出 try? 样板。"""
    path = SOURCES / "CableKit" / "Services" / "ServiceProtocols.swift"
    for lineno, code in code_lines(path):
        if re.search(r"\bthrows\b", code):
            raise Failure(f"{path.relative_to(ROOT)}:{lineno} 服务协议声明了 throws")


def rule_no_string_catalogs():
    """.xcstrings 不会被 SwiftPM 经典构建引擎编译，英文界面会静默退回中文。"""
    for path in SOURCES.rglob("*.xcstrings"):
        raise Failure(f"{path.relative_to(ROOT)} 存在 .xcstrings（只支持手写的经典 .strings）")


def rule_every_lproj_has_a_strings_table():
    """每个 en.lproj 必须真的有一张表；CLI 不得自带表（文案统一走 CableKit 的表）。"""
    for lproj in sorted(SOURCES.rglob("en.lproj")):
        table = lproj / "Localizable.strings"
        if not table.exists():
            raise Failure(f"{lproj.relative_to(ROOT)} 缺少 Localizable.strings")
        if not table.read_text(encoding="utf-8").strip():
            raise Failure(f"{table.relative_to(ROOT)} 是空表")
    cli_lproj = SOURCES / "CableScopeCLI" / "Resources"
    if cli_lproj.exists() and any(cli_lproj.rglob("*.lproj")):
        raise Failure("CableScopeCLI 不得自带 .lproj（CLI 文案走 CableKit 的表）")


def rule_no_system_format_in_app_layers():
    """App/Widget 不得直接用 String(format:) 排文案：系统 locale 决定复数分支与数字分组。
    本地化文案一律走 AppLocalization.format(_:locale:_:)。"""
    exempted = {SOURCES / "CableScopeApp" / "Settings" / "AppLocalization.swift"}
    for module in ("CableScopeApp", "CableScopeWidget"):
        for path in swift_files(f"Sources/{module}"):
            if path in exempted:
                continue
            for lineno, code in code_lines(path):
                if "String(format:" in code or "localizedStringWithFormat" in code:
                    raise Failure(
                        f"{path.relative_to(ROOT)}:{lineno} 用了系统 locale 排版，"
                        "本地化文案请走 AppLocalization.format(_:locale:_:)"
                    )


def rule_dates_carry_an_explicit_locale():
    """Date.formatted() 默认跟随系统语言，英文界面会渲染出中文日期。"""
    for path in SOURCES.rglob("*.swift"):
        code = "\n".join(line for _, line in code_lines(path))
        for match in re.finditer(r"\.formatted\(", code):
            window = code[match.start(): match.start() + 400]
            if ".locale(" not in window:
                raise Failure(f"{path.relative_to(ROOT)} .formatted() 缺少 .locale(...)")


def rule_system_profiler_reads_go_through_ttl_cache():
    """新增 system_profiler 读取必须走 TTLCache，否则常驻 24/7 的轮询会把它变成常驻 CPU 开销。"""
    services = SOURCES / "CableKit" / "Services"
    for path in sorted(services.glob("*.swift")):
        if path.name == "Subprocess.swift":
            continue  # 共用的子进程执行器本身不读数据
        text = path.read_text(encoding="utf-8")
        if "/usr/sbin/system_profiler" in text and "TTLCache" not in text:
            raise Failure(f"{path.relative_to(ROOT)} 直接调用 system_profiler 且未使用 TTLCache")


def rule_vendor_database_is_well_formed():
    """VID 表：一条记录一个真实 VID，vid 是 4 位大写 hex，name 非空且不重复。"""
    path = SOURCES / "CableKit" / "Resources" / "usb-vendors.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not payload.get("source"):
        raise Failure("usb-vendors.json 缺少顶层 source 字段（表来源）")
    seen = {}
    for entry in payload.get("vendors", []):
        vid = entry.get("vid", "")
        name = entry.get("name", "")
        if not re.fullmatch(r"[0-9A-F]{4}", vid):
            raise Failure(f"usb-vendors.json 的 vid {vid!r} 不是 4 位大写 hex")
        if not name.strip():
            raise Failure(f"usb-vendors.json 的 {vid} 缺少厂商名")
        if re.search(r"todo|tbd|unknown|placeholder|待补|未知", name, re.IGNORECASE):
            raise Failure(f"usb-vendors.json 的 {vid} 是占位条目：{name}")
        if vid in seen:
            raise Failure(f"usb-vendors.json 的 {vid} 重复定义")
        seen[vid] = name


def rule_release_please_settings_are_load_bearing():
    """release-please 的两处配置是链路前提：改了就会静默断链（AGENTS.md 的红线，本脚本守住）。"""
    config = json.loads((ROOT / "release-please-config.json").read_text(encoding="utf-8"))
    package = config.get("packages", {}).get(".", {})
    if package.get("include-component-in-tag") is not False:
        raise Failure("release-please-config.json 必须保持 include-component-in-tag: false")
    if package.get("skip-github-release"):
        raise Failure("release-please-config.json 不得打开 skip-github-release（会断掉发版链路）")
    workflow = (ROOT / ".github" / "workflows" / "release-please.yml").read_text(encoding="utf-8")
    if "RELEASE_PLEASE_TOKEN" not in workflow:
        raise Failure("release-please.yml 缺少 RELEASE_PLEASE_TOKEN 的显式校验")


def rule_homebrew_cli_installs_into_libexec():
    """CLI 可执行文件与 CableKit 资源 bundle 必须同装 libexec：经 bin 符号链接调用时
    Bundle.main 停在 bin/，资源探测会落空并静默降级成中文界面。"""
    formula = (ROOT / "Packaging" / "homebrew" / "cablescope-cli.rb").read_text(encoding="utf-8")
    if not re.search(r'libexec\.install\s+"\.build/release/CableScopeCLI"', formula):
        raise Failure("cablescope-cli.rb 未把可执行文件装进 libexec")
    if not re.search(r'libexec\.install\s+"\.build/release/CableScope_CableKit\.bundle"', formula):
        raise Failure("cablescope-cli.rb 未把 CableKit 资源 bundle 装进 libexec")
    if re.search(r'^\s*bin\.install\s+"\.build', formula, re.MULTILINE):
        raise Failure("cablescope-cli.rb 把可执行文件直接装进了 bin")


def rule_readmes_mirror_each_other():
    """两份 README 必须同步：标题数量一致，且提到的 CLI 子命令集合一致。"""
    english = (ROOT / "README.md").read_text(encoding="utf-8")
    chinese = (ROOT / "README.zh-CN.md").read_text(encoding="utf-8")
    headings = lambda text: len(re.findall(r"^#{1,6} ", text, re.MULTILINE))
    if headings(english) != headings(chinese):
        raise Failure(
            f"README.md({headings(english)}) 与 README.zh-CN.md({headings(chinese)}) 的标题数不一致"
        )
    commands = lambda text: set(re.findall(r"cablescope(?:CLI)? ([a-z-]+)", text))
    if commands(english) != commands(chinese):
        raise Failure(
            "README.md 与 README.zh-CN.md 提到的 CLI 子命令不一致："
            f"{sorted(commands(english))} vs {sorted(commands(chinese))}"
        )


def rule_rating_evidence_chain_is_pd_contract_only():
    """5A 能力只认 PD 合同（pdContract，取自 AdapterDetails）；档位上限与电池侧电流都不构成证据。"""
    path = SOURCES / "CableKit" / "Rating" / "CableRatingEngine.swift"
    code = "\n".join(code for _, code in code_lines(path))
    if "pdContract" not in code:
        raise Failure("CableRatingEngine 不再读 PD 合同，5A 证据链断了")
    for forbidden in ("WinningPowerSourceOption", "Amperage", "batteryVoltageMV", "batteryAmperageMA"):
        if forbidden in code:
            raise Failure(f"CableRatingEngine 用 {forbidden} 推断线缆电流（只允许 PD 合同）")


def rule_wording_red_lines():
    """文案红线：不下真伪判决，不把推断与未直读的事实焊成一个短语。"""
    for where, text in user_visible_literals():
        for word in VERDICT_WORDS:
            if word.lower() in text.lower():
                raise Failure(f"{where} 出现真伪判决词「{word}」：{text}")
        for pattern in COMPOSITE_PATTERNS:
            if pattern.search(text):
                raise Failure(f"{where} 出现复合断言（5A 与 e-marker 焊在一起）：{text}")


RULES = (
    rule_service_protocols_never_throw,
    rule_no_string_catalogs,
    rule_every_lproj_has_a_strings_table,
    rule_no_system_format_in_app_layers,
    rule_dates_carry_an_explicit_locale,
    rule_system_profiler_reads_go_through_ttl_cache,
    rule_vendor_database_is_well_formed,
    rule_release_please_settings_are_load_bearing,
    rule_homebrew_cli_installs_into_libexec,
    rule_readmes_mirror_each_other,
    rule_rating_evidence_chain_is_pd_contract_only,
    rule_wording_red_lines,
)


def main() -> int:
    failed = False
    for rule in RULES:
        try:
            rule()
        except Failure as error:
            failed = True
            print(f"契约检查失败 [{rule.__name__.removeprefix('rule_')}]: {error}")
    if failed:
        print("\n以上规则原本写在 AGENTS.md 的散文中，现由本脚本强制执行；")
        print("若确实要改，请先改实现/配置，再改这里的规则。")
        return 1
    print(f"契约检查通过：{len(RULES)} 条规则。")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.exit(main())
