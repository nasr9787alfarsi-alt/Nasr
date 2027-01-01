# go.sh OUT W SPP framesA framesB
cd "$(dirname "$0")"; export CODE=../../lk/code5 ASSETS=../../lk OMP_NUM_THREADS=1
taskset -c 0,1 python3 film.py $1 $2 $3 $4 >g0.log 2>&1 & taskset -c 2,3 python3 film.py $1 $2 $3 $5 >g1.log 2>&1 & wait; grep -h "Error\|FR " g0.log g1.log | tail -30
