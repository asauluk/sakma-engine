"""crosswalk.csv + measures.csv -> CROSSWALK.md"""
import csv,re,collections
here=re.sub(r'[^/]*$','',__file__) or './'
R=list(csv.DictReader(open(here+'crosswalk.csv')));M=list(csv.DictReader(open(here+'measures.csv')))
N={m['id']:m['name'] for m in M};N['ALL']='All of them together'
T=['Laying Plans','Waging War','Attack by Stratagem','Tactical Dispositions','Energy','Weak Points and Strong','Maneuvering','Variation in Tactics','The Army on the March','Terrain','The Nine Situations','The Attack by Fire','The Use of Spies']
n=collections.Counter();byc=collections.defaultdict(collections.Counter);z=collections.Counter()
for r in R:
    c=int(r['count']);n[r['label']]+=c;byc[int(r['lines'].split('.')[0])][r['label']]+=c;z[r['zugzwang']]+=c
F,G,X='fits','fits only in fog',"doesn't fit";t=sum(n.values());o=[]
p=o.append
p(f"""# Art of War to chess

Sun Tzu's book has {t} numbered lines. {n[F]} ({n[F]/t:.0%}) fit ordinary chess, {n[G]} ({n[G]/t:.0%}) fit only in fog of war chess, and {n[X]} ({n[X]/t:.0%}) don't fit.

A line fits only if it has a chess rule or concept behind it and something we can count in a game. Every line was labelled twice, the second time more strictly. The passes agreed on 94% of lines, and the stricter label won each time. Both passes were Claude's, so this is not an independent check.

| Chapter | Fits | Only in fog | Doesn't fit |
|---|---|---|---|""")
for i in range(1,14):p(f"| {i}. {T[i-1]} | {byc[i][F]} | {byc[i][G]} | {byc[i][X]} |")
p(f"""
Chapter 6 carries the most: {byc[6][F]+byc[6][G]} of its {sum(byc[6].values())} lines map. Chapter 12, on fire, maps to nothing. Chapter 13, on spies, matters only in fog, where knowing the enemy king's exact square was worth about 10 points.

## Where Sun Tzu and zugzwang meet

{z['supports']} lines support the squeeze and {z['conflicts']} pull against it.

- **The strongest support is 6.4:** "if quietly encamped, he can force him to move." Chess gives this for free, because players must alternate moves and nobody may pass (FIDE 1.2 and 1.3).
- **10.6 describes mutual zugzwang:** ground where "neither side will gain by making the first move."
- **Chess forbids the advice in 11.17, 12.17 and 12.19.** Those lines say to stand still when moving gains nothing. Zugzwang works because chess takes that choice away.
- **7.36, leave an outlet, rests on a reason chess lacks.** Trapped soldiers fight harder (11.23 to 11.28, 11.51), but trapped pieces don't. Chess has two reasons of its own. Taking away every legal move without check is a draw (FIDE 5.2.1), and our fog engine also scores no legal moves as a draw. In fog, an exit can also look safe when it isn't. The engine study tried that second idea: 50.4%, range 47.9 to 53.1, so no real difference.
- **The real conflict is time.** Sun Tzu wants speed (2.5, 2.6, 11.19) and calls siege the worst policy (3.3 to 3.5). A slow squeeze has to earn its place against an early strike.
- **True zugzwang may be too rare to learn from.** In 21,491 turns of fog self-play, the share of positions where a side would rather skip its turn rounded to zero. That test is still being checked against known zugzwang puzzles. Fewer safe moves is the more practical signal.

## What the games showed

We tested 23 counters on 80,000 practice games between people, and 27 on 3,000 fog games of our engine against itself. Then we scored the ones carried forward once on games nobody had looked at (60,000 and 3,000). The question each time: with the known score and material equal, does the counter still tell us who wins?

| Principle | Where | Points per 100 games, one typical step | Verdict |
|---|---|---|---|
| Don't leave pieces attacked more often than guarded (1.24, 6.7, 6.30) | Fog | 2.4 | Confirmed |
| Know where his men are (3.18, 13.2, 13.4) | Fog | 2.0 | Confirmed |
| Be first on the field (6.1) | Ordinary | 0.6 | Repeats on new games, but too small and too close to the next three to pass our rule |
| Hold the centre, keep safe moves, free your pieces (10.3, 6.2, 11.15) | Ordinary | 0.5 to 0.6 | The first two repeat; same story as 6.1 |

- **The squeeze:** having more safe moves than the enemy helps people a little. We can't separate it from simply having active, developed pieces.
- **King exits (7.36):** open or closed made no difference we could see. Neither the squeeze nor Sun Tzu's outlet wins that argument.
- **Local majority and two fronts:** no clear effect beyond the score. I had expected local majority to be the strongest.
- **Sun Tzu's ranking (3.3):** the order did not hold.
- **Going with winning isn't causing it.** The engine studys already tried simple rewards for scouting and a cost for unguarded pieces, and neither passed. A better network for guessing hidden pieces did pass (56.4%).
- **Tried in the engine on 22 December:** count pieces attacked more often than guarded, ours and theirs, with likely hidden attackers included. It did not pass: 51.2% over 1,000 games one move ahead (97.5% interval 47.9 to 54.3) and 48.7% over 600 games three moves ahead (44.8 to 52.6).

## What can be counted

| Measure | What is counted | Do we have it? | Needs fog |
|---|---|---|---|""")
for m in M:p(f"| {m['name']} | {m['what is counted']} | {m['already have it?']} | {m['needs fog']} |")
p("\n## Lines that fit")
Z={'supports':'Supports','conflicts':'Conflicts','':''}
for i in range(1,14):
    rs=[r for r in R if r['lines'].split('.')[0]==str(i) and r['label']!=X]
    if not rs:continue
    p(f"\n### {i}. {T[i-1]}\n\n| Line | Idea | Chess rule or concept | Measure | Zugzwang | Note |\n|---|---|---|---|---|---|")
    for r in rs:
        p(f"| {r['lines']}{' (fog only)' if r['label']==G else ''} | {r['idea']} | {r['chess rule or concept']} | {', '.join(N[m] for m in r['measures'].split(', '))} | {Z[r['zugzwang']]} | {r['note']} |")
p("\n## Lines that don't fit\n\n| Line | Idea | Why not |\n|---|---|---|")
for r in R:
    if r['label']==X:
        why=r['note'] or 'No rule or concept to match';c=r['chess rule or concept']
        if c!='None':why=c+'. '+why if r['note'] else c
        if r['zugzwang']:why+=f" ({r['zugzwang']} zugzwang)"
        p(f"| {r['lines']} | {r['idea']} | {why} |")
p("""
## Sources

- Sun Tzu, The Art of War, translated by Lionel Giles (1910, public domain). [Project Gutenberg 17405](https://www.gutenberg.org/ebooks/17405), the edition of 132 without the commentary, taken from the GITenberg copy on GitHub because Gutenberg's site is blocked here.
- [FIDE Laws of Chess](https://handbook.fide.com/chapter/E012023), in force from 1 January 2023. We found no reuse licence, so only article numbers and our own summaries are kept.
- J. R. Capablanca, [Chess Fundamentals](https://www.gutenberg.org/ebooks/33870) (1921), sections 19, 20, 22 and 24.
- Wikipedia: [Chess strategy](https://en.wikipedia.org/wiki/Chess_strategy), [Zugzwang](https://en.wikipedia.org/wiki/Zugzwang), [Dark chess](https://en.wikipedia.org/wiki/Dark_chess).
- C. Forsyth, [a Chess.com post](https://www.chess.com/blog/Reyth/aow) that reads Sun Tzu's five factors as chess habits, without measurements. The only earlier mapping a short search found.
- Our own fog of war and castling results, from the project's lab notebook and engine logs.""")
open(here+'CROSSWALK.md','w').write('\n'.join(o)+'\n')
