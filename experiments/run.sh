#!/bin/bash
# run.sh NAME KIND [LIBDIR] [LOGDIR]
# One Singular process for scripts/NAME_KIND.sing.  LIBDIR (lib or patch) is relative to the
# parent folder.  Limits set by the operating system: CPU seconds (RLIMIT_CPU, variable CPU,
# default 900) and address space in kB (RLIMIT_AS, variable MEMKB, default 4400000).
# The log keeps the result lines, the peak resident memory and the exit code.
# A run whose log exists is skipped.  Several workers can share one list of jobs:
#   xargs -P 4 -L 1 ./run.sh < jobs
n=$1; k=$2; L=${3:-lib}; D=${4:-logs}; o=$D/${n}_${k}.log
mkdir -p $D res
mkdir $o.lock 2>/dev/null || exit 0
[ -s $o ] && { rmdir $o.lock; exit 0; }
export SINGULARPATH=$PWD/../$L:$PWD/../lib
( ulimit -t ${CPU:-900}; ulimit -v ${MEMKB:-4400000}
  /usr/bin/time -o $o.time -f "MAXRSS_KB %M CPU_s %U SYS_s %S ELAPSED_s %e" Singular -q scripts/${n}_${k}.sing ) > $o.raw 2>&1
c=$?
grep -E "^(RESULT|PHASE|CHECK|CERT|VERIFY|NATIVE|WE)|error|rror occ|emory|halt|[-0-9]+,.*[0-9]$" $o.raw | cut -c1-300 > $o
grep MAXRSS $o.time >> $o; echo "EXIT $c" >> $o
rm -f $o.raw $o.time; rmdir $o.lock
