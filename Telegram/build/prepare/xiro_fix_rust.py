#!/usr/bin/env python3
"""XiroGram CI fix: crates.io yanked serde 1.0.229 while wallet-engine pins it exactly.

prepare.py is patched in the runner checkout *after* CACHE_KEY was computed, so the
Libraries cache key stays intact; the wallet-engine stage then relaxes the exact pin
in its Cargo.toml right before tdesktop_rust resolves dependencies.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
PREPARE = HERE / "prepare.py"
MARK = "git apply ../patches/wallet-engine.patch"
# Inserted into prepare.py's triple-quoted stage script, so backslashes are doubled.
INJECT = 'python "%TBUILD%\\\\%REPO_NAME%\\\\Telegram\\\\build\\\\prepare\\\\xiro_fix_rust.py" cargo-fix'


def patch_prepare():
    text = PREPARE.read_text(encoding="utf-8")
    if "xiro_fix_rust.py" in text:
        print("prepare.py already patched")
        return 0
    lines = text.splitlines(keepends=True)
    out = []
    hits = 0
    for line in lines:
        out.append(line)
        if MARK in line:
            hits += 1
            nl = "\r\n" if line.endswith("\r\n") else "\n"
            indent = line[: len(line) - len(line.lstrip(" "))]
            out.append(indent + INJECT + nl)
    if hits != 1:
        print("ERROR: expected 1 wallet-engine patch line, found %d" % hits)
        return 1
    with open(PREPARE, "w", encoding="utf-8", newline="") as f:
        f.write("".join(out))
    print("prepare.py patched OK")
    return 0


def cargo_fix():
    p = pathlib.Path("Cargo.toml")
    if not p.is_file():
        print("ERROR: Cargo.toml not found in", pathlib.Path.cwd())
        return 1
    s = p.read_text(encoding="utf-8")
    s2 = s.replace('"=1.0.229"', '"1.0.229"')
    if s2 == s:
        print("Cargo.toml: no exact serde pin found")
    else:
        p.write_text(s2, encoding="utf-8")
        print("Cargo.toml: serde exact pin relaxed")
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "patch-prepare":
        sys.exit(patch_prepare())
    if cmd == "cargo-fix":
        sys.exit(cargo_fix())
    print("usage: xiro_fix_rust.py patch-prepare|cargo-fix")
    sys.exit(2)
