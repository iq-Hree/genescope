"""Basic open reading frame (ORF) search in the three forward frames."""

from dataclasses import dataclass

from modules.transform import translate

START_CODON = "ATG"
STOP_CODONS = {"TAA", "TAG", "TGA"}


@dataclass(frozen=True)
class ORF:
    frame: int  # 1, 2 or 3
    start: int  # position of the A in ATG, counting from 1
    end: int  # position of the last base of the stop codon
    stop_codon: str
    protein: str  # does not include the stop codon

    @property
    def length_nt(self) -> int:
        """Length in bases, including the start and stop codons."""
        return self.end - self.start + 1

    @property
    def length_aa(self) -> int:
        """Number of amino acids. The stop codon does not code for one."""
        return len(self.protein)


@dataclass(frozen=True)
class ORFSearch:
    orfs: list[ORF]
    # (frame, position) of a start codon with no in-frame stop after it.
    unterminated: list[tuple[int, int]]


def find_orfs(sequence: str, min_aa: int = 1) -> ORFSearch:
    """Find every ATG...stop stretch in frames 1, 2 and 3.

    An ORF runs from the first ATG to the next stop codon in the same frame.
    Further ATGs inside it code for methionine and are not reported separately.
    """
    orfs: list[ORF] = []
    unterminated: list[tuple[int, int]] = []

    for offset in range(3):
        start = None
        # Move three bases at a time so we stay in one reading frame.
        for i in range(offset, len(sequence) - 2, 3):
            codon = sequence[i : i + 3]
            if start is None:
                if codon == START_CODON:
                    start = i
            elif codon in STOP_CODONS:
                protein = translate(sequence[start:i])
                if len(protein) >= min_aa:
                    # Python counts from 0, biologists count from 1.
                    orfs.append(ORF(offset + 1, start + 1, i + 3, codon, protein))
                start = None
        if start is not None:
            unterminated.append((offset + 1, start + 1))

    orfs.sort(key=lambda orf: (orf.start, orf.frame))
    return ORFSearch(orfs, unterminated)
