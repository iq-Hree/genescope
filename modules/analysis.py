"""Nucleotide counts and percentages."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Composition:
    length: int
    a: int
    t: int
    g: int
    c: int
    n: int

    def _percent(self, count: int) -> float:
        # Convention: the denominator is the TOTAL length, including N.
        # So GC% + AT% + N% always equals 100. Some tools leave N out of the
        # denominator, which gives a higher GC% when a sequence contains N.
        return 100 * count / self.length if self.length else 0.0

    @property
    def gc_percent(self) -> float:
        return self._percent(self.g + self.c)

    @property
    def at_percent(self) -> float:
        return self._percent(self.a + self.t)

    @property
    def n_percent(self) -> float:
        return self._percent(self.n)

    @property
    def counts(self) -> dict[str, int]:
        return {"A": self.a, "T": self.t, "G": self.g, "C": self.c, "N": self.n}


def analyse_composition(sequence: str) -> Composition:
    """Count each base in a validated, upper-case DNA sequence."""
    return Composition(
        length=len(sequence),
        a=sequence.count("A"),
        t=sequence.count("T"),
        g=sequence.count("G"),
        c=sequence.count("C"),
        n=sequence.count("N"),
    )
