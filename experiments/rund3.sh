#!/bin/bash
e=$1; T=${2:-580}
timeout $T Singular -q ${e}_direct.sing > logs4/${e}_direct.log 2>&1; echo "EXIT $?" >> logs4/${e}_direct.log
