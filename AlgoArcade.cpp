/*
 * ============================================================================
 *  A L G O A R C A D E   —   Part 1 of 2
 *  Menu-Based Multi-Game Suite for Algorithm Paradigms
 * ----------------------------------------------------------------------------
 *  Modules implemented in this half:
 *     1. Tower of Hanoi          -> Recursion
 *     2. Merge Sort Arena        -> Divide and Conquer
 *     3. Coin Change Casino      -> Greedy Algorithms & their Limitations
 *     4. Knapsack Heist          -> Dynamic Programming (0/1 Knapsack)
 *     5. Complexity Lab          -> Recurrence Relations & Asymptotic Analysis
 *
 *  (Part 2 will add: Backtracking & Pruning (N-Queens),
 *                    Graph Algorithms — MST (Kruskal/Prim, Union-Find))
 *
 *  Build :  g++ -std=c++17 -O2 -o algoarcade algoarcade.cpp
 *  Run   :  ./algoarcade
 * ============================================================================
 */

#include <iostream>
#include <vector>
#include <string>
#include <algorithm>
#include <iomanip>
#include <limits>
#include <random>
#include <sstream>
#include <chrono>
#include <cmath>
#include <cstdlib>
#include <cctype>

using namespace std;

/* ===========================================================================
 *  SECTION 0 : Small shared utilities
 * =========================================================================== */

namespace util {

static mt19937 rng(static_cast<unsigned>(
    chrono::steady_clock::now().time_since_epoch().count()));

int randInt(int lo, int hi) {
    uniform_int_distribution<int> d(lo, hi);
    return d(rng);
}

void line(char c = '-', int n = 74) {
    cout << string(n, c) << "\n";
}

void banner(const string& title) {
    cout << "\n";
    line('=');
    cout << "  " << title << "\n";
    line('=');
}

void clearInput() {
    cin.clear();
    cin.ignore(numeric_limits<streamsize>::max(), '\n');
}

/* Robust integer reader: keeps asking until a valid int in [lo,hi] arrives.
   Returns `lo-1` sentinel never; loops until valid or EOF (then returns lo). */
int readInt(const string& prompt, int lo, int hi) {
    int x;
    while (true) {
        cout << prompt;
        if (cin >> x) {
            if (x >= lo && x <= hi) return x;
            cout << "  [!] Please enter a value between " << lo
                 << " and " << hi << ".\n";
        } else {
            if (cin.eof()) return lo;          // graceful exit on piped input
            cout << "  [!] That is not a number. Try again.\n";
            clearInput();
        }
    }
}

void pause() {
    cout << "\n  (press Enter to return to the menu) ";
    clearInput();
    if (!cin.eof()) cin.get();
    cout << "\n";
}

string vecToStr(const vector<int>& v) {
    ostringstream os;
    os << "[ ";
    for (size_t i = 0; i < v.size(); ++i) os << v[i] << (i + 1 < v.size() ? ", " : " ");
    os << "]";
    return os.str();
}

} // namespace util


/* ===========================================================================
 *  SECTION 1 : TOWER OF HANOI   —   Recursion
 * ---------------------------------------------------------------------------
 *  Recurrence : T(n) = 2*T(n-1) + 1,  T(1) = 1
 *  Closed form: T(n) = 2^n - 1          =>   Theta(2^n)
 * =========================================================================== */

namespace hanoi {

struct State {
    vector<vector<int>> peg;   // peg[0..2], top of stack = back of vector
    long long moves = 0;
};

void draw(const State& s) {
    const char* names[3] = {"A", "B", "C"};
    cout << "\n";
    for (int p = 0; p < 3; ++p) {
        cout << "   Peg " << names[p] << " : ";
        if (s.peg[p].empty()) cout << "(empty)";
        for (size_t i = 0; i < s.peg[p].size(); ++i) {
            cout << string(s.peg[p][i], '#') << " ";
        }
        cout << "\n";
    }
    cout << "   Moves made: " << s.moves << "\n";
}

/* Recursive solver. Prints each move; counts total. */
void solve(int n, char from, char to, char via, long long& counter, bool verbose) {
    if (n == 0) return;
    solve(n - 1, from, via, to, counter, verbose);
    ++counter;
    if (verbose)
        cout << "   Move " << setw(4) << counter << " : disk " << n
             << "  " << from << " -> " << to << "\n";
    solve(n - 1, via, to, from, counter, verbose);
}

bool tryMove(State& s, int from, int to) {
    if (from < 0 || from > 2 || to < 0 || to > 2 || from == to) {
        cout << "  [!] Invalid pegs.\n";
        return false;
    }
    if (s.peg[from].empty()) {
        cout << "  [!] Peg " << char('A' + from) << " is empty.\n";
        return false;
    }
    int disk = s.peg[from].back();
    if (!s.peg[to].empty() && s.peg[to].back() < disk) {
        cout << "  [!] Cannot place disk " << disk << " on smaller disk "
             << s.peg[to].back() << ".\n";
        return false;
    }
    s.peg[from].pop_back();
    s.peg[to].push_back(disk);
    ++s.moves;
    return true;
}

void play() {
    util::banner("MODULE 1  |  TOWER OF HANOI  —  Recursion");
    cout << "  Goal : move the whole stack from peg A to peg C.\n"
            "  Rules: one disk at a time; never put a larger disk on a smaller one.\n";

    int n = util::readInt("\n  How many disks (1-8)? > ", 1, 8);
    long long optimal = (1LL << n) - 1;

    cout << "\n  Before you start — what is the MINIMUM number of moves?\n";
    long long guess = util::readInt("  Your guess > ", 0, 100000);
    if (guess == optimal) cout << "  Correct! +10 points. 2^n - 1 it is.\n";
    else cout << "  Not quite — the optimum is " << optimal
              << " , because T(n) = 2T(n-1)+1 = 2^n - 1.\n";

    cout << "\n  1) Play it myself\n  2) Watch the recursive solution\n";
    int mode = util::readInt("  Choose > ", 1, 2);

    if (mode == 2) {
        long long c = 0;
        cout << "\n";
        solve(n, 'A', 'C', 'B', c, n <= 5);
        if (n > 5) cout << "   (move list suppressed for n > 5)\n";
        cout << "\n  Solved in " << c << " moves — exactly 2^" << n << " - 1.\n";
        cout << "\n  Recurrence   : T(n) = 2T(n-1) + 1,  T(1) = 1\n"
                "  Expansion    : 1 + 2 + 4 + ... + 2^(n-1) = 2^n - 1\n"
                "  Complexity   : Theta(2^n) time, Theta(n) recursion-stack space\n";
        util::pause();
        return;
    }

    State s;
    s.peg.assign(3, {});
    for (int d = n; d >= 1; --d) s.peg[0].push_back(d);

    cout << "\n  Enter moves as two pegs, e.g.  A C   (or type 0 0 to give up).\n";
    while ((int)s.peg[2].size() != n) {
        draw(s);
        cout << "\n  Move from -> to > ";
        string a, b;
        if (!(cin >> a >> b)) { cout << "\n  Input ended.\n"; return; }
        if (a == "0") { cout << "\n  Gave up. Optimal was " << optimal << " moves.\n"; break; }
        int f = toupper(a[0]) - 'A';
        int t = toupper(b[0]) - 'A';
        tryMove(s, f, t);
    }

    if ((int)s.peg[2].size() == n) {
        draw(s);
        cout << "\n  *** SOLVED in " << s.moves << " moves! ***\n";
        if (s.moves == optimal) cout << "  Perfect play — you matched 2^n - 1. +50 points.\n";
        else cout << "  Optimal was " << optimal << ", so you used "
                  << (s.moves - optimal) << " extra move(s).\n";
    }
    cout << "\n  Complexity : Theta(2^n) moves — unavoidable, it is a lower bound too.\n";
    util::pause();
}

} // namespace hanoi


/* ===========================================================================
 *  SECTION 2 : MERGE SORT ARENA   —   Divide and Conquer
 * ---------------------------------------------------------------------------
 *  Recurrence : T(n) = 2*T(n/2) + Theta(n)
 *  Master Thm : a=2, b=2, f(n)=n, n^(log_b a)=n  -> Case 2 -> Theta(n log n)
 * =========================================================================== */

namespace mergesort {

struct Stats {
    long long comparisons = 0;
    long long merges      = 0;
    int       maxDepth    = 0;
};

void merge(vector<int>& a, int l, int m, int r, Stats& st, bool verbose, int depth) {
    vector<int> L(a.begin() + l, a.begin() + m + 1);
    vector<int> R(a.begin() + m + 1, a.begin() + r + 1);

    size_t i = 0, j = 0;
    int k = l;
    while (i < L.size() && j < R.size()) {
        ++st.comparisons;
        if (L[i] <= R[j]) a[k++] = L[i++];
        else              a[k++] = R[j++];
    }
    while (i < L.size()) a[k++] = L[i++];
    while (j < R.size()) a[k++] = R[j++];
    ++st.merges;

    if (verbose) {
        cout << "   " << string(depth * 2, ' ') << "merge[" << l << ".." << r << "] -> ";
        for (int x = l; x <= r; ++x) cout << a[x] << " ";
        cout << "\n";
    }
}

void sort(vector<int>& a, int l, int r, Stats& st, bool verbose, int depth = 0) {
    st.maxDepth = max(st.maxDepth, depth);
    if (l >= r) return;
    int m = l + (r - l) / 2;
    if (verbose)
        cout << "   " << string(depth * 2, ' ') << "divide[" << l << ".." << r
             << "] at " << m << "\n";
    sort(a, l, m, st, verbose, depth + 1);
    sort(a, m + 1, r, st, verbose, depth + 1);
    merge(a, l, m, r, st, verbose, depth);
}

/* The "game": predict how many comparisons merge sort will need. */
void play() {
    util::banner("MODULE 2  |  MERGE SORT ARENA  —  Divide & Conquer");

    int n = util::readInt("  Array size (4-16)? > ", 4, 16);
    cout << "  1) Random array   2) I will type it\n";
    int src = util::readInt("  Choose > ", 1, 2);

    vector<int> a(n);
    if (src == 1) {
        for (int& x : a) x = util::randInt(1, 99);
    } else {
        cout << "  Enter " << n << " integers:\n  > ";
        for (int& x : a) {
            if (!(cin >> x)) { cout << "  Input ended.\n"; return; }
        }
    }

    cout << "\n  Array : " << util::vecToStr(a) << "\n";

    double ideal = n * (log(n) / log(2.0));
    cout << "\n  Prediction round: roughly how many comparisons will the merges need?\n"
            "  (hint: n*log2(n) = " << fixed << setprecision(1) << ideal
         << ", the true answer is a bit lower)\n";
    int guess = util::readInt("  Your guess > ", 0, 100000);

    Stats st;
    vector<int> work = a;
    cout << "\n  --- recursion trace ---\n";
    sort(work, 0, n - 1, st, true);

    cout << "\n  Sorted: " << util::vecToStr(work) << "\n";
    cout << "\n  Comparisons : " << st.comparisons << "\n";
    cout << "  Merge calls : " << st.merges << "\n";
    cout << "  Max depth   : " << st.maxDepth << "   (ceil(log2 n) = "
         << (int)ceil(log(n) / log(2.0)) << ")\n";

    long long err = llabs((long long)guess - st.comparisons);
    if (err == 0)      cout << "\n  Spot on! +50 points.\n";
    else if (err <= 3) cout << "\n  Very close (off by " << err << "). +30 points.\n";
    else if (err <= 10)cout << "\n  In the ballpark (off by " << err << "). +10 points.\n";
    else               cout << "\n  Off by " << err << " — the log factor is sneaky.\n";

    cout << "\n  Recurrence : T(n) = 2T(n/2) + Theta(n)\n"
            "  Master Thm : a=2, b=2, f(n)=n ; n^(log_2 2) = n  -> Case 2\n"
            "  Result     : Theta(n log n) time, Theta(n) auxiliary space, stable\n";
    util::pause();
}

} // namespace mergesort


/* ===========================================================================
 *  SECTION 3 : COIN CHANGE CASINO   —   Greedy & its Limitations
 * ---------------------------------------------------------------------------
 *  Greedy  : take the largest coin that fits. O(n log n + amount/minCoin)
 *  Optimal : DP, O(n * amount)
 *  The teaching point: greedy is optimal only for "canonical" coin systems.
 * =========================================================================== */

namespace coinchange {

const int INF = 1e9;

/* Greedy: repeatedly take the largest coin <= remaining. May fail entirely. */
bool greedy(vector<int> coins, int amount, vector<int>& used, int& count) {
    std::sort(coins.rbegin(), coins.rend());
    used.clear();
    count = 0;
    int rem = amount;
    for (int c : coins) {
        while (rem >= c) { rem -= c; used.push_back(c); ++count; }
    }
    return rem == 0;
}

/* DP: exact minimum number of coins; reconstructs the actual multiset. */
bool dp(const vector<int>& coins, int amount, vector<int>& used, int& count) {
    vector<int> best(amount + 1, INF), pick(amount + 1, -1);
    best[0] = 0;
    for (int v = 1; v <= amount; ++v)
        for (int c : coins)
            if (c <= v && best[v - c] + 1 < best[v]) {
                best[v] = best[v - c] + 1;
                pick[v] = c;
            }

    if (best[amount] >= INF) return false;
    used.clear();
    int v = amount;
    while (v > 0) { used.push_back(pick[v]); v -= pick[v]; }
    count = best[amount];
    return true;
}

void play() {
    util::banner("MODULE 3  |  COIN CHANGE CASINO  —  Greedy & its Limitations");

    cout << "  Pick a coin system:\n"
            "   1) Indian rupee  { 1, 2, 5, 10, 20, 50 }   (canonical - greedy works)\n"
            "   2) Trap system   { 1, 3, 4 }               (greedy FAILS)\n"
            "   3) Trap system   { 1, 5, 6, 9 }            (greedy FAILS)\n"
            "   4) Custom\n";
    int choice = util::readInt("  Choose > ", 1, 4);

    vector<int> coins;
    if (choice == 1) coins = {1, 2, 5, 10, 20, 50};
    else if (choice == 2) coins = {1, 3, 4};
    else if (choice == 3) coins = {1, 5, 6, 9};
    else {
        int k = util::readInt("  How many denominations (1-8)? > ", 1, 8);
        cout << "  Enter them:\n  > ";
        for (int i = 0; i < k; ++i) {
            int c;
            if (!(cin >> c)) { cout << "  Input ended.\n"; return; }
            if (c > 0) coins.push_back(c);
        }
        if (coins.empty()) { cout << "  [!] No valid coins.\n"; return; }
    }

    cout << "\n  Coin system : " << util::vecToStr(coins) << "\n";
    int amount = util::readInt("  Amount to make (1-500) > ", 1, 500);

    cout << "\n  Your turn first — what is the minimum number of coins?\n";
    int guess = util::readInt("  Your guess > ", 0, 1000);

    vector<int> gUsed, dUsed;
    int gCount = 0, dCount = 0;
    bool gOk = greedy(coins, amount, gUsed, gCount);
    bool dOk = dp(coins, amount, dUsed, dCount);

    util::line();
    cout << "  GREEDY  : ";
    if (!gOk) cout << "FAILED — could not make exact change at all.\n";
    else cout << gCount << " coins  " << util::vecToStr(gUsed) << "\n";

    cout << "  DP      : ";
    if (!dOk) cout << "impossible with this coin system.\n";
    else cout << dCount << " coins  " << util::vecToStr(dUsed) << "\n";
    util::line();

    if (dOk && guess == dCount) cout << "\n  You matched the optimum! +50 points.\n";
    else if (dOk)               cout << "\n  Optimum is " << dCount << ".\n";

    if (dOk && gOk && gCount > dCount) {
        cout << "\n  >>> GREEDY LOST by " << (gCount - dCount) << " coin(s). <<<\n"
             << "      This is the whole lesson: the greedy choice property does not\n"
             << "      hold for non-canonical systems. Taking the biggest coin now\n"
             << "      can strand you with an awkward remainder later.\n";
    } else if (dOk && gOk) {
        cout << "\n  Greedy matched the optimum here — this system is canonical\n"
             << "  for this amount, so the greedy-choice property holds.\n";
    } else if (dOk && !gOk) {
        cout << "\n  >>> GREEDY produced no solution at all, while one exists. <<<\n";
    }

    cout << "\n  Greedy complexity : O(n log n + amount/min_coin)   -- no optimality proof\n"
            "  DP complexity     : O(n * amount) time, O(amount) space  -- always optimal\n"
            "  Recurrence        : C(v) = 1 + min over coins c<=v of C(v-c),  C(0)=0\n";
    util::pause();
}

} // namespace coinchange


/* ===========================================================================
 *  SECTION 4 : KNAPSACK HEIST   —   Dynamic Programming (0/1 Knapsack)
 * ---------------------------------------------------------------------------
 *  Recurrence : K(i,w) = max( K(i-1,w),  v_i + K(i-1, w-w_i) )
 *  Complexity : O(n*W) time, O(n*W) table (O(W) if rolled)  — pseudo-polynomial
 * =========================================================================== */

namespace knapsack {

struct Item {
    string name;
    int weight;
    int value;
};

/* Full table so we can both reconstruct and print it. */
int solve(const vector<Item>& it, int W, vector<int>& chosen,
          vector<vector<int>>& T) {
    int n = it.size();
    T.assign(n + 1, vector<int>(W + 1, 0));

    for (int i = 1; i <= n; ++i)
        for (int w = 0; w <= W; ++w) {
            T[i][w] = T[i - 1][w];                       // skip item i
            if (it[i - 1].weight <= w)                   // or take it
                T[i][w] = max(T[i][w],
                              it[i - 1].value + T[i - 1][w - it[i - 1].weight]);
        }

    chosen.clear();
    int w = W;
    for (int i = n; i >= 1; --i)
        if (T[i][w] != T[i - 1][w]) {
            chosen.push_back(i - 1);
            w -= it[i - 1].weight;
        }
    reverse(chosen.begin(), chosen.end());
    return T[n][W];
}

void printTable(const vector<vector<int>>& T, const vector<Item>& it) {
    if (T.empty() || T[0].size() > 16) {
        cout << "   (table suppressed — capacity too wide to print)\n";
        return;
    }
    cout << "\n   DP table  K(i,w) = best value using first i items, capacity w\n";
    cout << "        w:";
    for (size_t w = 0; w < T[0].size(); ++w) cout << setw(6) << w;
    cout << "\n";
    for (size_t i = 0; i < T.size(); ++i) {
        if (i == 0) cout << "   (none)";
        else cout << right << setw(9) << it[i - 1].name.substr(0, 8);
        cout << " :";
        for (size_t w = 0; w < T[i].size(); ++w) cout << setw(6) << T[i][w];
        cout << "\n";
    }
}

void play() {
    util::banner("MODULE 4  |  KNAPSACK HEIST  —  Dynamic Programming (0/1)");

    vector<Item> loot = {
        {"Laptop",   3, 2000}, {"Camera",   2, 1500}, {"Watch",    1,  900},
        {"Painting", 6, 4200}, {"Vase",     4, 2300}, {"Coins",    5, 3100},
        {"Ring",     1, 1100}, {"Statue",   7, 4000}
    };

    int n = util::readInt("  How many items in the vault (3-8)? > ", 3, 8);
    loot.resize(n);
    int W = util::readInt("  Your bag capacity (5-15 kg)? > ", 5, 15);

    cout << "\n   #  Item        Weight   Value   Value/kg\n";
    util::line();
    for (int i = 0; i < n; ++i)
        cout << "  " << setw(2) << (i + 1) << "  " << left << setw(11) << loot[i].name
             << right << setw(5) << loot[i].weight << setw(8) << loot[i].value
             << setw(10) << fixed << setprecision(1)
             << (double)loot[i].value / loot[i].weight << "\n";
    util::line();

    cout << "\n  Your heist: type item numbers separated by spaces, then 0.\n  > ";
    vector<int> picked;
    int totW = 0, totV = 0;
    while (true) {
        int x;
        if (!(cin >> x)) { cout << "  Input ended.\n"; return; }
        if (x == 0) break;
        if (x < 1 || x > n) { cout << "  [!] No item " << x << ". Ignored.\n"; continue; }
        if (find(picked.begin(), picked.end(), x - 1) != picked.end()) {
            cout << "  [!] Already taken — this is 0/1, not unbounded. Ignored.\n";
            continue;
        }
        picked.push_back(x - 1);
        totW += loot[x - 1].weight;
        totV += loot[x - 1].value;
    }

    bool overweight = totW > W;
    cout << "\n  Your haul : weight " << totW << "/" << W << " kg, value " << totV;
    if (overweight) cout << "   [!] BAG BURST — infeasible, value counts as 0";
    cout << "\n";
    if (overweight) totV = 0;

    /* Greedy-by-density, shown as a contrast — it is optimal for fractional
       knapsack but NOT for 0/1. */
    vector<int> order(n);
    for (int i = 0; i < n; ++i) order[i] = i;
    std::sort(order.begin(), order.end(), [&](int a, int b) {
        return (double)loot[a].value / loot[a].weight >
               (double)loot[b].value / loot[b].weight;
    });
    int gW = 0, gV = 0;
    vector<int> gPick;
    for (int i : order)
        if (gW + loot[i].weight <= W) { gW += loot[i].weight; gV += loot[i].value; gPick.push_back(i); }

    vector<int> best;
    vector<vector<int>> T;
    int opt = solve(loot, W, best, T);

    printTable(T, loot);

    cout << "\n  Greedy (by value/kg) : value " << gV << ", weight " << gW << "  -> ";
    for (int i : gPick) cout << loot[i].name << " ";
    cout << "\n";
    cout << "  DP OPTIMAL           : value " << opt << "  -> ";
    int ow = 0;
    for (int i : best) { cout << loot[i].name << " "; ow += loot[i].weight; }
    cout << " (weight " << ow << ")\n";

    util::line();
    if (totV == opt && !overweight)
        cout << "  You found the optimum! +100 points.\n";
    else
        cout << "  You left " << (opt - totV) << " in value on the table.\n";

    if (gV < opt)
        cout << "\n  Note: greedy-by-density got only " << gV << " vs optimal " << opt
             << ".\n  Density greedy is optimal for FRACTIONAL knapsack, never for 0/1,\n"
                "  because you cannot take a fraction to fill the leftover capacity.\n";
    else
        cout << "\n  Greedy happened to match the optimum here — luck, not a guarantee.\n";

    cout << "\n  Recurrence : K(i,w) = max( K(i-1,w), v_i + K(i-1,w-w_i) ),  K(0,w)=0\n"
            "  Complexity : O(n*W) time, O(n*W) space (O(W) rolled)\n"
            "  Note       : pseudo-polynomial — W is a VALUE, not an input length,\n"
            "               which is why 0/1 knapsack is still NP-hard.\n";
    util::pause();
}

} // namespace knapsack


/* ===========================================================================
 *  SECTION 5 : COMPLEXITY LAB   —   Recurrences & Asymptotic Analysis
 * =========================================================================== */

namespace complexitylab {

struct Row {
    string algo, recurrence, time, space, paradigm;
};

const vector<Row> table = {
    {"Tower of Hanoi", "T(n)=2T(n-1)+1",      "Theta(2^n)",     "Theta(n)",   "Recursion"},
    {"Merge Sort",     "T(n)=2T(n/2)+Th(n)",  "Theta(n log n)", "Theta(n)",   "Divide & Conquer"},
    {"Binary Search",  "T(n)=T(n/2)+Th(1)",   "Theta(log n)",   "Theta(1)",   "Divide & Conquer"},
    {"Coin (greedy)",  "iterative",           "O(n log n + k)", "Theta(1)",   "Greedy"},
    {"Coin (DP)",      "C(v)=1+min C(v-c)",   "O(n*amount)",    "O(amount)",  "Dynamic Prog."},
    {"0/1 Knapsack",   "K(i,w)=max(...)",     "O(n*W)",         "O(n*W)",     "Dynamic Prog."}
};

void masterTheorem() {
    cout << "\n  --- Master Theorem solver:  T(n) = a*T(n/b) + n^d ---\n";
    int a = util::readInt("  a (subproblems, 1-16)        > ", 1, 16);
    int b = util::readInt("  b (shrink factor, 2-16)      > ", 2, 16);
    int d = util::readInt("  d (exponent in f(n)=n^d, 0-4)> ", 0, 4);

    double logba = log((double)a) / log((double)b);
    cout << "\n  log_b(a) = log_" << b << "(" << a << ") = "
         << fixed << setprecision(3) << logba << ",   d = " << d << "\n";

    if (logba > d + 1e-9) {
        cout << "  log_b(a) > d  ->  CASE 1 : leaves dominate\n"
             << "  T(n) = Theta( n^" << setprecision(3) << logba << " )\n";
    } else if (fabs(logba - d) < 1e-9) {
        cout << "  log_b(a) = d  ->  CASE 2 : every level costs the same\n"
             << "  T(n) = Theta( n^" << d << " * log n )\n";
    } else {
        cout << "  log_b(a) < d  ->  CASE 3 : the root dominates\n"
             << "  T(n) = Theta( n^" << d << " )   (regularity condition assumed)\n";
    }
}

void growthTable() {
    cout << right;                     // summary() leaves `left` sticky
    cout << "\n  --- How the growth rates actually diverge ---\n";
    cout << "     n |   log n |       n |  n log n |      n^2 |         2^n\n";
    util::line();
    int ns[] = {4, 8, 16, 32, 64};
    for (int n : ns) {
        double lg = log((double)n) / log(2.0);
        cout << setw(6) << n << " | " << setw(7) << fixed << setprecision(1) << lg
             << " | " << setw(7) << n
             << " | " << setw(8) << setprecision(0) << n * lg
             << " | " << setw(8) << (long long)n * n << " | ";
        if (n <= 32) cout << setw(11) << (1LL << n);
        else cout << setw(11) << "1.8e19";
        cout << "\n";
    }
    cout << "\n  At n=64, Hanoi needs ~1.8e19 moves. Merge sort needs ~384\n"
            "  comparisons. That gap is the entire reason paradigms matter.\n";
}

void summary() {
    cout << "\n  --- Complexity summary for every module in this suite ---\n\n";
    cout << left << setw(16) << "ALGORITHM" << setw(22) << "RECURRENCE"
         << setw(17) << "TIME" << setw(12) << "SPACE" << "PARADIGM\n";
    util::line();
    for (const Row& r : table)
        cout << left << setw(16) << r.algo << setw(22) << r.recurrence
             << setw(17) << r.time << setw(12) << r.space << r.paradigm << "\n";
    util::line();
    cout << right;                     // restore default alignment
}

void play() {
    util::banner("MODULE 5  |  COMPLEXITY LAB  —  Recurrences & Asymptotics");
    while (true) {
        cout << "\n   1) Complexity summary table\n"
                "   2) Master Theorem solver\n"
                "   3) Growth-rate comparison\n"
                "   0) Back to main menu\n";
        int c = util::readInt("  Choose > ", 0, 3);
        if (c == 0) return;
        if (c == 1) summary();
        else if (c == 2) masterTheorem();
        else growthTable();
    }
}

} // namespace complexitylab


/* ===========================================================================
 *  MAIN MENU
 * =========================================================================== */

void title() {
    cout << "\n";
    util::line('*');
    cout << "            A L G O A R C A D E   —   Part 1\n"
            "      A Menu-Based Multi-Game Suite for Algorithm Paradigms\n";
    util::line('*');
}

int main() {
    ios::sync_with_stdio(false);
    title();

    while (true) {
        cout << "\n  MAIN MENU\n";
        util::line();
        cout << "   1. Tower of Hanoi        [ Recursion ]\n"
                "   2. Merge Sort Arena      [ Divide & Conquer ]\n"
                "   3. Coin Change Casino    [ Greedy & its Limitations ]\n"
                "   4. Knapsack Heist        [ Dynamic Programming ]\n"
                "   5. Complexity Lab        [ Recurrences & Asymptotics ]\n"
                "   0. Exit\n";
        util::line();

        int c = util::readInt("  Select a module > ", 0, 5);
        if (cin.eof()) { cout << "\n  Input stream closed. Bye.\n"; break; }

        switch (c) {
            case 1: hanoi::play();          break;
            case 2: mergesort::play();      break;
            case 3: coinchange::play();     break;
            case 4: knapsack::play();       break;
            case 5: complexitylab::play();  break;
            case 0:
                cout << "\n  Thanks for playing AlgoArcade.\n"
                        "  Part 2 adds N-Queens (backtracking) and MST (Kruskal/Prim).\n\n";
                return 0;
        }
    }
    return 0;
}