"""Analysis workspace: input on the left, results on the right."""

import html
from datetime import date

import pandas as pd
import streamlit as st

from modules import charts
from modules.analysis import analyse_composition
from modules.config import EXAMPLES, LIMITATIONS, MAX_SEQUENCE_LENGTH
from modules.helix3d import EXPLORER_PAIRS, explorer
from modules.orf import find_orfs
from modules.report import build_pdf_report, build_text_report
from modules.sequence_input import SequenceError, SequenceRecord, decode_upload, parse_sequences
from modules.transform import complement, reverse_complement, transcribe, translate
from modules.ui import sequence_view, strand_view

PREVIEW_LETTERS = 1200  # Very long text would slow the browser down.
CHART_CONFIG = {"displaylogo": False, "modeBarButtonsToRemove": ["select2d", "lasso2d"]}


def load(text: str) -> None:
    """Validate the input. Old results are cleared so they are never mistaken for new ones."""
    st.session_state.pop("records", None)
    st.session_state.pop("error", None)
    try:
        # Kept in memory for this browser session only. Nothing is written to disk.
        st.session_state["records"] = parse_sequences(text)
    except SequenceError as error:
        st.session_state["error"] = str(error)


def input_panel() -> None:
    st.subheader("Your sequence", anchor=False)
    paste, upload, example = st.tabs(["Paste", "Upload", "Example"])
    with paste, st.form("paste_form", border=False):
        text = st.text_area("DNA or FASTA text", height=220, placeholder=">my_sequence\nATGGCC...")
        if st.form_submit_button("Analyse", type="primary", width="stretch"):
            load(text)
    with upload, st.form("upload_form", border=False):
        file = st.file_uploader("FASTA or TXT file", type=["fasta", "fa", "fna", "txt"])
        if st.form_submit_button("Analyse file", type="primary", width="stretch"):
            if file is None:
                load("")
            else:
                try:
                    load(decode_upload(file.getvalue()))
                except SequenceError as error:
                    st.session_state.pop("records", None)
                    st.session_state["error"] = str(error)
    with example:
        choice = st.radio("Example sequence", list(EXAMPLES))
        if st.button("Load example", type="primary", width="stretch"):
            load(EXAMPLES[choice])
    st.caption(
        f"Accepts A, T, G, C and N, up to {MAX_SEQUENCE_LENGTH:,} bases. "
        "Do not enter patient data or private genetic data."
    )


def show_sequence(title: str, value: str, explanation: str, filename: str) -> None:
    st.markdown(f"**{title}**")
    st.caption(explanation)
    if not value:
        st.info("The sequence is too short to form a codon in this frame.")
        return
    sequence_view(value[:PREVIEW_LETTERS], protein=filename.startswith("translation"))
    if len(value) > PREVIEW_LETTERS:
        st.caption(f"Showing the first {PREVIEW_LETTERS:,} of {len(value):,} letters.")
    st.download_button("Download sequence", value, filename, on_click="ignore", type="tertiary")


def composition_tab(sequence: str) -> None:
    comp = analyse_composition(sequence)
    row = st.columns(4)
    row[0].metric("Length", f"{comp.length:,} nt", border=True)
    row[1].metric("GC content", f"{comp.gc_percent:.2f}%", border=True)
    row[2].metric("AT content", f"{comp.at_percent:.2f}%", border=True)
    row[3].metric("N content", f"{comp.n_percent:.2f}%", border=True)
    row = st.columns(5)
    names = ["Adenine", "Thymine", "Guanine", "Cytosine", "Ambiguous"]
    for column, name, (base, count) in zip(row, names, comp.counts.items()):
        # The key gives each card a class name, which style.css uses for its colour.
        with column.container(key=f"base_{base}"):
            st.metric(f"{name} ({base})", f"{count:,}", border=True)

    with st.container(border=True):
        st.markdown("**Nucleotide composition**")
        st.plotly_chart(charts.nucleotide_chart(comp), config=CHART_CONFIG, key="bases")
    with st.container(border=True):
        st.markdown("**GC versus AT**")
        st.plotly_chart(charts.gc_at_chart(comp), config=CHART_CONFIG, key="gc_at")
    with st.expander("How to read GC content"):
        st.markdown(
            "**GC% = (G + C) / total length x 100.** The total includes N, so GC%, AT% and N% "
            "add up to 100. Some tools leave N out and report a higher GC%.\n\n"
            "G-C pairs have three hydrogen bonds and A-T pairs have two. Together with stronger "
            "stacking between neighbouring bases, this usually makes GC-rich DNA harder to "
            "separate into single strands. GC% varies widely between species and between regions "
            "of one genome, so it cannot identify a gene or an organism by itself."
        )


def transformation_tab(sequence: str) -> None:
    strand_view(sequence)
    show_sequence(
        "Complement (3' to 5')", complement(sequence),
        "The partner base at every position: A with T, G with C. It lines up with the input, "
        "so it reads in the opposite chemical direction.", "complement.txt",
    )
    show_sequence(
        "Reverse complement (5' to 3')", reverse_complement(sequence),
        "The opposite strand written in the standard 5' to 3' direction. This is the form used "
        "in databases and primer design.", "reverse_complement.txt",
    )
    show_sequence(
        "RNA transcript (5' to 3')", transcribe(sequence),
        "The input is treated as the coding strand. The RNA has the same order of bases, with U "
        "in place of T.", "rna.txt",
    )
    frame = st.segmented_control("Reading frame", [1, 2, 3], default=1, required=True)
    show_sequence(
        f"Translation, frame {frame}", translate(sequence, frame),
        f"Reading starts at base {frame}. One letter is one amino acid, * is a stop codon and X "
        "is a codon that N makes unclear. Extra bases at the end are ignored.",
        f"translation_frame_{frame}.txt",
    )
    st.info(
        "This reads every codon from the first base to the last. It does not show that a cell "
        "makes this protein. That needs evidence such as a known gene, RNA data or protein data."
    )


def model_tab(sequence: str) -> None:
    first = 1
    if len(sequence) > EXPLORER_PAIRS:
        first = st.number_input(f"Show {EXPLORER_PAIRS} base pairs starting at position", 1,
                                len(sequence) - EXPLORER_PAIRS + 1, 1, step=3, width=340)
    explorer(sequence, first)
    st.caption(
        "Drag to turn the model. Point at a base pair, or use the arrows, to see its codon in "
        "frame 1. The shape follows average B-form DNA: 10.5 base pairs per turn, 3.4 angstroms "
        "apart. It shows your base order on a standard helix. It is not a structure prediction."
    )


def orf_tab(record: SequenceRecord, min_aa: int) -> None:
    search = find_orfs(record.sequence, min_aa)
    if search.orfs:
        longest = max(search.orfs, key=lambda orf: orf.length_aa)
        row = st.columns(3)
        row[0].metric("Complete ORFs", f"{len(search.orfs):,}", border=True)
        row[1].metric("Longest", f"{longest.length_aa:,} aa", border=True)
        row[2].metric("Longest is in", f"Frame {longest.frame}", border=True)
        with st.container(border=True):
            st.markdown("**ORF positions**")
            # Thousands of bars are slow and unreadable, so map the longest ones.
            mapped = sorted(search.orfs, key=lambda orf: -orf.length_aa)[:300]
            st.plotly_chart(charts.orf_map(mapped, len(record.sequence)), config=CHART_CONFIG, key="map")
            if len(mapped) < len(search.orfs):
                st.caption("The map shows the 300 longest ORFs. The table lists all of them.")
        table = pd.DataFrame(
            {
                "Frame": [o.frame for o in search.orfs],
                "Start": [o.start for o in search.orfs],
                "End": [o.end for o in search.orfs],
                "Stop codon": [o.stop_codon for o in search.orfs],
                "Length (nt)": [o.length_nt for o in search.orfs],
                "Length (aa)": [o.length_aa for o in search.orfs],
                "Predicted protein": [o.protein for o in search.orfs],
            }
        )
        st.dataframe(table, hide_index=True)
        st.download_button("Download table (CSV)", table.to_csv(index=False), "orfs.csv",
                           "text/csv", on_click="ignore")
    else:
        st.info(f"No complete ORF of at least {min_aa} amino acids in the three forward frames.")
    if search.unterminated:
        starts = "; ".join(f"frame {f} at position {p:,}" for f, p in search.unterminated)
        st.info(f"Start codon with no in-frame stop: {starts}. The reading frame may continue "
                "beyond this sequence.")
    with st.expander("What an ORF is, and what it is not"):
        st.markdown(
            "An open reading frame here starts at **ATG** and ends at the next **TAA, TAG or TGA** "
            "in the same frame. Codons are three bases long, so one strand can be read in three "
            "frames. Positions count from 1. The base length includes the stop codon and the "
            "amino acid length does not.\n\n"
            "Short ORFs appear often by chance. Longer ones are more likely to be meaningful, but "
            "an ORF alone does not prove that a gene exists. The reverse strand is not searched. "
            "In human DNA, introns can interrupt the coding sequence."
        )


def report_tab(record: SequenceRecord, min_aa: int) -> None:
    st.write("Both reports contain the composition, transformed sequences, ORFs and limitations. "
             "The PDF shortens very long sequences. The text file is always complete.")
    search, today = find_orfs(record.sequence, min_aa), date.today()
    left, right = st.columns(2)
    # Passing a function means the file is only built when the button is pressed.
    left.download_button(
        "Download PDF report", lambda: build_pdf_report(record, search, min_aa, today),
        "genescope_report.pdf", "application/pdf", type="primary", width="stretch", on_click="ignore",
    )
    right.download_button(
        "Download text report", lambda: build_text_report(record, search, min_aa, today),
        "genescope_report.txt", "text/plain", width="stretch", on_click="ignore",
    )
    st.markdown("**Limitations included in the report**")
    st.markdown("\n".join(f"- {item}" for item in LIMITATIONS))


st.title("Analyse a sequence", anchor=False)
side, main = st.columns([1, 2.6], gap="large")
with side, st.container(key="input_panel"):
    input_panel()

with main, st.container(key="results"):
    if "error" in st.session_state:
        st.error(st.session_state["error"])
    elif "records" not in st.session_state:
        st.subheader("Results will appear here", anchor=False)
        st.write("Paste DNA or upload a file. To see how it works first, load human insulin.")
        if st.button("Load human insulin"):
            load(EXAMPLES["Human insulin coding sequence"])
            st.rerun()
    else:
        records = st.session_state["records"]
        record = records[0]
        if len(records) > 1:
            index = st.selectbox(f"This file contains {len(records)} sequences", range(len(records)),
                                 format_func=lambda i: f"{i + 1}. {records[i].name}")
            record = records[index]
        # FASTA headers come from users, so escape them before showing as HTML.
        st.html(f'<p class="gs-name">{html.escape(record.name)}</p>')
        tabs = st.tabs(["Composition", "Transformations", "3D model", "Open reading frames", "Report"])
        with tabs[0]:
            composition_tab(record.sequence)
        with tabs[1]:
            transformation_tab(record.sequence)
        with tabs[2]:
            model_tab(record.sequence)
        with tabs[3]:
            min_aa = st.number_input("Minimum ORF length (amino acids)", 1, 5000, 1, width=280)
            orf_tab(record, min_aa)
        with tabs[4]:
            report_tab(record, min_aa)
