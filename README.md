# Project R506 - Yanis, Ashley & Gabriel

## Setup (with [nix](https://nixos.org/download/))
```bash
git clone <thisrepo>
nix-shell
git clone https://github.com/GiantSteps/giantsteps-tempo-dataset.git
cd giantsteps-tempo-dataset  # this is already in the gitignore btw
sed -i 's|#!/bin/bash -|#!/usr/bin/env bash|g' *.sh 
./audio_dl.sh
```

Do make sure you are in the right repo, since you're pulling another one in this

## Data:
The dataset is from:
https://github.com/GiantSteps/giantsteps-tempo-dataset
