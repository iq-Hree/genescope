"""Checks against hand-worked answers, a published protein and independent code."""

import random

import pytest

from modules.analysis import analyse_composition
from modules.config import INSULIN_CDS, TEACHING_SEQUENCE
from modules.helix3d import describe_pairs
from modules.orf import find_orfs
from modules.transform import complement, reverse_complement, transcribe, translate

# Human preproinsulin, UniProt P01308.
INSULIN_PROTEIN = (
    "MALWMRLLPLLALLALWGPDPAAAFVNQHLCGSHLVEALYLVCGERGFFYTPKT"
    "RREAEDLQVGQVELGGGPGAGSLQPLALEGSLQKRGIVEQCCTSICSLYQLENYCN"
)

# The standard genetic code written out by hand, independent of Biopython.
CODONS_BY_AMINO_ACID = {
    "F": "TTT TTC", "L": "TTA TTG CTT CTC CTA CTG", "I": "ATT ATC ATA", "M": "ATG",
    "V": "GTT GTC GTA GTG", "S": "TCT TCC TCA TCG AGT AGC", "P": "CCT CCC CCA CCG",
    "T": "ACT ACC ACA ACG", "A": "GCT GCC GCA GCG", "Y": "TAT TAC", "*": "TAA TAG TGA",
    "H": "CAT CAC", "Q": "CAA CAG", "N": "AAT AAC", "K": "AAA AAG", "D": "GAT GAC",
    "E": "GAA GAG", "C": "TGT TGC", "W": "TGG", "R": "CGT CGC CGA CGG AGA AGG",
    "G": "GGT GGC GGA GGG",
}
GENETIC_CODE = {c: aa for aa, codons in CODONS_BY_AMINO_ACID.items() for c in codons.split()}


# --- Composition -----------------------------------------------------------

def test_counts_and_percentages():
    result = analyse_composition("AATTTGCCCC")
    assert result.counts == {"A": 2, "T": 3, "G": 1, "C": 4, "N": 0}
    assert result.length == 10
    assert result.gc_percent == pytest.approx(50)
    assert result.at_percent == pytest.approx(50)


def test_n_is_included_in_the_denominator():
    result = analyse_composition("GCATN")
    assert result.gc_percent == pytest.approx(40)  # 2 of 5, not 2 of 4
    assert result.at_percent == pytest.approx(40)
    assert result.n_percent == pytest.approx(20)


def test_empty_composition_does_not_divide_by_zero():
    assert analyse_composition("").gc_percent == 0


# --- Transformations -------------------------------------------------------

def test_complement():
    assert complement("ATGCN") == "TACGN"


def test_reverse_complement():
    assert reverse_complement("ATGCCN") == "NGGCAT"
    assert reverse_complement(reverse_complement(INSULIN_CDS)) == INSULIN_CDS


def test_transcription():
    assert transcribe("ATGCTTN") == "AUGCUUN"


def test_all_64_codons():
    assert len(GENETIC_CODE) == 64
    for codon, amino_acid in GENETIC_CODE.items():
        assert translate(codon) == amino_acid


@pytest.mark.parametrize("short", ["", "A", "AT"])
def test_shorter_than_three_bases(short):
    assert translate(short) == ""
    assert find_orfs(short).orfs == []


@pytest.mark.parametrize("sequence", ["ATGGCC", "ATGGCCA", "ATGGCCAT"])
def test_incomplete_codon_is_ignored(sequence):
    assert translate(sequence) == "MA"


def test_reading_frames():
    assert [translate("ATGGCCTAA", f) for f in (1, 2, 3)] == ["MA*", "WP", "GL"]
    with pytest.raises(ValueError):
        translate("ATG", 4)


def test_translation_with_n():
    assert translate("NTG") == "X"  # could be L, M or V
    assert translate("GGN") == "G"  # glycine whatever N is
    assert translate("TAN") == "X"  # could be Y or stop


def test_insulin_matches_published_protein():
    assert translate(INSULIN_CDS) == INSULIN_PROTEIN + "*"


# --- ORFs ------------------------------------------------------------------

def test_simple_orf():
    (orf,) = find_orfs("ATGAAATAA").orfs
    assert (orf.frame, orf.start, orf.end) == (1, 1, 9)
    assert (orf.length_nt, orf.length_aa) == (9, 2)
    assert (orf.protein, orf.stop_codon) == ("MK", "TAA")


@pytest.mark.parametrize("frame", [1, 2, 3])
@pytest.mark.parametrize("stop", ["TAA", "TAG", "TGA"])
def test_every_frame_and_stop_codon(frame, stop):
    (orf,) = find_orfs("C" * (frame - 1) + "ATGCCC" + stop).orfs
    assert (orf.frame, orf.start, orf.stop_codon) == (frame, frame, stop)


def test_stop_in_another_frame_does_not_end_the_orf():
    result = find_orfs("ATGCTAACC")  # TAA is present but not in frame 1
    assert result.orfs == []
    assert result.unterminated == [(1, 1)]


def test_inner_atg_is_not_a_second_orf():
    (orf,) = find_orfs("ATGATGTAA").orfs
    assert orf.protein == "MM"


def test_two_orfs_in_one_frame():
    assert [(o.start, o.end) for o in find_orfs("ATGTAAATGCCCTGA").orfs] == [(1, 6), (7, 15)]


def test_n_cannot_form_a_start_or_stop():
    assert find_orfs("ATNAAATAA").orfs == []
    assert find_orfs("ATGAAATAN").orfs == []


def test_minimum_length():
    assert find_orfs("ATGAAATAA", min_aa=3).orfs == []


def test_teaching_sequence_has_one_orf_per_frame():
    assert sorted(o.frame for o in find_orfs(TEACHING_SEQUENCE).orfs) == [1, 2, 3]


def test_insulin_orf_is_the_whole_coding_sequence():
    longest = max(find_orfs(INSULIN_CDS).orfs, key=lambda o: o.length_aa)
    assert (longest.start, longest.end) == (1, len(INSULIN_CDS))
    assert longest.protein == INSULIN_PROTEIN


def test_random_sequences_against_independent_code():
    """Recompute results a different way, without Biopython or our helpers."""
    rng = random.Random(42)
    pairs = {"A": "T", "T": "A", "G": "C", "C": "G", "N": "N"}
    for _ in range(200):
        seq = "".join(rng.choices("ATGC", k=rng.randint(0, 300)))
        assert reverse_complement(seq) == "".join(pairs[b] for b in reversed(seq))

        expected = set()
        for frame in (0, 1, 2):
            codons = [seq[i : i + 3] for i in range(frame, len(seq) - 2, 3)]
            aa = "".join(GENETIC_CODE[c] for c in codons)
            assert translate(seq, frame + 1) == aa
            position = 0
            for piece in aa.split("*")[:-1]:  # the last piece has no stop
                if "M" in piece:
                    first = position + piece.index("M")
                    stop = position + len(piece)
                    expected.add((frame + 1, frame + first * 3 + 1, frame + stop * 3 + 3))
                position += len(piece) + 1
        assert {(o.frame, o.start, o.end) for o in find_orfs(seq).orfs} == expected


# --- 3D model data ----------------------------------------------------------

def test_3d_model_uses_the_real_sequence():
    pairs = describe_pairs(INSULIN_CDS, 1, 45)
    assert "".join(p["b"] for p in pairs) == INSULIN_CDS[:45]
    assert "".join(p["p"] for p in pairs) == complement(INSULIN_CDS[:45])
    assert [p["aa"] for p in pairs[::3]][:4] == ["Met", "Ala", "Leu", "Trp"]


def test_3d_model_keeps_frame_1_when_starting_mid_codon():
    first = describe_pairs("ATGGCCTAAT", first=5)[0]
    assert (first["b"], first["codon"], first["aa"]) == ("C", "GCC", "Ala")


def test_3d_model_handles_stops_n_and_incomplete_codons():
    pairs = describe_pairs("TAANTGAT")
    assert [pairs[i]["aa"] for i in (0, 3, 6)] == ["stop", "unknown", ""]
    assert pairs[3]["p"] == "N"
