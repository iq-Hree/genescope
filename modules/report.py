"""Build downloadable reports: a formatted PDF and a complete text file."""

from datetime import date

from fpdf import FPDF
from fpdf.enums import XPos, YPos

from modules.analysis import analyse_composition
from modules.config import APP_NAME, APP_SUBTITLE, LIMITATIONS
from modules.orf import ORFSearch
from modules.sequence_input import SequenceRecord
from modules.transform import complement, reverse_complement, transcribe, translate

# The PDF stays readable by shortening very long results.
# The text report always contains everything.
PDF_MAX_LETTERS = 3000
PDF_MAX_ORFS = 40

GC_NOTE = "Percentages use the total sequence length, including N, as the denominator."

NAVY, TEAL, GREY = (13, 32, 56), (0, 122, 107), (90, 102, 118)


def _composition_rows(sequence: str) -> list[tuple[str, str]]:
    comp = analyse_composition(sequence)
    rows = [("Sequence length", f"{comp.length:,} bases")]
    names = {"A": "Adenine (A)", "T": "Thymine (T)", "G": "Guanine (G)",
             "C": "Cytosine (C)", "N": "Ambiguous (N)"}
    rows += [(names[base], f"{count:,}") for base, count in comp.counts.items()]
    rows += [
        ("GC content", f"{comp.gc_percent:.2f}%"),
        ("AT content", f"{comp.at_percent:.2f}%"),
        ("N content", f"{comp.n_percent:.2f}%"),
    ]
    return rows


def _sequence_sections(sequence: str) -> list[tuple[str, str]]:
    return [
        ("Input DNA (5' to 3')", sequence),
        ("Complementary DNA (3' to 5')", complement(sequence)),
        ("Reverse complementary DNA (5' to 3')", reverse_complement(sequence)),
        ("RNA transcript (5' to 3')", transcribe(sequence)),
        ("Translation, frame 1 (* = stop, X = unknown)", translate(sequence)),
    ]


def _orf_note(search: ORFSearch, min_aa: int) -> str:
    note = (
        f"Forward frames 1 to 3. Minimum length {min_aa} amino acids. "
        "Positions count from 1 and include the stop codon."
    )
    if search.unterminated:
        starts = "; ".join(f"frame {f}, position {p:,}" for f, p in search.unterminated)
        note += f" Start codons with no in-frame stop: {starts}."
    return note


def _wrap(text: str, width: int = 60) -> list[str]:
    """Split a sequence into numbered lines, as sequence databases do."""
    return [f"{i + 1:>7}  {text[i : i + width]}" for i in range(0, len(text), width)]


def build_text_report(record: SequenceRecord, search: ORFSearch, min_aa: int, when: date) -> str:
    out = [f"{APP_NAME}: {APP_SUBTITLE}", "DNA analysis report", "=" * 60,
           f"Sequence: {record.name}", f"Analysis date: {when.isoformat()}", "",
           "COMPOSITION", "-" * 60]
    out += [f"{label:<20}{value}" for label, value in _composition_rows(record.sequence)]
    out += [GC_NOTE, ""]
    for title, value in _sequence_sections(record.sequence):
        out += [title.upper(), "-" * 60, *(_wrap(value) or ["(too short to translate)"]), ""]
    out += ["OPEN READING FRAMES", "-" * 60, _orf_note(search, min_aa), ""]
    if search.orfs:
        out.append(f"{'Frame':<7}{'Start':>9}{'End':>9}{'Bases':>9}{'Amino acids':>13}  Protein")
        out += [
            f"{o.frame:<7}{o.start:>9}{o.end:>9}{o.length_nt:>9}{o.length_aa:>13}  {o.protein}"
            for o in search.orfs
        ]
    else:
        out.append("No complete ORF found.")
    out += ["", "SCIENTIFIC LIMITATIONS", "-" * 60, *(f"- {item}" for item in LIMITATIONS)]
    return "\n".join(out) + "\n"


class _ReportPDF(FPDF):
    def footer(self) -> None:
        self.set_y(-14)
        self.set_font("Helvetica", size=8)
        self.set_text_color(*GREY)
        self.cell(0, 6, f"{APP_NAME}. Educational use only, not for diagnosis.")
        self.set_x(self.l_margin)
        self.cell(0, 6, f"Page {self.page_no()} of {{nb}}", align="R")


def build_pdf_report(record: SequenceRecord, search: ORFSearch, min_aa: int, when: date) -> bytes:
    pdf = _ReportPDF()
    pdf.set_margins(18, 18, 18)
    pdf.set_auto_page_break(True, margin=20)
    pdf.set_title(f"{APP_NAME} report")
    pdf.add_page()

    def paragraph(text: str, size: float = 10, style: str = "", colour=NAVY,
                  height: float = 5, font: str = "Helvetica") -> None:
        pdf.set_font(font, style, size)
        pdf.set_text_color(*colour)
        # The built-in PDF fonts cover Western European characters only.
        safe = text.encode("latin-1", "replace").decode("latin-1")
        pdf.multi_cell(0, height, safe, align="L", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    def heading(text: str) -> None:
        # Keep a heading together with the first lines beneath it.
        if pdf.will_page_break(26):
            pdf.add_page()
        pdf.ln(5)
        paragraph(text, 12, "B", TEAL, 7)
        pdf.ln(1)

    paragraph(APP_NAME, 22, "B", NAVY, 10)
    paragraph("DNA analysis report", 12, "", GREY, 6)
    pdf.ln(4)
    name = record.name if len(record.name) <= 200 else record.name[:197] + "..."
    paragraph(f"Sequence: {name}")
    paragraph(f"Analysis date: {when.day} {when:%B %Y}")

    heading("Composition")
    pdf.set_font("Helvetica", size=10)
    pdf.set_text_color(*NAVY)
    pdf.set_draw_color(205, 213, 222)
    with pdf.table(col_widths=(60, 60), width=120, align="LEFT", text_align=("LEFT", "RIGHT"),
                   borders_layout="HORIZONTAL_LINES", line_height=6,
                   first_row_as_headings=False) as table:
        for row in _composition_rows(record.sequence):
            table.row(row)
    pdf.ln(2)
    paragraph(GC_NOTE, 9, "", GREY)

    for title, value in _sequence_sections(record.sequence):
        heading(title)
        shown = value[:PDF_MAX_LETTERS]
        paragraph("\n".join(_wrap(shown)) or "(too short to translate)", 9, height=4.4, font="Courier")
        if len(value) > PDF_MAX_LETTERS:
            paragraph(f"First {PDF_MAX_LETTERS:,} of {len(value):,} letters. "
                      "The text report contains the full sequence.", 9, "", GREY)

    heading("Open reading frames")
    paragraph(_orf_note(search, min_aa), 9, "", GREY)
    pdf.ln(2)
    if search.orfs:
        # When there are too many to print, keep the longest.
        shown_orfs = sorted(search.orfs, key=lambda o: -o.length_aa)[:PDF_MAX_ORFS]
        pdf.set_font("Helvetica", size=9)
        pdf.set_text_color(*NAVY)
        with pdf.table(text_align="RIGHT", borders_layout="HORIZONTAL_LINES", line_height=6) as table:
            table.row(("Frame", "Start", "End", "Stop codon", "Bases", "Amino acids"))
            for o in shown_orfs:
                table.row((str(o.frame), f"{o.start:,}", f"{o.end:,}", o.stop_codon,
                           f"{o.length_nt:,}", f"{o.length_aa:,}"))
        if len(search.orfs) > PDF_MAX_ORFS:
            pdf.ln(2)
            paragraph(f"The {PDF_MAX_ORFS} longest of {len(search.orfs):,} ORFs. "
                      "The text report lists all of them.", 9, "", GREY)
    else:
        paragraph("No complete ORF found.")

    heading("Scientific limitations")
    for item in LIMITATIONS:
        paragraph(f"-  {item}", 9.5)
        pdf.ln(0.8)
    return bytes(pdf.output())
