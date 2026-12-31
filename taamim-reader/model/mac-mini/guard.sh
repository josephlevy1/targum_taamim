#!/bin/bash
# runs one benchmark; kills only that process if pressure rises or swap grows
s0=$(sysctl -n vm.swapusage | awk '{print $6}')
/usr/bin/time -l venv/bin/python bench.py $1 2>time_$1.txt & w=$!
minfree=100
while kill -0 $w 2>/dev/null; do
 p=$(sysctl -n kern.memorystatus_vm_pressure_level); s=$(sysctl -n vm.swapusage | awk '{print $6}')
 f=$(memory_pressure -Q | awk '/percentage/{print $5+0}'); [ "$f" -lt $minfree ] && minfree=$f
 if [ "$p" != 1 ] || [ "$s" != "$s0" ]; then echo "STOPPED pressure=$p swap=$s"; pkill -P $w; break; fi
 sleep 0.5
done
wait $w; echo "$1 exit $? min free% $minfree swap $(sysctl -n vm.swapusage | awk '{print $6}')"
grep -E 'real|maximum resident|peak memory|Error|error' time_$1.txt
