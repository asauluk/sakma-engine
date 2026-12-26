python3 studynew.py > study_new.log 2>&1
python3 run.py 8000 370000000 behindcaut+:neutral+ > r4b.log 2>&1
for k in 0 1 2 3; do for a in neutral neutral+; do echo; done; done >/dev/null
seq 0 119 | xargs -P 4 -I{} sh -c 'n={}; s=$((380000000 + n/2)); if [ $((n%2)) = 0 ]; then a=neutral; else a=neutral+; fi; python misty_risk.py misty.jsonl $a $s 1 1.0' > misty.log 2>&1
