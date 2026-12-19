from pathlib import Path

files_to_check = [Path("kernel/signal.c"), Path("kernel/ptrace.c")]
found_any = False

for path in files_to_check:
    if not path.exists():
        print(f"SKIP: {path} not found")
        continue

    src = path.read_text()
    lines = src.splitlines()

    # Print matching lines so we can see the exact 4.14 code in build logs
    matches = [
        (i + 1, line)
        for i, line in enumerate(lines)
        if "freezable_schedule" in line or "cgroup_leave_frozen" in line
    ]
    if matches:
        print(f"=== Matches in {path} ===")
        for lineno, text in matches:
            print(f"  {lineno}: {text}")

    if "cgroup_leave_frozen(true)" in src:
        print(f"INFO: cgroup_leave_frozen(true) already present in {path}")
        found_any = True
        continue

    # Only patch if cgroup_leave_frozen exists in this kernel tree
    if "freezable_schedule();" in src and "cgroup_leave_frozen" in src:
        path.write_text(
            src.replace(
                "freezable_schedule();",
                "freezable_schedule();\n\tcgroup_leave_frozen(true);",
                1,
            )
        )
        print(f"SUCCESS: Patched {path}")
        found_any = True

if not found_any:
    print("DIAGNOSTIC: Neither freezable_schedule()+cgroup_leave_frozen() was patched.")
