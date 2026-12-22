while kill -0 $1 2>/dev/null; do sleep 2; done
python3 run.py 4000 365000000 scoutrisk0.01+:neutral+ > r5b.log 2>&1
