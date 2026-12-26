"""A two-minute check: the network's guesses against random guesses, then three moves ahead against one."""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from fog import NETS, load_judge, load_net, match, player, score

load_net(NETS + "/net2.npz", 0)
load_judge(NETS + "/judge.npz", 0)


def show(name, a, b, games, seed):
    mean, low, high = score(match(a, b, games, seed=seed, rand_plies=2))[:3]
    print(f"{name:40s} {mean:.1%}  95% interval {low:.1%} to {high:.1%}  ({games} games)", flush=True)


best = dict(samples=12, dev=40, keep=8, danger=2, judge=0.5)
show("Learned guesses v random guesses", player("learned", depth=1, **best), player("uniform", depth=1, **best), 200, 1)
show("Three moves ahead v one", player("learned", depth=3, **best), player("learned", depth=1, **best), 100, 1000)
