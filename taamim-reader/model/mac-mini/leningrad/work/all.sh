#!/bin/bash
cd ~/taam-model-pilot/leningrad/work; PY=~/taam-model-pilot/venv/bin/python
export LF=.60 LPRE=preL LOUT=$HOME/taam-model-pilot/taam448/cropsL; mkdir -p $LOUT; date
$PY prepL.py 'range(1,241)' && $PY palL.py 'range(1,241)' && $PY cutpL.py 'range(1,241)'; echo "cut finished rc=$?"; date
