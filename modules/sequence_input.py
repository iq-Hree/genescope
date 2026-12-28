"""Turn pasted text or an uploaded file into clean, validated DNA sequences."""

from dataclasses import dataclass

from modules.config import MAX_SEQUENCE_LENGTH

ALLOWED_BASES = set("ATGCN")


class SequenceError(ValueError):
    """The input cannot be analysed. The message is written for the user."""


@dataclass(frozen=True)
class SequenceRecord:
    name: str
    sequence: str


def decode_upload(data: bytes) -> str:
    """Decode an uploaded file, rejecting files that are not plain text."""
    try:
        # utf-8-sig also removes the invisible marker Windows Notepad may add.
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise SequenceError(
            "This file is not plain text. Save it as a .fasta or .txt file and try again."
        ) from None


def clean_and_validate(raw: str, name: str = "Sequence") -> str:
    """Remove whitespace, convert to upper case and check every character."""
    # split() with no argument splits on every kind of whitespace.
    sequence = "".join(raw.split()).upper()

    if not sequence:
        raise SequenceError(f"{name}: no DNA bases found. Enter a sequence using A, T, G, C or N.")

    # Check length first so that a huge file is rejected cheaply.
    if len(sequence) > MAX_SEQUENCE_LENGTH:
        raise SequenceError(
            f"{name}: {len(sequence):,} bases is over the limit of {MAX_SEQUENCE_LENGTH:,}. "
            "Analyse a shorter region."
        )

    invalid = sorted(set(sequence) - ALLOWED_BASES)
    if invalid:
        if invalid == ["U"]:
            raise SequenceError(
                f"{name}: this looks like RNA because it contains U. "
                "Replace each U with T to analyse it as DNA."
            )
        first = next(i for i, base in enumerate(sequence, start=1) if base not in ALLOWED_BASES)
        shown = ", ".join(repr(character) for character in invalid[:8])
        more = " and others" if len(invalid) > 8 else ""
        raise SequenceError(
            f"{name}: invalid characters {shown}{more}. The first is at position {first:,}. "
            "Only A, T, G, C and N are accepted."
        )
    return sequence


def parse_sequences(text: str) -> list[SequenceRecord]:
    """Read plain DNA or FASTA text. FASTA files may hold several records.

    In FASTA, a line starting with '>' names the sequence on the lines below it.
    """
    text = text.lstrip("\ufeff").strip()
    if not text:
        raise SequenceError("No sequence yet. Paste DNA, upload a file or load an example.")

    if ">" not in text:
        return [SequenceRecord("Pasted sequence", clean_and_validate(text))]

    if not text.startswith(">"):
        raise SequenceError(
            "There is text before the first FASTA header. A FASTA file must start with '>'."
        )

    records: list[SequenceRecord] = []
    name, lines = "", []

    def finish_record() -> None:
        label = name or f"Sequence {len(records) + 1}"
        records.append(SequenceRecord(label, clean_and_validate("".join(lines), label)))

    for line_number, line in enumerate(text.splitlines()):
        line = line.strip()
        if line.startswith(">"):
            if line_number > 0:
                finish_record()
            name, lines = line[1:].strip(), []
        else:
            lines.append(line)
    finish_record()
    return records
