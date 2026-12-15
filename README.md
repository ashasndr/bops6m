# Bops6M - Gabriel, Ashley & Yanis - BPM detection project & comparison
The aim of this project is to create a tool to detect the BPM of a track without any machine learning using three different methods (autocorrelation, fourier envelopes, and peaks) and to then compare the quality of the results given for each method.
This project was made in an academic context at the University of Rennes for our fifth semester in the context of "R5.C.06 - Exploitation de la base de données".

## Setup (with [nix](https://nixos.org/download/))
```bash
git clone https://github.com/ashasndr/bops6m.git
cd bops6m
nix-shell
```

Dataset setup (optional, but if needed):
```bash
git clone https://github.com/GiantSteps/giantsteps-tempo-dataset.git
cd giantsteps-tempo-dataset  # this is already in the gitignore btw
sed -i 's|#!/bin/bash -|#!/usr/bin/env bash|g' *.sh 
./audio_dl.sh
cd ..
```

Do make sure you are in the right repo, since you're pulling another one in this

## Usage examples:
### Using it on an audio file (or multiple)
```bash
./src/estimate.py path/to/file.mp3
```
```bash
./src/estimate.py path/to/file.mp3 path/to/file.opus path/to/file.flac path/to/file.wav
```
The data from the audios will be stored in `./results/estimations_custom.csv`

### Extra: get via link(s) or youtube query(ies)
This uses yt-dlp, included in the nix shell but you can also install it with the package manager of your choice.
```bash
./bpmtest.sh "https://youtu.be/GDYVdDHIZ8A"
```
```bash
./bpmtest.sh "yt: 31sentinel - tied up"
```
you can of course do multiple
```bash
./bpmtest.sh "yt: madeon - lonely space age" "https://youtu.be/YuhEZdg2wvE" "yt: atura - without u" "https://youtu.be/7bChDftBFEo" "https://youtube.com/ds8DREO6hto"
```

These audios get removed after the analysis is done. Do not share the audios if you copy them unless you have the legal right to do so.

### Estimating dataset bpm:
```bash
# first step: build a file with both the v1 dataset and v2 dataset
./src/build_ground_truth.py

# second step: backup all sounds into a binary
./src/load_librosa.py

# third step: estimate all data
./src/estimate.py
```
You shouldn't need to do this except if you were to change the parameters,
`results/estimations.csv`, `./data/processed/*` already contain the results of the analyses.

## Data:
The dataset is from:
https://github.com/GiantSteps/giantsteps-tempo-dataset
