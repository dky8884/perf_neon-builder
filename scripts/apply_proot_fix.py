from pathlib import Path

path = Path("kernel/signal.c")
if not path.exists():
    raise SystemExit("kernel/signal.c not found")

lines = path.read_text().splitlines()
new_lines = []
patched = 0

for i, line in enumerate(lines):
    new_lines.append(line)
    # Match exact standalone freezable_schedule(); calls
    if line.strip() == "freezable_schedule();":
        # Check if the very next non-empty line already calls cgroup_leave_frozen
        next_line = lines[i + 1].strip() if i + 1 < len(lines) else ""
        if "cgroup_leave_frozen" not in next_line:
            indent = line[: len(line) - len(line.lstrip())]
            new_lines.append(f"{indent}cgroup_leave_frozen(true);")
            print(f"PATCHED after line {i + 1}: added cgroup_leave_frozen(true);")
            patched += 1
        else:
            print(f"SKIP line {i + 1}: already followed by {next_line}")

if patched > 0:
    path.write_text("\n".join(new_lines) + "\n")
    print(f"SUCCESS: Patched {patched} location(s) in kernel/signal.c")
else:
    print("INFO: No unpatched freezable_schedule(); calls found.")
