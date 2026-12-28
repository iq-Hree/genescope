"""Complement, reverse complement, transcription and translation."""

from Bio.Seq import Seq


def complement(sequence: str) -> str:
    """Pair every base: A with T, G with C. N stays N.

    The two DNA strands run in opposite directions, so this result reads
    3' to 5' when the input reads 5' to 3'.
    """
    return str(Seq(sequence).complement())


def reverse_complement(sequence: str) -> str:
    """The opposite strand written in the usual 5' to 3' direction."""
    return str(Seq(sequence).reverse_complement())


def transcribe(sequence: str) -> str:
    """Convert coding-strand DNA to mRNA letters.

    A cell copies the template strand, so the mRNA matches the coding strand
    except that RNA uses U where DNA uses T.
    """
    return str(Seq(sequence).transcribe())


def translate(sequence: str, frame: int = 1) -> str:
    """Translate one forward reading frame (1, 2 or 3) using the standard code.

    Returns one-letter amino acids. '*' is a stop codon. 'X' is a codon that N
    makes impossible to identify. If every possible base at N gives the same
    amino acid (GGN is always glycine), Biopython reports that amino acid.
    One or two bases left over at the end cannot form a codon and are ignored.
    """
    if frame not in (1, 2, 3):
        raise ValueError("Reading frame must be 1, 2 or 3.")
    in_frame = sequence[frame - 1 :]
    complete = in_frame[: len(in_frame) - len(in_frame) % 3]
    # The mRNA is translated, as in the cell: DNA -> RNA -> protein.
    return str(Seq(complete).transcribe().translate(table=1))
