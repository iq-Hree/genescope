"""Scientific methods, written for readers who want to check the results."""

import streamlit as st

from modules.config import LIMITATIONS

st.title("Methods", anchor=False)
st.write("How each result is calculated, and what it can and cannot tell you.")

st.markdown(
    """
| Result | Rule used |
|---|---|
| GC content | (G + C) / total length x 100, including N in the total |
| AT content | (A + T) / total length x 100, including N in the total |
| Complement | A pairs with T, G pairs with C, N stays N |
| Reverse complement | The complement, written in reverse order |
| Transcription | Input is the coding strand, and T becomes U |
| Translation | Standard genetic code, NCBI translation table 1 |
| ORF | First ATG to the next in-frame TAA, TAG or TGA, in forward frames 1 to 3 |

### From DNA to protein

A cell stores information in DNA. **Transcription** copies a gene into RNA. **Translation** reads the
RNA three bases at a time. Each group of three is a **codon**, and it stands for one amino acid or a
stop signal. There are 64 codons, 20 standard amino acids and 3 stop codons, so most amino acids
have more than one codon.

### Ambiguous bases

N means the base is unknown. A codon with N becomes X unless every possible base gives the same amino
acid. For example, GGN is always glycine. A codon with N is never counted as a start or a stop in the
ORF search.

### How the results are checked

Automated tests compare translation with all 64 codons, written out separately from the Biopython
library. They also check 200 random sequences with a second, independent method, and confirm that the
human insulin coding sequence (NCBI NM_000207.3) gives the published protein (UniProt P01308).

### Privacy

Sequences are processed in memory on the computer running the app and are not saved by it. They are
not sent to any other service. On a public website, that computer belongs to the hosting provider, so
do not enter patient data or private genetic data.
"""
)
st.subheader("Limitations", anchor=False)
st.markdown("\n".join(f"- {item}" for item in LIMITATIONS))
