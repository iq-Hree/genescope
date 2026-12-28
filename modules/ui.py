"""Small HTML helpers shared by the pages. Only validated sequences reach them."""

from pathlib import Path

import streamlit as st

from modules.config import BASE_COLOURS
from modules.transform import complement

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def load_css() -> None:
    st.html(ASSETS / "style.css")
    # Share the base colours with the stylesheet. U in RNA matches T in DNA.
    rules = "".join(f".b{base} {{ color: {colour}; }}" for base, colour in BASE_COLOURS.items())
    st.html(f"<style>{rules} .bU {{ color: {BASE_COLOURS['T']}; }}</style>")


def colour_bases(sequence: str) -> str:
    """Wrap each run of identical bases in a coloured span."""
    out, start = [], 0
    for i in range(1, len(sequence) + 1):
        if i == len(sequence) or sequence[i] != sequence[start]:
            out.append(f'<span class="b{sequence[start]}">{sequence[start:i]}</span>')
            start = i
    return "".join(out)


def sequence_view(sequence: str, protein: bool = False) -> None:
    """Show letters in numbered groups of ten, the layout sequence databases use."""
    groups = []
    for i in range(0, len(sequence), 10):
        letters = sequence[i : i + 10]
        if protein:
            body = letters.replace("*", '<span class="gs-stop">*</span>')
        else:
            body = colour_bases(letters)
        groups.append(f'<span class="gs-group" data-n="{i + 1}">{body}</span>')
    st.html(f'<div class="gs-seq" tabindex="0">{"".join(groups)}</div>')


def strand_view(sequence: str, length: int = 50) -> None:
    """Show the start of both strands with their base pairs lined up."""
    top = sequence[:length]
    more = "..." if len(sequence) > length else ""
    pairs = "".join(" " if base == "N" else "|" for base in top)
    st.html(
        f'<pre class="gs-strands" tabindex="0">Input       5\' {colour_bases(top)}{more} 3\'\n'
        f'               <span class="gs-dim">{pairs}</span>\n'
        f"Complement  3' {colour_bases(complement(top))}{more} 5'</pre>"
    )
