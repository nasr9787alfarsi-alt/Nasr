# lane.sh CORES JOBS.. ; job = shot:first:last:stride:offset:spp:sub   preview frames 810x1440
export ASSETS=/tmp/claude-0/s/422613509628/scratchpad/lk; O=$ASSETS/an4; mkdir -p $O; cd $ASSETS/code3; c=$1; shift
for j in "$@"; do IFS=: read s a b st of n sb <<< "$j"; L=$(seq -s, $((a+of)) $st $b); SUB=$sb taskset -c $c python3 anim3.py $s $O 810 $n 0 0 1 $L >> $O/log$s 2>&1 || echo "FAIL $j"; done
