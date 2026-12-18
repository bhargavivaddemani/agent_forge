"""Live demo of the hostel leave agent.

  python -m forge.demo_hostel --student S101 --days 2 --reason "sister's wedding" --fake-model
  python -m forge.demo_hostel --student S101 --days 2 --reason "sister's wedding" --gemini --mcp
"""
import argparse
import json
from pathlib import Path

from .gemini import gemini_complete
from .judge import make_judge
from .live import load_module
from .tools.leave_records import get_leave_days

AGENT = Path(__file__).resolve().parent.parent / "generated" / "hostel_leave_request.py"

RULES = {
    "check_2": lambda state: bool(state["request"].get("exam_week")),
    "check_3": lambda state: state["facts"]["leave_records"].get("leave_days_left", 0) <= 0,
    "check_4": lambda state: state["request"].get("days", 0) > 3,
}


def run(request: dict, judge, tool, agent_path: Path = AGENT) -> dict:
    module = load_module(agent_path)
    module.RULES.update(RULES)
    module.JUDGE = judge
    module.TOOLS["leave_records"] = tool
    return module.app.invoke({"request": request})


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="demo_hostel")
    parser.add_argument("--student", required=True)
    parser.add_argument("--days", type=int, required=True)
    parser.add_argument("--reason", required=True)
    parser.add_argument("--exam-week", action="store_true")
    model = parser.add_mutually_exclusive_group(required=True)
    model.add_argument("--gemini", action="store_true", help="use Gemini (needs GEMINI_API_KEY)")
    model.add_argument("--fake-model", action="store_true", help="always answer yes, no key needed")
    parser.add_argument("--mcp", action="store_true", help="call the tool through the MCP server")
    args = parser.parse_args(argv)

    complete = gemini_complete() if args.gemini else (lambda prompt: "yes")
    if args.mcp:
        from .tools.mcp_client import mcp_leave_records as tool
    else:
        def tool(state: dict) -> dict:
            return get_leave_days(state["request"]["student_id"])
    request = {"student_id": args.student, "days": args.days, "reason": args.reason,
               "exam_week": args.exam_week}
    out = run(request, make_judge(complete), tool)
    print(json.dumps({"result": out["result"], "trace": out["trace"], "facts": out.get("facts"),
                      "tool_error": out.get("tool_error")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
