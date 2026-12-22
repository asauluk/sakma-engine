while pgrep -f r0.py >/dev/null; do sleep 2; done
mkdir -p res
python3 run.py 2000 310000000 bold.5 bold.25 caut.25 caut.5 caut1 steep300 flat1200 > r2.log 2>&1
python3 fam.py 6000 320000000 0 1 2 3 4 > r4.log 2>&1
