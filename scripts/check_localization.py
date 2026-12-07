#!/usr/bin/env python3
"""强制"中文文案必须有英文译文"：扫描各模块源码里的中文字符串字面量，
比对该模块 `Resources/en.lproj/Localizable.strings` 的 key 集合，缺一条就失败。

存在的理由（见 AGENTS.md「Localization」）：本地化断链**不会报任何错**——SwiftUI 的
`Text(LocalizedStringKey)` 与 `KitLocalization`/`AppLocalization` 查表落空时一律安全
回退成 key 本身，也就是中文原文。于是英文界面里零星混着中文，编译、测试、打包
全程绿灯。人工 review 记不住每条新文案，这里把它变成 CI 能强制执行的检查。

匹配规则与运行期一致：
- 源码里的 `\\(...)` 插值、译文表里的 `%@`/`%lld`/`%llu`/`%.1f` 等格式符都归一化成
  同一个占位符再比较——`Text("累计连接 \\(n) 次")` 生成的 key 就是 "累计连接 %lld 次"。
- 注释跳过：整行注释（`//` / `///` / `*`）与行尾注释都不参与查表。
- 真正不该进译文表的中文（如 `name.contains("键盘")` 这种匹配用字面量）写进
  `scripts/localization_allowlist.txt`，一行一条，`#` 开头为注释。
"""
import plistlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODULES = ["CableKit", "CableScopeApp", "CableScopeWidget", "CableScopeCLI"]
# 模块 → 它查的那张译文表所在模块。CLI 没有自己的资源 bundle，文案走 CableKit 的表
# （见 Sources/CableScopeCLI/Localization.swift 的注释）。
TABLE_MODULE = {"CableScopeCLI": "CableKit"}
PLACEHOLDER = "\x00"
# 汉字之外还要匹配全角/中文标点（U+3000–303F、U+FF00–FFEF）：只含标点、不含汉字的
# 字面量（如 `.joined(separator: "；")`）同样会把中文标点漏进英文界面，此前正是因为
# 只匹配汉字而漏检。
CJK = re.compile(r"[一-鿿\u3000-\u303f\uff00-\uffef]")
FORMAT_SPECIFIER = re.compile(r"%(?:lld|llu|ld|lu|d|u|@|[0-9.]*f)")
STRINGS_ENTRY = re.compile(r'"((?:[^"\\]|\\.)*)"\s*=')


def string_literals(line):
    """逐字符扫描出这一行的字符串字面量，遇到字符串外的 `//` 即停。

    不能只用正则找 `"..."`：行尾注释里的中文（"不重复报"提升""）会被当成待翻译文案，
    而注释本就不参与查表。反过来也不能先按 `//` 截断整行——`"https://..."` 这种
    字面量里就带 `//`。只有按字符串状态扫描才两边都对。
    """
    literals, i, n = [], 0, len(line)
    while i < n:
        char = line[i]
        if char == "/" and i + 1 < n and line[i + 1] == "/":
            break
        if char != '"':
            i += 1
            continue
        i += 1
        start = i
        while i < n:
            if line[i] == "\\":
                i += 2
                continue
            if line[i] == '"':
                break
            i += 1
        if i >= n:  # 该行字符串未闭合（多行字符串等），放弃这一行
            break
        literals.append(line[start:i])
        i += 1
    return literals


def normalize_key(text):
    return FORMAT_SPECIFIER.sub(PLACEHOLDER, text)


def normalize_literal(text):
    """把 Swift 的 `\\(expr)` 插值换成占位符（表达式内部可含括号，按配对扫描）。"""
    out, i = [], 0
    while i < len(text):
        if text.startswith("\\(", i):
            depth, j = 0, i + 1
            while j < len(text):
                if text[j] == "(":
                    depth += 1
                elif text[j] == ")":
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            out.append(PLACEHOLDER)
            i = j + 1
        else:
            out.append(text[i])
            i += 1
    return normalize_key("".join(out))


def load_allowlist():
    path = ROOT / "scripts" / "localization_allowlist.txt"
    if not path.exists():
        return set()
    return {
        normalize_key(line.strip())
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    }


def load_translated_keys(module):
    """`.strings` 的 key 加上同目录 `.stringsdict`（复数规则）的顶层 key。"""
    lproj = ROOT / "Sources" / module / "Resources" / "en.lproj"
    path = lproj / "Localizable.strings"
    if not path.exists():
        return None
    keys = {
        normalize_key(m.group(1))
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.startswith('"') and (m := STRINGS_ENTRY.match(line))
    }
    plurals = lproj / "Localizable.stringsdict"
    if plurals.exists():
        keys |= {normalize_key(key) for key in plistlib.loads(plurals.read_bytes())}
    return keys


def duplicate_keys(table):
    """保留原始 key 比较，避免把不同格式符的合法条目误当重复。"""
    path = ROOT / "Sources" / table / "Resources" / "en.lproj" / "Localizable.strings"
    seen, duplicates = {}, []
    if not path.exists():
        return duplicates
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        match = STRINGS_ENTRY.match(line)
        if match:
            key = match.group(1)
            if key in seen:
                duplicates.append((key, seen[key], lineno))
            else:
                seen[key] = lineno
    return duplicates


def unused_keys(table, allowlist):
    """译文表里有、但对应模块源码中已没有任何字面量引用的 key（死条目）。

    死条目不影响运行，但会误导维护者：改文案时以为英文"早就有了"，实际已无人引用
    （此前 Widget 表里的「现场读取」就是这样留下的）。只看字面量出现与否，与缺译检查
    用同一套归一化。"""
    modules = [m for m in MODULES if TABLE_MODULE.get(m, m) == table]
    literals = set()
    for module in modules:
        for path in (ROOT / "Sources" / module).rglob("*.swift"):
            for line in path.read_text(encoding="utf-8").splitlines():
                stripped = line.lstrip()
                if stripped.startswith("//") or stripped.startswith("*"):
                    continue
                literals.update(normalize_literal(lit) for lit in string_literals(line))
    keys = load_translated_keys(table) or set()
    return sorted(k for k in keys if k not in literals and k not in allowlist)


def scan_module(module, allowlist):
    table = TABLE_MODULE.get(module, module)
    keys = load_translated_keys(table)
    if keys is None:
        return [(f"Sources/{table}", "缺少 Resources/en.lproj/Localizable.strings")]
    missing = []
    for path in sorted((ROOT / "Sources" / module).rglob("*.swift")):
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            stripped = line.lstrip()
            if stripped.startswith("//") or stripped.startswith("*"):
                continue
            for literal in string_literals(line):
                if not CJK.search(literal):
                    continue
                normalized = normalize_literal(literal)
                if normalized in keys or normalized in allowlist:
                    continue
                missing.append((f"{path.relative_to(ROOT)}:{lineno}",
                                normalized.replace(PLACEHOLDER, "%@")))
    return missing


def main():
    allowlist = load_allowlist()
    failed = False
    for module in MODULES:
        missing = scan_module(module, allowlist)
        if not missing:
            continue
        failed = True
        print(f"{module}：以下中文文案在 en.lproj/Localizable.strings 里没有对应译文")
        for where, text in missing:
            print(f"  {where}\n    {text}")
        print()
    for table in sorted({TABLE_MODULE.get(m, m) for m in MODULES}):
        duplicates = duplicate_keys(table)
        if duplicates:
            failed = True
            print(f"{table}：以下译文 key 重复定义，请合并为一个条目")
            for key, first, repeated in duplicates:
                print(f"    {key}（第 {first}、{repeated} 行）")
            print()
        dead = unused_keys(table, allowlist)
        if not dead:
            continue
        failed = True
        print(f"{table}：以下译文条目在源码中已无引用（死条目），请删除")
        for key in dead:
            print(f"    {key.replace(PLACEHOLDER, '%@')}")
        print()
    if failed:
        print("补齐译文条目、删除死条目，或把确实不该翻译的字面量加进 scripts/localization_allowlist.txt。")
        return 1
    print("本地化检查通过：所有中文文案都有英文译文。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
