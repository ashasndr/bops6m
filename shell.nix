{ pkgs ? import <nixpkgs> { } }:

let
  python = pkgs.python3.withPackages (ps: with ps; [
    # computing stuff
    numpy
    scipy

    # audio stuff
    librosa
    soundfile

    # datastuff
    pandas
    mutagen
    matplotlib
    seaborn # dk if needed but if ever

    # misc
    tqdm
    ipython
    jupyter
    notebook
    pytest
  ]);
in
pkgs.mkShell {
  name = "bpm-estimation-R506";

  buildInputs = [
    python

    pkgs.yt-dlp-light
    pkgs.ffmpeg
    pkgs.libsndfile
    pkgs.sox

    pkgs.python3Packages.tkinter
  ];

  shellHook = ''
    export MPLCONFIGDIR="$PWD/.cache/matplotlib"
    export NUMBA_CACHE_DIR="$PWD/.cache/numba"
    export PYTHONPYCACHEPREFIX="$PWD/.cache/pycache"
    export PYTHONPATH="$PWD/src:$PYTHONPATH"
    mkdir -p .cache data/raw data/processed results
    echo "bpm-estimation — $(python --version)"
    echo "$(which python3)"
  '';
}
