#!/bin/bash
# 不需要 Xcode。隔离运行真实打包脚本，只模拟工具链，不读写工作区 build/。
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
root="$tmp/CableScope test"
export BIN_PATH_STUB="$root/Swift products"
resources="$root/build/CableScope.app/Contents/Resources"
app_bundle=CableScope_CableScopeApp.bundle
kit_bundle=CableScope_CableKit.bundle
app="$BIN_PATH_STUB/$app_bundle"
mkdir -p "$root/scripts" "$tmp/tools" "$BIN_PATH_STUB/$kit_bundle"
cp scripts/bundle_app.sh "$root/scripts/"
touch "$BIN_PATH_STUB/CableScopeApp"
cp -R Sources/CableKit/Resources/en.lproj "$BIN_PATH_STUB/$kit_bundle/"

# PATH 白名单避免调用开发机上的 xcodegen、xcodebuild 或 codesign。
for tool in basename cat cp date dirname mkdir rm; do
    ln -s "$(command -v "$tool")" "$tmp/tools/$tool"
done
cat > "$tmp/tools/swift" <<'SH'
#!/bin/bash
[[ " $* " == *" --disable-sandbox "* ]] || exit 2
if [[ " $* " == *" --show-bin-path "* ]]; then
    echo "$BIN_PATH_STUB"
fi
SH
cat > "$tmp/tools/codesign" <<'SH'
#!/bin/bash
echo "$*" >> "$BIN_PATH_STUB/sign.log"
SH
chmod +x "$tmp/tools/swift" "$tmp/tools/codesign"

bundle() {
    rm -f "$BIN_PATH_STUB/sign.log"
    PATH="$tmp/tools" CODESIGN_IDENTITY="${2:-}" SWIFT_BUILD_FLAGS=--disable-sandbox \
        "$root/scripts/bundle_app.sh" "$1" > "$tmp/log" 2>&1
}

fail() {
    cat "$tmp/log" >&2
    echo "FAIL: $*" >&2
    exit 1
}

for layout in flat nested both; do
    rm -rf "$app"
    src="$app"
    config=release
    if [[ "$layout" != flat ]]; then
        src="$app/Contents/Resources"
        config=debug
    fi
    if [[ "$layout" == both ]]; then
        mkdir -p "$app/en.lproj"
        echo 'wrong layout' > "$app/en.lproj/Localizable.strings"
    fi
    mkdir -p "$src/fr.lproj"
    cp -R Sources/CableScopeApp/Resources/en.lproj "$src/"
    echo 'extra locale' > "$src/fr.lproj/Other.strings"
    identity=""
    if [[ "$layout" == flat ]]; then identity="Test Identity"; fi
    bundle "$config" "$identity" || fail "$layout: build"
    [[ -s "$BIN_PATH_STUB/sign.log" ]] || fail "$layout: signing skipped"
    grep -Fq -- "--sign ${identity:--} " "$BIN_PATH_STUB/sign.log" || fail "$layout: signing identity"
    diff -r "$src/en.lproj" "$resources/en.lproj" || fail "$layout: main English"
    diff -r "$src/fr.lproj" "$resources/fr.lproj" || fail "$layout: extra locale"
    diff -r "$app" "$resources/$app_bundle" || fail "$layout: App bundle"
    diff -r "$BIN_PATH_STUB/$kit_bundle" "$resources/$kit_bundle" || fail "$layout: Kit bundle"
    echo "PASS: $layout"
done

# 保留上次构建的 .app 和独立的 Kit 译文，二者都不能掩盖缺失的 App 资源。
reject() {
    if bundle release; then fail "$1: build succeeded"; fi
    [[ ! -e "$BIN_PATH_STUB/sign.log" ]] || fail "$1: reached codesign"
    grep -Fq "Contents/Resources/en.lproj/$2" "$tmp/log" || fail "$1: missing diagnostic"
    echo "PASS: $1"
}

rm -rf "$app/en.lproj"
english="$src/en.lproj"
: > "$english/Localizable.stringsdict"
reject empty-plurals Localizable.stringsdict
rm "$english/Localizable.stringsdict"
reject missing-plurals Localizable.stringsdict
cp Sources/CableScopeApp/Resources/en.lproj/Localizable.stringsdict "$english/"
: > "$english/Localizable.strings"
reject empty-strings Localizable.strings
rm "$english/Localizable.strings"
reject missing-strings Localizable.strings
rm -rf "$english"
reject missing-english Localizable.strings
rm -rf "$src/fr.lproj"
reject no-locales Localizable.strings
rm -rf "$app"
reject missing-app-bundle Localizable.strings
