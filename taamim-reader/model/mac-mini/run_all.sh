#!/bin/bash
# Runs the three trainings in order, then the evaluation. Safe to rerun: a cut-off run resumes from ck_<name>.pt.
cd ~/taam-model-pilot/taam448 || exit 1
PY=~/taam-model-pilot/venv/bin/python; ok=1
run(){ n=$1; shift
  s=$(date +%s); echo "$(date '+%F %T') start $n"
  $PY btrain.py $n "$@" > $n.log 2>&1; r=$?
  echo "$(date '+%F %T') end $n exit=$r secs=$(( $(date +%s)-s ))"; [ $r = 0 ] || ok=0; }
run m448 small 10 crops
run mboth small 10 crops,crops19
run mwide wide 10 crops,crops19
[ $ok = 1 ] && $PY bev.py small m448 mboth mwide m448+mboth+mwide > eval.log 2>&1
echo "$(date '+%F %T') all finished ok=$ok"
