# AlgoArcade – DAA Game Suite

Nine short games, one per Design & Analysis of Algorithms concept. In every game you
play first, then the game shows the optimal answer and how the algorithm found it,
gives you a score out of 100, and saves it to the scoreboard.

## Run

```
pip install pygame-ce
python main.py
```

(Classic `pygame` works too.) Scores are saved in `scores.json` next to `main.py`.

## Games

| # | Game | DAA concept | What the algorithm shows |
|---|------|-------------|--------------------------|
| 1 | Tower of Hanoi | Recursion / Divide & Conquer | Race the recursive solver; live call stack; T(n)=2T(n-1)+1 = 2^n-1 |
| 2 | Coin Rush | Greedy | Greedy vs optimal (DP) coin count; tricky coins {1,7,10,25} show greedy failing |
| 3 | Backpack Heist | 0/1 Knapsack (DP) | DP table fills cell by cell, then traceback of the best items |
| 4 | N-Queens | Backtracking | Step-by-step place / attacked / BACKTRACK animation |
| 5 | Word Ladder | BFS | BFS levels (queue order) and the guaranteed shortest ladder |
| 6 | Island Hopper | MST (Kruskal / Prim) | Kruskal accepts/rejects edges with Union-Find; Prim gives the same cost |
| 7 | Job Slot Rush | Job Sequencing (Greedy) | Jobs by profit, each put in the latest free slot before its deadline |
| 8 | Merge Master | Divide & Conquer (Merge Sort) | Split/merge tree races you; T(n)=2T(n/2)+n = O(n log n) |
| 9 | NP-Hard Maze | NP-hard TSP / Approximation | Brute-force (n-1)!/2 explosion table, Nearest Neighbour + 2-opt vs exact Held-Karp |

## Score

Score = how close you got to the optimal answer (100 = optimal), e.g.
`optimal moves / your moves` for Hanoi, `your value / optimal value` for Knapsack.

## Files

- `main.py`: name entry, menu, scoreboard
- `common.py`: colours, buttons, text, score saving
- `games/*.py`: one file per game; the algorithm functions are at the top of each file
