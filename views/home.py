"""Landing page. Every example result is calculated live from human insulin."""

import streamlit as st

from modules.analysis import analyse_composition
from modules.config import BASE_COLOURS, EXAMPLES, INSULIN_CDS
from modules.helix3d import describe_pairs, hero
from modules.orf import find_orfs
from modules.sequence_input import parse_sequences
from modules.transform import reverse_complement, transcribe, translate
from modules.ui import colour_bases

with st.container(key="hero"):
    pressed = hero(INSULIN_CDS)
if pressed:
    if pressed == "example":
        st.session_state.pop("error", None)
        st.session_state["records"] = parse_sequences(EXAMPLES["Human insulin coding sequence"])
    st.switch_page("views/analyse.py")

# --- From bases to protein ---
codons = describe_pairs(INSULIN_CDS, 1, 24)[::3]
st.html(
    """<section class="gs-section"><h2>Three bases become one amino acid</h2>
    <p class="gs-sub">These are the first eight codons of human insulin, as the app reads them.</p>
    <div class="gs-codons"><div class="gs-codon gs-rowname"><span>DNA</span><span>RNA</span><span>Protein</span></div>"""
    + "".join(
        f'<div class="gs-codon"><span>{colour_bases(c["codon"])}</span>'
        f'<span>{colour_bases(transcribe(c["codon"]))}</span><b>{c["aa"]}</b></div>'
        for c in codons
    )
    + "</div></section>"
)

# --- What the app does ---
comp = analyse_composition(INSULIN_CDS)
longest = max(find_orfs(INSULIN_CDS).orfs, key=lambda orf: orf.length_aa)
bar = "".join(
    f'<i style="flex:{n};background:{BASE_COLOURS[base]}"><span>{base}</span></i>'
    for base, n in comp.counts.items() if n
)
st.html(
    f"""<section class="gs-section"><h2>What you can do</h2>
    <p class="gs-sub">The results shown here are for the human insulin coding sequence.</p>
    <div class="gs-features">
    <div class="gs-feature wide"><h3>Measure composition</h3>
      <p>Count every base and see how much of the sequence is G and C.</p>
      <div class="gs-out"><b>{comp.gc_percent:.1f}%</b> GC in {comp.length} bases<div class="gs-bar">{bar}</div></div></div>
    <div class="gs-feature"><h3>Find open reading frames</h3>
      <p>Search three forward frames, from ATG to the next in-frame stop.</p>
      <div class="gs-out"><b>{longest.length_aa}</b> amino acids<br>Positions {longest.start} to {longest.end}</div></div>
    <div class="gs-feature"><h3>Convert strands</h3>
      <p>Get the complement, reverse complement and RNA.</p>
      <div class="gs-out">{colour_bases(reverse_complement(INSULIN_CDS)[:18])}...</div></div>
    <div class="gs-feature"><h3>Translate codons</h3>
      <p>Read any forward frame with the standard genetic code.</p>
      <div class="gs-out">{translate(INSULIN_CDS)[:18]}...</div></div>
    <div class="gs-feature"><h3>Download a report</h3>
      <p>Save the results together with their limitations.</p>
      <div class="gs-out">PDF, text and CSV</div></div>
    </div></section>"""
)

# --- Method and disclaimer ---
st.html(
    """<section class="gs-section gs-method"><div><h2>How it works</h2>
    <p class="gs-sub">The calculations follow published rules, so the same input always gives the same result.</p></div>
    <dl>
    <dt>Check</dt><dd>Spaces are removed. Anything other than A, T, G, C or N is reported with its position.</dd>
    <dt>Calculate</dt><dd>Percentages use the full sequence length. Biopython converts strands and applies the standard genetic code.</dd>
    <dt>Search</dt><dd>Each forward frame is read three bases at a time, from ATG to the next TAA, TAG or TGA.</dd>
    <dt>Test</dt><dd>Automated tests compare results with the full codon table and the published human insulin protein.</dd>
    </dl></section>"""
)
st.page_link("views/methods.py", label="Read the full methods")
st.html(
    """<div class="gs-notice"><strong>For education only.</strong> GeneScope is an independent
    student project. It is not clinically validated and cannot identify genes or diagnose disease.
    Do not enter patient data or private genetic data.</div>"""
)
