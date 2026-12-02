# biolib

Every morloc-bio module, at the versions pinned in package.yaml, in one import

## Installation

Install Morloc, build an environment if you do not have one, then enter a
shell in it and install this module:

```sh
curl -fsSL https://morloc.io/install.sh | sh
mim new      # build the environment
mim shell    # enter the environment
morloc install morloc-bio/biolib
```

Details on Morloc and its installation are in the
[documentation](https://morloc-project.github.io/docs/).

## Examples

Import every biolib module at once and build a tool from them:

```sh
cat > tools.loc << 'EOF'
module tools (names, toFasta)

import root
import bio/biolib

--' Names of the sequences in a FASTA file
names :: Str -> <IO> [Str]
names = fastaNames

--' Convert FASTQ to FASTA
toFasta :: Str -> Str -> <IO> ()
toFasta fq fa = writeFasta fa (mapSource (map readBases) (readFastq fq))
EOF
morloc make -o tools tools.loc

printf '>chr1 test genome\nACGTACGTACGGGGCCCCAATTTTAAAACC\n' > genome.fa
printf '@r1\nACGT\n+\nIIII\n@r2\nGGCC\n+\nIIII\n' > reads.fq
```

List the sequences of a FASTA file:

```sh
./tools names genome.fa
["chr1"]
```

Convert FASTQ to FASTA:

```sh
./tools toFasta reads.fq reads.fa && cat reads.fa
>r1
ACGT
>r2
GGCC
```
