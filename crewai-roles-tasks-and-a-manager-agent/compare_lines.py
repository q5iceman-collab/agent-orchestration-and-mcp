from pathlib import Path

ROOT = Path(__file__).resolve().parent
KNOWN = [("OpenAI Agents SDK", 78), ("LangGraph", 107)]

def count_app_lines(path: Path) -> int:
    return sum(1 for line in path.read_text(encoding="utf-8").splitlines()
               if line.strip() and not line.lstrip().startswith("#"))

counts = KNOWN + [("CrewAI", count_app_lines(ROOT / "crew_team.py"))]
print("\nSAMPLE IMPLEMENTATION SIZE (nonblank, noncomment lines)")
for label, count in counts:
    print(f"{label:<23} {count:>4} lines")
print("These counts describe these sample files only; they are not a framework-wide ranking.")
