#!/bin/bash
# Second queue: size control, then Leningrad runs. Safe to rerun.
cd ~/taam-model-pilot/taam448 || exit 1
PY=~/taam-model-pilot/venv/bin/python; ok=1
run(){ n=$1; shift
  s=$(date +%s); echo "$(date '+%F %T') start $n"
  $PY btrain.py $n "$@" > $n.log 2>&1; r=$?
  echo "$(date '+%F %T') end $n exit=$r secs=$(( $(date +%s)-s ))"; [ $r = 0 ] || ok=0; }
run mwide448 wide 10 crops
run mL wide 10 crops,cropsL
run mall wide 10 crops,crops19,cropsL
[ $ok = 1 ] && $PY bev.py mwide448 mwide mL mall mwide448+mwide+mL+mall > eval2.log 2>&1
echo "$(date '+%F %T') all finished ok=$ok"
