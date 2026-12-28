from datetime import date

import pytest

from modules.config import INSULIN_CDS, LIMITATIONS
from modules.orf import find_orfs
from modules.report import build_pdf_report, build_text_report
from modules.sequence_input import SequenceRecord
from modules.transform import complement, reverse_complement

WHEN = date(2026, 1, 5)


def test_text_report_contains_every_required_part():
    record = SequenceRecord("Insulin", INSULIN_CDS)
    report = build_text_report(record, find_orfs(INSULIN_CDS), 1, WHEN)
    for expected in ["GeneScope", "2026-01-05", "333 bases", "GC content", "AT content",
                     "RNA TRANSCRIPT", "TRANSLATION", "OPEN READING FRAMES", LIMITATIONS[0]]:
        assert expected in report
    assert complement(INSULIN_CDS)[:60] in report
    assert reverse_complement(INSULIN_CDS)[:60] in report


@pytest.mark.parametrize(
    ("name", "sequence"),
    [
        ("Insulin", INSULIN_CDS),
        ("Too short", "AT"),
        ("Non-Latin \u09a1\u09bf\u098f\u09a8\u098f \U0001f9ec", "ATGNNNTAA"),
        ("long_" * 200, "ATGAAATAA" * 2000),
    ],
)
def test_pdf_is_created_for_normal_and_awkward_input(name, sequence):
    data = build_pdf_report(SequenceRecord(name, sequence), find_orfs(sequence), 1, WHEN)
    assert data.startswith(b"%PDF")
