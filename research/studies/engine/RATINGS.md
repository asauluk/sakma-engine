# Ratings of our chess engine

Rules and maths: RATINGS_RULES.md. None of these numbers is a Chess.com rating.

## Fog of war, our own ladder (2026-12-22)

| Player | Rating | 95% range | Games |
|---|---|---|---|
| First version (net1, 1 ahead), the zero point | 1000 | fixed | 400 |
| Stockfish on our guesses (24 boards, depth 5) | 1181 | 1144 to 1231 | 600 |
| Strong now (the same plus the judge) | 1175 | 1140 to 1216 | 520 |
| Misty (0.05 s a move, our limits) | 1169 | 1121 to 1228 | 239 |
| Strong before the judge (net2, 3 ahead, danger sense) | 1089 | 1055 to 1135 | 719 |

## Normal chess, on the Lichess blitz scale (2026-12-22)

Fixed points: maia1 1368, maia5 1422, maia9 1537, their Lichess blitz ratings read on 2026-12-24.

| Version | Lichess-scale rating | 95% range | Games | Lichess-style Glicko-2 | Cautious Chess.com blitz guess |
|---|---|---|---|---|---|
| First version, 1 ahead | 1265 | 1224 to 1305 | 300 | 1267 | off the table |
| Strong before the judge, 3 ahead | 1582 | 1547 to 1615 | 300 | 1585 | about 1120 |
| Strong now, 3 ahead | 1605 | 1570 to 1644 | 300 | 1604 | about 1150 |
| Before the judge, 5 ahead | 1822 | 1774 to 1872 | 300 | 1831 | about 1460 |
| With the judge, 5 ahead | 1826 | 1784 to 1882 | 300 | 1837 | about 1480 |

How much the fixed points matter: the same bots have higher Lichess rapid ratings (1553, 1651, 1731). On those, the same games give: First version, 1 ahead 1468 (1434 to 1506); Strong before the judge, 3 ahead 1785 (1755 to 1819); Strong now, 3 ahead 1808 (1770 to 1848); Before the judge, 5 ahead 2025 (1975 to 2078); With the judge, 5 ahead 2028 (1989 to 2080).

## Normal chess, Stockfish 16 limited strengths (UCI_Elo scale, second opinion)

Before the judge, 5 ahead: 1745 (1719 to 1771), 800 games. 3 ahead: 1386 (1339 to 1434), 200 games.
