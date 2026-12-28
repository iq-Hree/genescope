"""3D DNA model. Python prepares the biology; assets/helix.js draws it."""

from pathlib import Path

import streamlit as st
from Bio.SeqUtils import seq3

from modules.config import BASE_COLOURS
from modules.transform import complement, translate

ASSETS = Path(__file__).resolve().parent.parent / "assets"
EXPLORER_PAIRS = 60

_CARD = """
<div class="gx-card">
  <div class="gx-pos"></div>
  <div class="gx-pair"><span class="gx-b1"></span><i></i><span class="gx-b2"></span></div>
  <div><p class="gx-names"></p><p class="gx-bonds"></p></div>
  <p class="gx-codon"></p>
  <div class="gx-controls">
    <button type="button" class="gx-prev" aria-label="Previous base pair"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button>
    <button type="button" class="gx-next" aria-label="Next base pair"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></button>
    <button type="button" class="gx-turn">Turn</button>
  </div>
</div>"""

_HERO_HTML = f"""
<section class="gx" data-mode="hero">
  <img class="gx-still" alt="">
  <canvas role="img" aria-label="3D model of the start of the human insulin coding sequence. Use the buttons to step through base pairs."></canvas>
  <div class="gx-inner">
    <h1>Read what a DNA sequence says</h1>
    <p class="gx-lead">Paste a sequence to measure its composition, translate it into protein and find open reading frames.</p>
    <div class="gx-actions">
      <button type="button" class="gx-main" data-action="start">Start analysis</button>
      <button type="button" class="gx-second" data-action="example">Try human insulin</button>
    </div>
    <p class="gx-hint">This model is the start of the human insulin gene's coding sequence.<br>Drag to turn it. Point at or tap a base pair to read it.</p>
    {_CARD}
  </div>
</section>"""

_EXPLORER_HTML = f"""
<section class="gx" data-mode="explorer">
  <div class="gx-view">
    <canvas role="img" aria-label="3D model of the selected part of your sequence. Use the buttons to step through base pairs."></canvas>
    <p class="gx-off">3D is not available in this browser. The details below still work.</p>
  </div>
  {_CARD}
</section>"""

_CSS = (ASSETS / "helix.css").read_text(encoding="utf-8")
_JS = (ASSETS / "helix.js").read_text(encoding="utf-8")
_hero = st.components.v2.component("genescope_hero", html=_HERO_HTML, css=_CSS, js=_JS)
_explorer = st.components.v2.component("genescope_explorer", html=_EXPLORER_HTML, css=_CSS, js=_JS)


def _amino_acid(codon: str) -> str:
    letter = translate(codon)
    return {"*": "stop", "X": "unknown"}.get(letter) or seq3(letter)


def describe_pairs(sequence: str, first: int = 1, count: int = EXPLORER_PAIRS) -> list[dict]:
    """List base pairs with the frame 1 codon each belongs to. `first` counts from 1."""
    pairs = []
    for index in range(first - 1, min(first - 1 + count, len(sequence))):
        codon_start = index - index % 3
        codon = sequence[codon_start : codon_start + 3]
        complete = len(codon) == 3
        pairs.append(
            {
                "b": sequence[index],
                "p": complement(sequence[index]),
                "codon": codon if complete else "",
                "aa": _amino_acid(codon) if complete else "",
            }
        )
    return pairs


def hero(sequence: str) -> str | None:
    """Show the landing hero. Returns "start" or "example" when a button is pressed."""
    result = _hero(
        key="hero_model", data={"pairs": describe_pairs(sequence, 1, 45), "first": 1, "selected": 7,
                          "colours": BASE_COLOURS},
        on_start_change=lambda: None, on_example_change=lambda: None,
    )
    return "start" if result.start else "example" if result.example else None


def explorer(sequence: str, first: int) -> None:
    pairs = describe_pairs(sequence, first)
    _explorer(key="explorer", data={"pairs": pairs, "first": first, "selected": min(10, len(pairs) - 1),
                                    "colours": BASE_COLOURS})
