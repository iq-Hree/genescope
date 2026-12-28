"""Run the real pages without a browser and check what they display."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from modules.sequence_input import SequenceRecord

ROOT = Path(__file__).resolve().parent.parent


def open_analysis(**state) -> AppTest:
    app = AppTest.from_file(str(ROOT / "views" / "analyse.py"), default_timeout=30)
    for key, value in state.items():
        app.session_state[key] = value
    return app.run()


def paste(app: AppTest, text: str) -> AppTest:
    app.text_area[0].set_value(text)
    next(b for b in app.button if b.label == "Analyse").click()
    return app.run()


def metrics(app: AppTest) -> dict[str, str]:
    return {m.label: m.value for m in app.metric}


def test_home_page_starts():
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    assert not app.exception


def test_methods_page_starts():
    app = AppTest.from_file(str(ROOT / "views" / "methods.py"), default_timeout=30).run()
    assert not app.exception


def test_pasted_sequence_is_analysed():
    app = paste(open_analysis(), "atgaaa taaN")
    assert not app.exception
    shown = metrics(app)
    assert shown["Length"] == "10 nt"
    assert shown["GC content"] == "10.00%"
    assert shown["Longest"] == "2 aa"


def test_error_replaces_old_results():
    app = paste(open_analysis(), "ATGAAATAA")
    app = paste(app, "ATG123")
    assert "invalid characters" in app.error[0].value
    assert not app.metric


@pytest.mark.parametrize("sequence", ["A", "NNN", "ATGAAA", "ATGAAATAA" * 11_111])
def test_edge_cases_display(sequence):
    app = open_analysis(records=[SequenceRecord("<b>odd</b> name", sequence)])
    assert not app.exception


def test_uploaded_fasta_with_two_records():
    app = open_analysis()
    app.file_uploader[0].set_value(("two.fasta", b">first\nATGC\n>second\nGGGG\n", "text/plain"))
    next(b for b in app.button if b.label == "Analyse file").click()
    app.run()
    assert not app.exception
    assert metrics(app)["GC content"] == "50.00%"
    app.selectbox[0].select_index(1).run()
    assert metrics(app)["GC content"] == "100.00%"
