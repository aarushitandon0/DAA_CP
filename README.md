# AlgoArcade

AlgoArcade is a collection of nine small games built with Python and Pygame. Each game teaches one topic from Design and Analysis of Algorithms (DAA).

You solve a problem yourself, and the game shows how an algorithm solves it. You get a score out of 100 based on how close you came to the best answer.

## Contents

- [Games at a glance](#games-at-a-glance)
- [Getting started](#getting-started)
- [Settings](#settings)
- [System architecture](#system-architecture)
- [How each game works](#how-each-game-works)
- [Scoring](#scoring)
- [Project structure](#project-structure)
- [C++ console version](#c-console-version)
- [Troubleshooting](#troubleshooting)

## Games at a glance

| # | Game | Topic | Goal |
|---|------|-------|------|
| 1 | Tower of Hanoi | Recursion, divide and conquer | Move every disk to the last peg |
| 2 | Coin Rush | Greedy | Pay an exact amount with the fewest coins |
| 3 | Backpack Heist | 0/1 knapsack, dynamic programming | Pack the most value within a weight limit |
| 4 | N-Queens | Backtracking | Place N queens so none attack each other |
| 5 | Word Ladder | Breadth-first search (BFS) | Turn one word into another, one letter at a time |
| 6 | Island Hopper | Minimum spanning tree | Connect all islands at the lowest cost |
| 7 | Job Slot Rush | Job sequencing, greedy | Earn the most profit before the deadlines |
| 8 | Merge Master | Merge sort, divide and conquer | Sort eight blocks with the fewest swaps |
| 9 | NP-Hard Maze | Travelling salesman, approximation | Find a short round trip through ten cities |

## Getting started

You need Python 3 and pip. The only package to install is `pygame-ce`.

1. Download the project:

   ```
   git clone https://github.com/aarushitandon0/DAA_CP.git
   cd DAA_CP
   ```

2. Install the package:

   ```
   python -m pip install -r requirements.txt
   ```

3. Start the game:

   ```
   python main.py
   ```

4. Type your name, press Enter, and click a game.

## Settings

Settings are optional. To change them, copy `.env.example` to a new file named `.env` and edit the values. The game runs with the defaults if there is no `.env` file.

| Setting | Default | Meaning |
|---------|---------|---------|
| `ALGOARCADE_FPS` | `60` | Frames per second, from 10 to 240 |
| `ALGOARCADE_SCORE_FILE` | `scores.json` | Where scores are saved |

The file contains no passwords or API keys. System environment variables with the same names override it. Restart the game after changing a setting.

## System architecture

The system is organised by algorithm design paradigm. Each game is one problem, solved with the paradigm it is meant to teach.

### Paradigm map

```mermaid
flowchart TD
    A["AlgoArcade"] --> DC["Divide and conquer"]
    A --> G["Greedy"]
    A --> DP["Dynamic programming"]
    A --> BT["Backtracking"]
    A --> GT["Graph traversal"]
    A --> NP["NP-hard problems"]
    DC --> H["Tower of Hanoi"]
    DC --> M["Merge sort"]
    G --> C["Coin change"]
    G --> J["Job sequencing"]
    G --> K["MST: Kruskal and Prim"]
    DP --> KS["0/1 knapsack"]
    DP --> CD["Coin change: exact answer"]
    DP --> HK["TSP: Held-Karp"]
    BT --> Q["N-Queens"]
    GT --> B["Word ladder: BFS"]
    NP --> NN["TSP: Nearest Neighbour and 2-opt"]
    NP --> BF["TSP: brute force estimate"]
```

### How a problem moves through the system

```mermaid
flowchart LR
    I["Generate or choose problem"] --> P["Player's solution"]
    I --> S["Algorithm for that paradigm"]
    S --> T["Steps to animate"]
    S --> O["Reference answer"]
    P --> E["Compare: score out of 100"]
    O --> E
    E --> D[("scores.json")]
```

### Algorithm design table

Space means the extra memory used by the algorithm itself, without the steps saved for animation.

| Problem | Paradigm | Main data structure | Core rule | Time | Space |
|---------|----------|---------------------|-----------|------|-------|
| Tower of Hanoi | Divide and conquer | Recursion stack | T(n) = 2T(n-1) + 1 | O(2^n) | O(n) |
| Merge sort | Divide and conquer | Arrays | T(n) = 2T(n/2) + n | O(n log n) | O(n) |
| Coin change | Greedy | Sorted coins, list | Take the largest coin that fits | O(m log m + m + k) | O(m + k) |
| Coin change, exact | Dynamic programming | 1D table | best[x] = 1 + min(best[x - c]) | O(A x m) | O(A) |
| Job sequencing | Greedy | Sorted jobs, slot array | Highest profit first, latest free slot | O(n log n + n x d) | O(n + d) |
| MST, Kruskal | Greedy | Sorted edges, Union-Find | Take the cheapest edge with no cycle | O(E log E) | O(V + E) |
| MST, Prim | Greedy | Cost matrix, key array | Take the cheapest edge leaving the tree | O(V^2) | O(V^2) |
| 0/1 knapsack | Dynamic programming | 2D table | dp[i][w] = max(dp[i-1][w], v + dp[i-1][w-wt]) if wt fits, otherwise dp[i-1][w] | O(n x W) | O(n x W) |
| N-Queens | Backtracking | Column array, recursion stack | Place if safe, otherwise undo | Exponential search, about N! | O(N) |
| Word ladder | Graph traversal | Queue, parent map | Visit level by level | O(V + E) | O(V) |
| TSP, Nearest Neighbour | Greedy heuristic | Unvisited set | Go to the closest unvisited city | O(n^2) | O(n) |
| TSP, 2-opt | Local search | Tour array | Reverse a segment if it shortens the tour | O(n^2) checks per pass | O(n) |
| TSP, Held-Karp | Dynamic programming | Map keyed by (city set, last city) | Extend each subset by one city | O(n^2 x 2^n) | O(n x 2^n) |

Here m is the number of coin types, k the coins used, A the amount, d the number of slots, W the capacity, and V and E the nodes and edges.

### Why each paradigm fits

- **Divide and conquer:** The problem splits into smaller copies of itself, and their answers are combined.
- **Greedy:** The best local choice leads to the best overall answer. This holds for MST and job sequencing. It holds for the normal coins in Coin Rush, but not always for the tricky ones.
- **Dynamic programming:** The same subproblems repeat, and an optimal answer is built from optimal smaller answers. Saving them avoids repeated work.
- **Backtracking:** A partial solution that breaks a rule can be dropped early, with every arrangement that extends it.
- **BFS:** Every edge counts as one step, so the first visit to a word uses the fewest steps.
- **NP-hard:** No polynomial-time exact method is known for TSP. The heuristic is fast but may miss the best tour, and Held-Karp is exact but practical only for small inputs.

### Correctness and scoring

| Game | Reference answer used for the score |
|------|-------------------------------------|
| Tower of Hanoi | 2^n - 1 moves |
| Coin Rush | Dynamic programming minimum |
| Backpack Heist | dp[n][W] |
| N-Queens | N placements, one per queen |
| Word Ladder | BFS shortest path |
| Island Hopper | Kruskal cost |
| Job Slot Rush | Greedy profit |
| Merge Master | n minus the number of permutation cycles, the fewest swaps |
| NP-Hard Maze | Held-Karp tour length |

## How each game works

### 1. Tower of Hanoi

- **Play:** Choose 3 to 7 disks. Click a peg to pick up its top disk, then click another peg to drop it. Keys 1, 2 and 3 also work. A larger disk cannot sit on a smaller one.
- **Algorithm:** Move n-1 disks to the spare peg, move the largest disk, then move the n-1 disks back on top. The call stack is shown during the race.
- **Complexity:** T(n) = 2T(n-1) + 1 = 2^n - 1 moves, so O(2^n).

### 2. Coin Rush

- **Play:** Click coins until they add up to the target, then press PAY.
- **Algorithm:** Greedy takes the largest coin that fits. Dynamic programming finds the true minimum. Try the coins {1, 7, 10, 25} to see greedy fail: for 14, it uses five coins (10+1+1+1+1) when two are enough (7+7).
- **Complexity:** Greedy makes O(k) choices for k coins used, after sorting the coin types. Dynamic programming takes O(amount x coin types).

### 3. Backpack Heist

- **Play:** Click items to add or remove them, then press STEAL.
- **Algorithm:** The table cell dp[i][w] holds the best value using the first i items and capacity w. It fills one cell at a time, then the chosen items are traced back.
- **Complexity:** O(n x W) time and space, where W is the capacity.

### 4. N-Queens

- **Play:** Choose a board size from 4 to 8. Click squares to add or remove queens. No two may share a row, column or diagonal.
- **Algorithm:** Fill the board row by row. If a row has no safe square, go back and move the previous queen. Press Watch Backtracking to see each step. After you watch, that board size gives you no score until you restart the program.
- **Complexity:** The search explores on the order of N! placements in the worst case.

### 5. Word Ladder

- **Play:** Type a three-letter word that changes one letter of the last word, then press Enter. Reach the target in as few steps as you can.
- **Algorithm:** Words are nodes, and words one letter apart are joined by edges. BFS explores level by level, so the first path it finds to the target is the shortest.
- **Complexity:** O(V + E) for V words and E connections.

### 6. Island Hopper

- **Play:** Click lines to add or remove bridges. Press Build when all islands are connected.
- **Algorithm:** Kruskal takes the cheapest bridge that does not form a cycle, using Union-Find. Prim grows one tree and gives the same total cost.
- **Complexity:** Kruskal is O(E log E). This version of Prim is O(V^2).

### 7. Job Slot Rush

- **Play:** Click a job, then a time slot no later than its deadline. Press Done when finished.
- **Algorithm:** Sort jobs by profit, highest first. Put each one in the latest free slot on or before its deadline, or skip it if there is none.
- **Complexity:** O(n^2) in the worst case, or O(n log n) with Union-Find.

### 8. Merge Master

- **Play:** Press START RACE, then drag one block onto another to swap them. Sort from small to large.
- **Algorithm:** Split the array down to single elements, then merge the sorted halves. A tree shows each split and merge.
- **Complexity:** T(n) = 2T(n/2) + n, so O(n log n).

### 9. NP-Hard Maze

- **Play:** Start at H and click every city once. The trip returns home automatically.
- **Algorithm:** Your trip is compared with Nearest Neighbour improved by 2-opt, and with the exact answer from Held-Karp dynamic programming. A table also estimates how long brute force would take.
- **Complexity:** Nearest Neighbour and each 2-opt pass examine O(n^2) choices. Held-Karp is O(n^2 x 2^n). Brute force has (n-1)!/2 different tours to check.

## Scoring

A score of 100 means you matched the best answer.

- **When less is better** (moves, coins, cost, distance): score = 100 x best / yours
- **When more is better** (value, profit): score = 100 x yours / best

Scores are rounded and kept between 0 and 100. Time is shown in some games but does not affect the score. Giving up in Word Ladder saves no score.

The scoreboard shows the number of plays, the top score, your best score and recent games. To reset it, close the game and delete the score file.

## Project structure

```
DAA_CP/
|-- main.py            Name screen, menu and scoreboard
|-- common.py          Settings, drawing helpers and score saving
|-- games/
|   |-- hanoi.py       Tower of Hanoi
|   |-- coins.py       Coin Rush
|   |-- knapsack.py    Backpack Heist
|   |-- nqueens.py     N-Queens
|   |-- wordladder.py  Word Ladder
|   |-- mst.py         Island Hopper
|   |-- jobs.py        Job Slot Rush
|   |-- mergesort.py   Merge Master
|   `-- tsp.py         NP-Hard Maze
|-- AlgoArcade.cpp     C++ console version
|-- .env.example       Example settings
|-- requirements.txt   Python package list
`-- scores.json        Saved scores
```

## C++ console version

`AlgoArcade.cpp` is a separate text-based program with five modules: Tower of Hanoi, Merge Sort Arena, Coin Change Casino, Knapsack Heist and Complexity Lab. It does not include all nine games.

To build it with g++:

```
g++ -std=c++17 -O2 -o AlgoArcade AlgoArcade.cpp
```

Run it with `.\AlgoArcade.exe` on Windows or `./AlgoArcade` on Linux and macOS.

## Troubleshooting

- **No module named pygame:** Run the install command again with the same Python you use to start the game.
- **An Application Control policy has blocked this file:** Windows is blocking Pygame's files. Try another computer or ask whoever manages the device to allow it.
- **Scores are not saved:** Check that the folder is writable and that the folder in `ALGOARCADE_SCORE_FILE` exists.
