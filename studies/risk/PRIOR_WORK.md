# Prior work on risk under hidden information (checked 2026-12-22)

A short check, not a full review. "Summary" means read through an automatic page summary, so confirm in the source before quoting in a paper.

**Closest to us**
- **Parker, Nau and Subrahmanian**, "Overconfidence or Paranoia? Search in Imperfect-Information Games" (AAAI 2006), and the 2010 book chapter "Paranoia versus Overconfidence in Imperfect-Information Games". In Kriegspiel and simpler games they compared assuming the worst reply over all possible positions with averaging over random replies. Averaging won, and more so the more is hidden. They tested no middle setting and no switching by situation. https://www.cs.umd.edu/~nau/papers/parker2010paranoia.pdf (summary)
- **Clark**, "Deep Synoptic Monte Carlo Planning in Reconnaissance Blind Chess" (NeurIPS 2021). Has "caution" and "paranoia" settings. Caution made no clear difference (ratings 1702 to 1714, error 19); more paranoia generally lowered ratings. https://arxiv.org/abs/2110.01810 (summary)
- **StrangeFish**, a blind chess program, scores moves by a weighted mix of best, worst and average outcome, as described by Stöhr, Wang and Huang (ICAART 2024). We found no published test of the weights. https://www.scitepress.org/Papers/2024/123542/123542.pdf (summary)
- **Obscuro**, Zhang and Sandholm. Strong fog of war play "involves calculated risk-taking". Reports one risky queen move when behind. No risk setting, and no measurement by situation that we found. https://arxiv.org/abs/2506.01242 (summary)
- **Murphy**, "InfoChess" (2026). Measures belief entropy, information gain and calibration in a chess-like game without captures. Our reconnaissance and inference measures are close to these. https://arxiv.org/abs/2604.15373 (summary)
- **Newman et al.** (2016), Reconnaissance Blind Multi-Chess. Set out measuring the value of information as a goal, no results. https://rbc.jhuapl.edu/static/newman_2016.pdf (summary)

**Risk in ordinary chess, by people**
- **Holdaway and Vul** (CogSci 2021), a billion online games: more risk when clearly winning or clearly losing, less when close. https://escholarship.org/uc/item/403764rd (summary)
- **Carow and Witzig** (2024): professionals take less risk under time pressure, more when worse. https://download.uni-mainz.de/RePEc/pdf/Discussion_Paper_2404.pdf (summary, last part not read)
- **Regan, Biswas and Zhou** (2014): people's errors grow with the size of the advantage. https://cdn.aaai.org/ocs/ws/ws1274/8859-38007-1-PB.pdf (summary)

**Theory and method (known results, titles found in search, papers not opened)**
- Worst case over beliefs: Gilboa and Schmeidler (1989). Smooth model separating risk from ambiguity: Klibanoff, Marinacci and Mukerji (2005).
- Optimizer's curse: Smith and Winkler (2006). Picking the best of several noisy estimates overstates its value, a reason caution might help.
- Luck against skill: AIVAT (Burch et al., 2016) removes luck when comparing poker players.
- Searching guessed boards as if they were open: Cazenave and Ventos, "The αµ Search Algorithm for the Game of Bridge" (2019).

**What we did not find:** a measured curve of risk appetite in fog of war chess, a test of appetite by board condition, or a test that separates bad luck from repeated error by lifting the fog. "Not found in a short check" is all we can claim.
