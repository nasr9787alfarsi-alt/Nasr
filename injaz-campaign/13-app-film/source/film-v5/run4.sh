#!/bin/bash
# low-resolution review render, 432x768; resumes where it stopped
cd "$(dirname "$0")"; export CODE=../../lk/code5 ASSETS=../../lk OMP_NUM_THREADS=1
for k in 0 1; do taskset -c $((2*k)),$((2*k+1)) python3 film.py rv 432 8 $k:1032:2 >rw$k.log 2>&1 & done; wait
