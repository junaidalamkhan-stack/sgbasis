#!/bin/bash
# runq.sh NAME KIND : 580 s CPU-time limit
e=$1; k=$2
timeout 580 Singular -q ${e}_${k}.sing > logs6/${e}_${k}.raw 2>&1; c=$?
grep -E "RESULT|error|ERROR" logs6/${e}_${k}.raw > logs6/${e}_${k}.log; echo "EXIT $c" >> logs6/${e}_${k}.log
rm -f logs6/${e}_${k}.raw
