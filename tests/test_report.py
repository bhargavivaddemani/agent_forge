from forge.archetypes import classify
from forge.extractor import extract
from forge.report import build_report, place_fact

NOTES = (
    "Discovery session: tiny\nIf the amount is under 5000, approve it.\n"
    "Not sure who signs off.\n"
)


def test_place_fact_rules():
    assert place_fact("search the knowledge base first")[0] == "RAG"
    assert place_fact("Every ticket is classified as hardware or software")[0] == "ontology"
    assert place_fact("the amount is under 5000")[0] == "prompt"
    assert place_fact("send a welcome email")[0] == "prompt"


def test_report_has_all_sections():
    task_map = extract(NOTES)
    report = build_report(task_map, classify(task_map))
    for heading in ("# Workflow report: tiny", "## Task map", "## Where each fact should live",
                    "## Open questions for the expert"):
        assert heading in report
    assert "Not sure who signs off." in report
