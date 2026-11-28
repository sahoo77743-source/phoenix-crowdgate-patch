#!/usr/bin/env python3
"""Crowd veto only when the dislocation is real.
Basis 0.15% -> 0.40%. Short funding -0.01% -> -0.05%. Long funding stays.
"""
import os
import shutil
import py_compile

TARGET = "main.py"
BACKUP = "main.py.bak_crowdgate"

PAIRS = [
    ("    CROWD_BASIS_ABS = 0.0015\n", "    CROWD_BASIS_ABS = 0.0040\n", "basis"),
    ("    CROWD_FUNDING_SHORT = -0.00010\n", "    CROWD_FUNDING_SHORT = -0.00050\n", "short"),
    (
        'float(getattr(config, "CROWD_BASIS_ABS", 0.0015))',
        'float(getattr(config, "CROWD_BASIS_ABS", 0.0040))',
        "basis default",
    ),
    (
        'float(getattr(config, "CROWD_FUNDING_SHORT", -0.00010))',
        'float(getattr(config, "CROWD_FUNDING_SHORT", -0.00050))',
        "short default",
    ),
]


def fail(msg):
    shutil.copy2(BACKUP, TARGET)
    print(msg)
    print(f"restored from {BACKUP} — bot file was not changed")


def put(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise RuntimeError(f"{label} count={n}")
    return text.replace(old, new, 1)


def main():
    if not os.path.exists(TARGET):
        print(f"STOPPED missing {TARGET}")
        return
    shutil.copy2(TARGET, BACKUP)
    text = open(TARGET, encoding="utf-8").read().replace("\r\n", "\n").replace("\r", "\n")
    if "CROWD_BASIS_ABS = 0.0040" in text:
        fail("STOPPED crowd gate patch is already in this file")
        return
    try:
        for old, new, label in PAIRS:
            text = put(text, old, new, label)
    except RuntimeError as e:
        fail(f"STOPPED {e}")
        return
    if "CROWD_FUNDING_LONG = 0.00030" not in text:
        fail("STOPPED long funding line missing")
        return
    open(TARGET, "w", encoding="utf-8").write(text)
    try:
        py_compile.compile(TARGET, doraise=True)
    except Exception as e:
        fail(f"STOPPED compile: {e}")
        return
    print("DONE pieces=4")
    print(f"backup={BACKUP}")


if __name__ == "__main__":
    main()
