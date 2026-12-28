# Study guide: understand and explain your project

Read this with the code open. The aim is to explain each decision in your own words.

## The path of a sequence

1. `views/analyse.py` receives text or a file.
2. `modules/sequence_input.py` cleans and checks it.
3. `modules/analysis.py`, `transform.py` and `orf.py` calculate results.
4. `modules/charts.py` draws them, and `modules/report.py` creates the downloads.

The calculations do not depend on the website. That is why they can be tested separately and reused.

## Biology and the code behind it

### GC content: `modules/analysis.py`

```python
return 100 * count / self.length
```

`self.length` includes N. For `GCATN`, GC is 2 out of 5, so 40%. Leaving N out would give 50%. Neither is wrong, but the choice must be stated.

G-C pairs have three hydrogen bonds and A-T pairs have two. GC-rich DNA is usually harder to separate. Base stacking also contributes a lot to this stability.

### Strands: `modules/transform.py`

The two DNA strands run in opposite directions. The complement of `ATGC` is `TACG`, read 3' to 5'. Written in the normal 5' to 3' direction, it becomes `GCAT`, the reverse complement.

### Transcription: `modules/transform.py`

RNA polymerase reads the template strand. The RNA therefore matches the other strand, called the coding strand, with U in place of T. The app assumes that you enter the coding strand.

### Translation: `modules/transform.py`

```python
complete = in_frame[: len(in_frame) - len(in_frame) % 3]
```

`% 3` finds how many bases are left after making groups of three. This line removes them, because one or two bases cannot form a codon.

### Open reading frames: `modules/orf.py`

```python
for i in range(offset, len(sequence) - 2, 3):
```

The loop moves three bases at a time. `offset` is 0, 1 or 2, which gives the three forward frames. The code remembers the first ATG and closes the ORF at the next stop codon **in that frame**.

```python
ORF(offset + 1, start + 1, i + 3, codon, protein)
```

Python counts from 0 and biologists count from 1, so the start needs `+ 1`. `i + 3` is the last base of the stop codon.

Work through `ATGAAATAA` by hand: start 1, end 9, 9 bases, protein `MK`, 2 amino acids.

### 3D model: `modules/helix3d.py` and `assets/helix.js`

Python prepares the facts for each base pair: the base, its partner and its codon. JavaScript, the language of web browsers, uses the three.js library to draw them.

The shape uses average values for B-form DNA, the common form in cells. Each pair sits 3.4 angstroms above the last, and 10.5 pairs make one full turn. A and G are drawn with two rings, and C and T with one, as in the real molecules. A-T pairs have two hydrogen bonds and G-C pairs have three.

The order of the bases is yours. The shape is the same standard helix for every sequence.

## Why trust the results?

- All 64 codons are checked against a table written separately from Biopython.
- The human insulin coding sequence gives the published 110 amino acid protein.
- 200 random sequences are checked with a second method.
- The bundled insulin sequence was compared with the NCBI record and matched at all 333 bases.

Tests reduce the chance of mistakes. They do not make this a research or clinical tool.

## Questions you may be asked

**Is an ORF a gene?**
No. It is a stretch of codons between a start and a stop. Short ones appear by chance. Showing that it is a gene needs more evidence, such as similarity to known genes or RNA and protein data.

**Why does this work on insulin but not on most raw human genes?**
The example is a coding sequence with introns already removed. Raw genomic DNA contains introns, which can interrupt the reading frame.

**Is the 110 amino acid result the insulin hormone?**
It is preproinsulin, the first form. Cells remove the signal peptide and C-peptide. Mature insulin has 51 amino acids in two chains.

**Why search only three frames?**
Three is the first version's scope. The reverse strand adds three more. The code could search the reverse complement and convert the positions back.

**What happens with N?**
N counts towards the length. A codon with N becomes X unless every possible base gives the same amino acid, as in GGN for glycine.

**Does the app use AI?**
No. The results come from fixed rules. An AI coding assistant helped with development.

**What did you do yourself?**
Answer honestly. Describe the goals and decisions you made, what you tested, and what you changed. Making one improvement yourself will give you a stronger answer.

**Is the 3D model a structure prediction?**
No. It places the entered bases on an average helix. Real DNA bends and varies with its sequence and surroundings, and this app does not calculate that.

## A good first change to make yourself

Open `modules/config.py` and add another public sequence to `EXAMPLES`, with its NCBI accession number. Run the tests, then load it in the app. After that, try adding a reverse-strand ORF search with a new test.
