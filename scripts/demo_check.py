"""Run every viva scenario live (real retrieval + real LLM) and write docs/DEMO_REPORT.md.

    python scripts/demo_check.py              # all scenarios, English and Hindi
    python scripts/demo_check.py --pause 25   # seconds between LLM calls (Groq free-tier limits)

Checks per run: answer language, at least one expected provision applied or
retrieved, no unverified citations, next steps present. Nothing is hardcoded:
the report records what the pipeline actually produced today.
"""

import argparse
import io
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pause", type=float, default=20.0)
    parser.add_argument("--only", help="comma-separated scenario ids")
    args = parser.parse_args()

    from src.agentic import NyayaAgentWorkflow
    from src.demo import DEMO_SCENARIOS, scenario_query
    from src.engine import NyayaEngine
    from src.language import LANG_HI, detect_language, devanagari_share
    from src.reasoning import LegalAnalysis

    engine = NyayaEngine()
    engine.ensure_index()
    if engine.llm is None:
        print("No GROQ_API_KEY configured: the demo check needs the live model.")
        return 1
    workflow = NyayaAgentWorkflow(engine)
    scenarios = [s for s in DEMO_SCENARIOS if not args.only or s["id"] in args.only.split(",")]

    lines = [f"# BoloNyay viva demo report\n\nGenerated {datetime.now():%Y-%m-%d %H:%M} by `scripts/demo_check.py` "
             "from live runs (real retrieval, real LLM). Nothing in this report is hardcoded.\n"]
    summary_rows, failures, first = [], 0, True
    for scenario in scenarios:
        for code in ("en", "hi"):
            if not first:
                time.sleep(args.pause)
            first = False
            query = scenario_query(scenario, code)
            language = detect_language(query)
            started = time.perf_counter()
            result = workflow.run(query, language=language)
            seconds = time.perf_counter() - started
            a = LegalAnalysis.from_dict(result["legal_analysis"])
            retrieved = [s["label"] for s in result["sources"]]
            applied = [p.label for p in a.applicable]
            expected = {(sid, num) for sid, num in scenario["expect_any"]}
            hit_keys = {(s["key"].split(":")[0], s["key"].split(":")[2]) for s in result["sources"]}
            checks = {
                "language": (devanagari_share(a.summary) > 0.5) == (language == LANG_HI),
                "llm_answer": a.generated and a.structured,
                "grounded": not a.unverified_citations,
                "next_steps": bool(a.next_steps),
                "retrieval": bool(expected & hit_keys) if expected else bool(a.not_covered),
            }
            ok = all(checks.values())
            failures += not ok
            status = "PASS" if ok else "CHECK: " + ", ".join(k for k, v in checks.items() if not v)
            title = scenario["title_hi"] if code == "hi" else scenario["title_en"]
            print(f"[{status}] {scenario['id']}/{code} ({seconds:.1f}s) applied={applied}")
            summary_rows.append(f"| {scenario['id']} | {code} | {', '.join(applied) or '—'} | "
                                f"{len(a.missing_facts)} | {seconds:.1f}s | {status} |")
            lines += [
                f"\n## {title} ({'Hindi' if code == 'hi' else 'English'})\n",
                f"**Question:** {query}\n",
                f"**Retrieved:** {', '.join(retrieved) or '—'}  \n**Applied (verified):** {', '.join(applied) or '—'}  \n"
                f"**Unverified citations:** {', '.join(a.unverified_citations) or 'none'}  \n"
                f"**Outside corpus:** {'; '.join(a.not_covered) or '—'}  \n**Time:** {seconds:.1f}s — **{status}**\n",
                f"**Summary:** {a.summary}\n",
            ]
            lines += [f"- *{p.label}* — {p.why}" for p in a.applicable]
            if a.missing_facts:
                lines.append("\n**Follow-up questions:** " + " / ".join(a.missing_facts))
            if a.next_steps:
                lines.append("\n**Next steps:**\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(a.next_steps, 1)))

    table = ["\n## Summary\n", "| Scenario | Lang | Applied provisions | Follow-ups | Time | Result |",
             "|---|---|---|---|---|---|"] + summary_rows
    report = "\n".join(lines[:1] + table + lines[1:]) + "\n"
    out = ROOT / "docs" / "DEMO_REPORT.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text(report, encoding="utf-8")
    print(f"\n{len(summary_rows) - failures}/{len(summary_rows)} runs passed. Report: {out}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
