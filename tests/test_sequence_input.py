import pytest

from modules.config import EXAMPLES, MAX_SEQUENCE_LENGTH
from modules.sequence_input import SequenceError, decode_upload, parse_sequences


def test_valid_dna_is_cleaned():
    record = parse_sequences(" atg cc\r\n\tta\n")[0]
    assert record.sequence == "ATGCCTA"


@pytest.mark.parametrize("text", ["", "   \n\t ", ">header only", ">one\n>two\nATG"])
def test_empty_sequence_is_rejected(text):
    with pytest.raises(SequenceError):
        parse_sequences(text)


def test_invalid_nucleotide_reports_character_and_position():
    with pytest.raises(SequenceError, match=r"'Z'.*position 4"):
        parse_sequences("ATGZCC")


def test_rna_gets_a_specific_message():
    with pytest.raises(SequenceError, match="looks like RNA"):
        parse_sequences("AUGGCC")


def test_n_is_accepted():
    assert parse_sequences("ATGNNC")[0].sequence == "ATGNNC"


def test_fasta_headers_are_not_treated_as_dna():
    records = parse_sequences(">gene A test\nATG\nCCC\n\n>gene B\r\nTTT\r\n")
    assert [(r.name, r.sequence) for r in records] == [
        ("gene A test", "ATGCCC"),
        ("gene B", "TTT"),
    ]


def test_unnamed_fasta_record_gets_a_name():
    assert parse_sequences(">\nATG")[0].name == "Sequence 1"


def test_text_before_fasta_header_is_rejected():
    with pytest.raises(SequenceError, match="before the first FASTA header"):
        parse_sequences("ATG\n>gene\nATG")


def test_length_limit_is_inclusive():
    assert len(parse_sequences("A" * MAX_SEQUENCE_LENGTH)[0].sequence) == MAX_SEQUENCE_LENGTH
    with pytest.raises(SequenceError, match="over the limit"):
        parse_sequences("A" * (MAX_SEQUENCE_LENGTH + 1))


def test_uploaded_bytes():
    assert parse_sequences(decode_upload(b"\xef\xbb\xbf>x\nATG"))[0].sequence == "ATG"
    with pytest.raises(SequenceError, match="not plain text"):
        decode_upload(b"\x89PNG\xff\xfe")


def test_bundled_examples_are_valid():
    for text in EXAMPLES.values():
        assert len(parse_sequences(text)) == 1
