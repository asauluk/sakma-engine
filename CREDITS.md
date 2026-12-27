# Credits

Work this project builds on or uses.

- **Smet, Calbert, Scholz, Gossink, Kwok and Webb**, "The effects of material, tempo and search depth on win-loss ratios in chess" (2003). Our test of searching one move deeper repeats theirs. We have read the abstract only.
- **Scholz, Hengst, Calbert, Antoniades, Smet, Marsh, Kwok and Gossink**, "Machine Learning for Adversarial Agent Microworlds" (MODSIM 2005). Modified chess and checkers as a way to study strategy. Our tests of unequal strength, tempo and sight build on it. We have read the 2003 abstract by the same group and a summary of this paper, not yet the full text. https://www.mssanz.org.au/modsim05/papers/scholz.pdf
- **Obscuro**, Brian Hu Zhang and Tuomas Sandholm. Superhuman fog of war chess. https://arxiv.org/abs/2506.01242
- **Misty**, Brian Liou. Open-source fog of war chess engine (GPL-3.0-or-later). https://github.com/brianhliou/misty
- **OpenSpiel**, Google DeepMind. Used to check our fog of war rules. https://github.com/google-deepmind/open_spiel
- **Lichess**, open puzzle database (CC0) and its zugzwang tagger. Used to check how zugzwang is measured. https://huggingface.co/datasets/Lichess/chess-puzzles and https://github.com/ornicar/lichess-puzzler
- **MIT Lincoln Laboratory**, "Clausewitzian Chess" (2019, DARPA CASCADE programme). Earlier work: chess with fog, orders that can fail, and unequal victory conditions. BSD-3-Clause. https://github.com/mit-ll/Clausewitzian_Chess
- **José Raúl Capablanca**, "Chess Fundamentals" (1921), Project Gutenberg. Opening and castling advice. https://www.gutenberg.org/ebooks/33870
- **Edward Lasker**, "Chess Strategy", Project Gutenberg. Development and king safety. https://www.gutenberg.org/ebooks/5614
- **Wikibooks**, "Chess Strategy/Development". https://en.wikibooks.org/wiki/Chess_Strategy/Development
- **Wikipedia**, "Dark chess" and "Chess strategy". Fog castling rules, king safety, zugzwang. https://en.wikipedia.org/wiki/Dark_chess
- **Sun Tzu**, "The Art of War", translated by Lionel Giles (1910), Project Gutenberg. https://www.gutenberg.org/ebooks/132 (with commentary) and https://www.gutenberg.org/ebooks/17405 (text only, used for the chess crosswalk)
- **melkon13**, "Fog of War: Tips I Wish I Had From the Start" (Chess.com blog, not openly licensed, cited only). https://www.chess.com/blog/melkon13/fog-of-war-tips-i-wish-i-had-from-the-start
- **Lichess**, rated standard games with Stockfish evaluations (CC0). Used for the castling study. https://huggingface.co/datasets/Lichess/standard-chess-games
- **Michael Buro**, "Statistical Feature Combination for the Evaluation of Game Positions" (1995). Earlier work on fitting a position score to winning chances with logistic regression. https://arxiv.org/abs/cs/9512106
- **FIDE**, Laws of Chess (in force from 1 January 2023). Cited by article number with our own summaries; the text is not stored because we found no reuse licence. https://handbook.fide.com/chapter/E012023
- **Wikipedia**, "Zugzwang". https://en.wikipedia.org/wiki/Zugzwang
- **C. Forsyth (Reyth)**, Chess.com post reading Sun Tzu's five factors as chess habits (not openly licensed, cited only). https://www.chess.com/blog/Reyth/aow
- **Chris Baker, Rebecca Saxe and Joshua Tenenbaum**, "Action understanding as inverse planning" (Cognition, 2009). The idea of reading hidden goals from sensible actions, used in our secret queen and hidden king tests. https://dspace.mit.edu/handle/1721.1/60852
- **Finnegan Southey, Michael Bowling and others**, "Bayes' Bluff: Opponent Modelling in Poker" (UAI 2005). Updating beliefs about an opponent from its play. https://arxiv.org/abs/1207.1411
- **Gregory Clark**, "Deep Synoptic Monte Carlo Planning in Reconnaissance Blind Chess" (NeurIPS 2021). Tracks possible hidden positions with a particle filter. Abstract read only. https://arxiv.org/abs/2110.01810
- **Kieran A. Murphy**, "InfoChess: A Game of Adversarial Inference" (2026). A chess-like game scored on guessing the enemy king's square. https://arxiv.org/abs/2604.15373
- **Secret Queen**, rules page used for our version of the variant. https://lwsed.com/tools/secret-queen/how-to-play/
- **Austin Parker, Dana Nau and V. S. Subrahmanian**, "Overconfidence or Paranoia? Search in Imperfect-Information Games" (AAAI 2006). Average against worst-case play in Kriegspiel. Our risk study extends this question. https://www.cs.umd.edu/~nau/papers/parker2006overconfidence.pdf
- **Stockfish** (GPL-3.0). Opponent and judge, run as a separate program. Its scores for about 1 million positions trained the network that helps our engine judge positions (`engine/nets/judge.npz`). https://github.com/official-stockfish/Stockfish
- **python-chess**, Niklas Fiekas (GPL-3.0-or-later). Referee for the normal chess matches. https://github.com/niklasf/python-chess
- **Vladimir Dal**, Explanatory Dictionary; **Brockhaus and Efron**, Encyclopedic Dictionary; **Max Vasmer**, Etymological Dictionary. Meaning and origin of "sakma".
- **V. I. Tantsiura and O. O. Peresada**, article on the military and strategic role of Sloboda Ukraine from the 14th to the early 17th century (Visnyk of V. N. Karazin Kharkiv National University, No. 1119, 2014, in Ukrainian). Uses "sakma" for Tatar routes across the steppe, such as the Izium sakma. https://periodicals.karazin.ua/uahistory/article/download/1386/1143/
- **Claude**, Anthropic. Wrote the code, ran the experiments and drafted the text, under my direction.
- **opowell**, obscuro-chess. An open project in the same field, found late and not yet compared with ours. https://github.com/opowell/obscuro-chess
- **PITMonitor** (2026). Raises an alarm when a model's calibration changes. Earlier work for our alarm test. https://arxiv.org/abs/2603.13156
- **World-model error in robots** (2025). Uses prediction error to spot unfamiliar situations. Earlier work for our alarm test. https://arxiv.org/abs/2503.02552
- **AI²**, Kalyan Veeramachaneni and others, MIT and PatternEx (2016). Pairs machine detection with analyst judgment in cybersecurity. The way of working here is inspired by it. https://news.mit.edu/2016/ai-system-predicts-85-percent-cyber-attacks-using-input-human-experts-0418
- **Maia**, the Computational Social Science Lab, University of Toronto. Human-like chess bots, used to rate our engine in normal chess. https://github.com/CSSLab/maia-chess
