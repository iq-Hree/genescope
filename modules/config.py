"""Names, limits and example data used across the application."""

APP_NAME = "GeneScope"
APP_SUBTITLE = "DNA Sequence Analysis Platform"
TAGLINE = "Explore DNA. Understand Biology. Discover Patterns."

# One colour per base, used in every sequence, chart and 3D model.
# Tested for colour-blind separation. Bases are always labelled with letters too.
BASE_COLOURS = {"A": "#12ad9b", "T": "#f4516c", "G": "#cb8f16", "C": "#3b82f6", "N": "#7f8fa6"}

# Longest sequence accepted, in bases. Keeps the app responsive on free hosting.
MAX_SEQUENCE_LENGTH = 100_000

# Human insulin (INS) coding sequence: a real, public reference sequence.
# Source: NCBI RefSeq NM_000207.3, coding region. The protein is UniProt P01308.
INSULIN_CDS = (
    "ATGGCCCTGTGGATGCGCCTCCTGCCCCTGCTGGCGCTGCTGGCCCTCTGGGGACCTGACCCAGCCGCA"
    "GCCTTTGTGAACCAACACCTGTGCGGCTCACACCTGGTGGAAGCTCTCTACCTAGTGTGCGGGGAACGA"
    "GGCTTCTTCTACACACCCAAGACCCGCCGGGAGGCAGAGGACCTGCAGGTGGGGCAGGTGGAGCTGGGC"
    "GGGGGCCCTGGTGCAGGCAGCCTGCAGCCCTTGGCCCTGGAGGGGTCCCTGCAGAAGCGTGGCATTGTG"
    "GAACAATGCTGTACCAGCATCTGCTCCCTCTACCAGCTGGAGAACTACTGCAACTAG"
)

# Hand-written for teaching. It is NOT a real gene. It has one complete ORF in
# each forward frame, one N, and an incomplete final codon.
TEACHING_SEQUENCE = "ATGGCTAAATAACATGCCNGGTTGACATGTTTCACTAGCC"

EXAMPLES = {
    "Human insulin coding sequence": (
        ">NM_000207.3 Homo sapiens insulin (INS), coding sequence\n" + INSULIN_CDS
    ),
    "Teaching sequence (artificial)": (
        ">teaching_example artificial sequence, not a real gene\n" + TEACHING_SEQUENCE
    ),
}

LIMITATIONS = [
    "This is an educational tool. It is not clinically validated and must not be "
    "used for diagnosis or medical decisions.",
    "The input is assumed to be the coding (sense) strand of DNA, written 5' to 3'.",
    "ORFs are searched in the three forward frames only. Genes on the reverse "
    "strand are not reported.",
    "Only ATG is treated as a start codon. Some organisms and genes use others.",
    "An ORF is a pattern in the sequence. It is not evidence that a gene exists "
    "or that a protein is made.",
    "Introns, promoters, splicing and post-translational changes are not modelled.",
    "The standard genetic code (NCBI table 1) is used. Mitochondria and some "
    "microbes use different codes.",
    "Ambiguous bases (N) lower GC% and AT% and can hide start or stop codons.",
]
