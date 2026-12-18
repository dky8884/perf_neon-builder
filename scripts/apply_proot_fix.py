from pathlib import Path

ptrace_path = Path("kernel/ptrace.c")
if not ptrace_path.exists():
  raise SystemExit("kernel/ptrace.c not found")

src = ptrace_path.read_text()

target = "freezable_schedule();"
replacement = "freezable_schedule();\n\tcgroup_leave_frozen(true);"

if "cgroup_leave_frozen(true)" in src:
  print("Patch already present in kernel/ptrace.c")
elif target in src:
  ptrace_path.write_text(src.replace(target, replacement, 1))
  print("Successfully applied cgroup_leave_frozen(true) fix!")
else:
  print("WARNING: Target line not found in kernel/ptrace.c")
