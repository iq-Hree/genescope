# GeneScope

**DNA Sequence Analysis Platform.** Explore DNA. Understand Biology. Discover Patterns.

GeneScope is a web application for learning how basic DNA sequence analysis works. Paste a sequence or upload a FASTA file to measure its composition, convert it to RNA and protein, find open reading frames, and download a report.

This is an independent educational project. It is not clinically validated and must not be used for diagnosis or medical decisions. The current version uses fixed, published biological rules and contains no AI model.

**Try it:** [genescope-dna.streamlit.app](https://genescope-dna.streamlit.app)

![Landing page](assets/screenshots/home.jpg)

## Objectives

- Turn core molecular biology concepts into a working, tested program.
- Show results with the rule and the limitation behind each one.
- Keep the tool free to run, with no account or API key.

## Features

- **Input:** paste DNA, or upload FASTA and TXT files. Files with several sequences are supported.
- **Validation:** accepts A, T, G, C and N, up to 100,000 bases, with error messages that give the position of a problem.
- **Composition:** length, base counts, GC%, AT% and N%.
- **Transformations:** complement, reverse complement, RNA transcript, and translation in three frames.
- **3D model:** an interactive double helix built from the entered sequence, 60 base pairs at a time. Select a pair to see its bases, hydrogen bonds and codon.
- **ORF detection:** position, frame, length and predicted protein in the three forward frames.
- **Interactive charts:** base counts, GC versus AT, and a map of ORF positions.
- **Reports:** PDF, plain text, and a CSV table of ORFs.

![Composition results for human insulin](assets/screenshots/composition.jpg)

![Interactive 3D model of the human insulin sequence](assets/screenshots/model.jpg)

![Open reading frames in the artificial teaching sequence](assets/screenshots/orfs.jpg)

## Technologies

| Tool | Purpose |
|---|---|
| Python | Programming language |
| Streamlit | Web interface |
| Biopython | Strand conversion and translation |
| Pandas | ORF table |
| Plotly | Interactive charts |
| three.js | 3D DNA model in the browser |
| fpdf2 | PDF reports |
| pytest | Automated tests |

## Install and run

You need Python 3.11 or newer. Development and testing used Python 3.14 on Windows.

Windows PowerShell, from the project folder:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m streamlit run app.py
```

macOS or Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m streamlit run app.py
```

The app opens at <http://localhost:8501>.

## Example sequence

This short artificial sequence is for teaching and is not a real gene. It has one complete ORF in each forward frame.

```text
>teaching_example artificial sequence, not a real gene
ATGGCTAAATAACATGCCNGGTTGACATGTTTCACTAGCC
```

The app also includes the human insulin coding sequence from NCBI RefSeq record [NM_000207.3](https://www.ncbi.nlm.nih.gov/nuccore/NM_000207.3).

## Scientific methodology

- **GC%** = (G + C) / total length x 100. The total includes N, so GC%, AT% and N% add up to 100. Tools that leave N out report a higher GC%.
- **Complement:** A pairs with T, and G pairs with C. The reverse complement is the opposite strand written 5' to 3'.
- **Transcription:** the input is treated as the coding strand, so T becomes U.
- **Translation:** uses the standard genetic code (NCBI table 1). `*` is a stop, and `X` is a codon that N makes unclear. Incomplete final codons are ignored.
- **ORFs:** run from the first ATG to the next in-frame TAA, TAG or TGA. Positions count from 1. The base length includes the stop codon. An ATG inside an ORF is not reported separately.

- **3D model:** shows the real base order on an average B-form helix: right-handed, 10.5 base pairs per turn, 3.4 angstroms between pairs. Codons are read in frame 1. The shapes are simplified, and the model does not predict how this particular sequence bends or folds.

## Testing

```powershell
.venv\Scripts\python -m pytest
```

The tests cover valid, empty, invalid and ambiguous input, all 64 codons, every frame and stop codon, reports, and the app pages. They also compare 200 random sequences with an independent calculation, and check that the insulin coding sequence gives the published protein ([UniProt P01308](https://www.uniprot.org/uniprotkb/P01308)).

## Limitations

- An ORF is a sequence pattern. It is not evidence that a gene exists or a protein is made.
- The reverse strand is not searched for ORFs.
- Only ATG is treated as a start codon, and only the standard genetic code is available.
- Introns, promoters, splicing and protein modifications are not modelled.
- Genes and diseases cannot be identified with this tool.

## Privacy

Sequences are processed in memory by the server running the app. The app does not save them or send them to another service. Do not enter patient data or private genetic data. Fonts are loaded from Google Fonts, which receives an ordinary web request but no sequence data.

## Future improvements

- Search all six reading frames.
- Plot GC content along the sequence with a sliding window.
- Offer other genetic codes, such as the mitochondrial code.
- Show codon usage.

## Project structure

```text
app.py             Starts the app and sets up navigation
views/             Home, Analyse and Methods pages
modules/           Calculations, charts, reports and settings
tests/             Automated tests
assets/            Logo, styles, 3D scene code and screenshots
static/            three.js library and still images of the 3D model
docs/              Study guide, deployment and presentation notes
.streamlit/        Theme and server settings
```

## Author and attribution

Created by **Ishraq Hossain** as an independent educational bioinformatics project. The code and documentation were developed with help from Claude, an AI coding assistant.

The project relies on [Biopython](https://biopython.org), [Streamlit](https://streamlit.io), [Plotly](https://plotly.com/python/) and [three.js](https://threejs.org). A copy of three.js 0.170.0 (MIT licence) is included in `static/`. The insulin sequence is public data from NCBI.

## Licence

GeneScope is available under the [MIT licence](LICENSE). The included copy of three.js has its own MIT licence, held by the three.js authors.
