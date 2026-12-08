"""Laboratorium 3: kółko i krzyżyk, Minimax oraz alfa-beta."""
import csv
from itertools import combinations, product
from pathlib import Path
from statistics import mean
from dataclasses import dataclass
from math import inf
from random import Random
from time import perf_counter

EMPTY = ' '
LINES = ((0,1,2), (3,4,5), (6,7,8), (0,3,6), (1,4,7), (2,5,8), (0,4,8), (2,4,6))
RELATED = tuple(tuple(tuple(j for j in line if j != i) for line in LINES if i in line) for i in range(9))
ORDER = (4,0,2,6,8,1,3,5,7)

def winner(board):
    for a,b,c in LINES:
        if board[a] != EMPTY and board[a] == board[b] == board[c]:
            return board[a]
    return None

def terminal_value(board):
    w = winner(board)
    e = board.count(EMPTY)
    if w == 'X': return 100 + e
    if w == 'O': return -(100 + e)
    if e == 0: return 0
    return None

def h1(board):
    return board.count('X') - board.count('O')

def h2(board):
    x = o = 0
    for a,b,c in LINES:
        line = (board[a], board[b], board[c])
        x += 'O' not in line
        o += 'X' not in line
    return x-o

def hdod(board):
    value = 0
    weights = (0, 1, 8, 24)
    for a,b,c in LINES:
        line = (board[a], board[b], board[c])
        x, o = line.count('X'), line.count('O')
        if o == 0: value += weights[x]
        if x == 0: value -= weights[o]
    value += 3 * ((board[4] == 'X') - (board[4] == 'O'))
    for i in (0,2,6,8):
        value += (board[i] == 'X') - (board[i] == 'O')
    return value

HEURISTICS = {'H1': h1, 'H2': h2, 'Hdod': hdod}

@dataclass(frozen=True)
class Strategy:
    name: str
    pruning: bool = True
    depth: int | None = None
    heuristic: str = 'H2'

@dataclass
class Stats:
    nodes: int = 0
    cutoffs: int = 0
    seconds: float = 0.0

FULL = Strategy('Minimax', False)
AB = Strategy('Alfa-beta')

def minimax(board, depth, alpha, beta, maximizing, pruning, heuristic,
            stats, free, last=None, order=ORDER):
    stats.nodes += 1
    if last is None:
        w = winner(board)
    else:
        w = None
        mark = board[last]
        for a,b in RELATED[last]:
            if board[a] == mark == board[b]:
                w = mark
                break
    if w == 'X': return 100 + free, None
    if w == 'O': return -(100 + free), None
    if free == 0: return 0, None
    if depth == 0: return heuristic(board), None

    best = -inf if maximizing else inf
    best_move = None
    mark = 'X' if maximizing else 'O'
    for move in order:
        if board[move] != EMPTY:
            continue
        board[move] = mark
        score, _ = minimax(board, depth-1, alpha, beta, not maximizing,
                           pruning, heuristic, stats, free-1, move)
        board[move] = EMPTY 
        if maximizing:
            if score > best:
                best, best_move = score, move
            if pruning: alpha = max(alpha, best)
        else:
            if score < best:
                best, best_move = score, move
            if pruning: beta = min(beta, best)
        if pruning and beta <= alpha:
            stats.cutoffs += 1
            break
    return best, best_move

def choose_move(board, player, strategy, rng=None):
    if terminal_value(board) is not None:
        raise ValueError('Gra już się zakończyła.')
    free = board.count(EMPTY)
    depth = free if strategy.depth is None else min(free, strategy.depth)
    if depth < 1: raise ValueError('Głębokość musi wynosić co najmniej 1.')
    order = list(ORDER)
    if rng is not None: rng.shuffle(order)
    stats = Stats()
    start = perf_counter()
    score, move = minimax(board, depth, -inf, inf, player == 'X',
                          strategy.pruning, HEURISTICS[strategy.heuristic],
                          stats, free, order=order)
    stats.seconds = perf_counter() - start
    return move, score, stats

def show(board):
    cells = [str(i+1) if c == EMPTY else c for i,c in enumerate(board)]
    for i in (0,3,6):
        print(' | '.join(cells[i:i+3]))
        if i != 6: print('--+---+--')

def ask(prompt, choices):
    while True:
        value = input(prompt).strip().lower()
        if value in choices: return value
        print('Niepoprawna opcja. Spróbuj ponownie.')

def select_strategy():
    option = ask('1 - Minimax, 2 - alfa-beta, 3 - alfa-beta z limitem: ', ('1','2','3'))
    if option == '1': return FULL
    if option == '2': return AB
    depth = int(ask('Głębokość (1–9): ', tuple(str(i) for i in range(1,10))))
    h = ask('1 - H1, 2 - H2, 3 - Hdod: ', ('1','2','3'))
    return Strategy('Alfa-beta z limitem', True, depth, ('H1','H2','Hdod')[int(h)-1])

def play():
    print('KÓŁKO I KRZYŻYK — MINIMAX')
    mode = ask('1 - człowiek kontra AI, 2 - AI kontra AI: ', ('1','2'))
    human = ask('Twój symbol (X zaczyna; x/o): ', ('x','o')).upper() if mode == '1' else None
    strategies = {}
    for player in ('X','O'):
        if player != human:
            print('Strategia gracza', player)
            strategies[player] = select_strategy()
    board = [EMPTY]*9
    player = 'X'
    while terminal_value(board) is None:
        show(board)
        print('Ruch:', player)
        if player == human:
            choices = tuple(str(i+1) for i in range(9) if board[i] == EMPTY)
            move = int(ask('Wybierz wolne pole: ', choices))-1
        else:
            move, score, stats = choose_move(board, player, strategies[player])
            print(f'AI: pole {move+1}, ocena {score}, stany {stats.nodes}, '
                  f'przycięcia {stats.cutoffs}, czas {stats.seconds:.6f} s')
        board[move] = player
        player = 'O' if player == 'X' else 'X'
    show(board)
    print('Wygrywa ' + winner(board) if winner(board) else 'Remis!')

OUT = Path(__file__).resolve().parent / 'wyniki'

def match(a, b, games=100, seed=2026):
    rng = Random(seed)
    rows = []
    for game in range(games):
        a_symbol = 'X' if game < games//2 else 'O'
        board = [EMPTY]*9
        player = 'X'
        totals = {'A': [0,0.0,0], 'B': [0,0.0,0]}
        first_nodes = first_time = None
        while terminal_value(board) is None:
            side = 'A' if player == a_symbol else 'B'
            move, score, stats = choose_move(board, player, a if side == 'A' else b, rng)
            if first_nodes is None:
                first_nodes, first_time = stats.nodes, stats.seconds
            totals[side][0] += stats.nodes
            totals[side][1] += stats.seconds
            totals[side][2] += stats.cutoffs
            board[move] = player
            player = 'O' if player == 'X' else 'X'
        w = winner(board)
        rows.append(dict(partia=game+1, zaczyna='A' if a_symbol=='X' else 'B',
                         zwyciezca='remis' if w is None else ('A' if w==a_symbol else 'B'),
                         symbol_wygrany=w or '-', stany_A=totals['A'][0], stany_B=totals['B'][0],
                         czas_A=totals['A'][1], czas_B=totals['B'][1],
                         przyciecia_A=totals['A'][2], przyciecia_B=totals['B'][2],
                         pierwszy_ruch_stany=first_nodes, pierwszy_ruch_czas=first_time))
    return rows

def summary(rows):
    result = {k:sum(r['zwyciezca']==v for r in rows) for k,v in [('wygrane_A','A'),('remisy','remis'),('wygrane_B','B')]}
    result.update({k:mean(r[k] for r in rows) for k in ('stany_A','stany_B','czas_A','czas_B','przyciecia_A','przyciecia_B')})
    result['wygrane_zaczynajacego'] = sum(r['zwyciezca']==r['zaczyna'] for r in rows)
    result['wygrane_drugiego'] = sum(r['zwyciezca'] not in (r['zaczyna'],'remis') for r in rows)
    return result

def save_csv(path, rows):
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=';')
        writer.writeheader()
        writer.writerows(rows)

def run():
    OUT.mkdir(exist_ok=True)
    all_rows, summaries = [], []
    def run_pair(kind, a,b,depth='', h_a='', h_b=''):
        rows = match(a,b)
        meta = dict(typ=kind, strategia_A=a.name, strategia_B=b.name, glebokosc=depth, heurystyka_A=h_a, heurystyka_B=h_b)
        all_rows.extend(dict(meta, **r) for r in rows)
        s = dict(meta, **summary(rows)); summaries.append(s)
        print(f'{kind}: {a.name} / {b.name}, d={depth} -> {s["wygrane_A"]}/{s["remisy"]}/{s["wygrane_B"]}', flush=True)
    run_pair('pelne', FULL, AB)
    assert summaries[0]['remisy'] == 100
    for h in HEURISTICS:
        for d in range(1,10):
            run_pair('limit', Strategy(h, True,d,h), AB,d,h)
    for a,b in combinations(HEURISTICS,2):
        for d in range(1,10):
            run_pair('heurystyki',Strategy(a,True,d,a),Strategy(b,True,d,b),d,a,b)
    save_csv(OUT/'partie.csv',all_rows)
    save_csv(OUT/'podsumowanie.csv',summaries)
    make_plots(summaries)

def make_plots(summaries):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    s = summaries[0]
    for field, ylabel, name in [('stany','Średnia liczba stanów na partię','01_stany'),('czas','Średni czas obliczeń na partię [s]','02_czas')]:
        fig, ax = plt.subplots(figsize=(7,4.5))
        bars = ax.bar(['Minimax','Alfa-beta'],[s[field+'_A'],s[field+'_B']])
        ax.bar_label(bars,fmt='%.3g',padding=3); ax.set_ylabel(ylabel); ax.set_title('Pełne przeszukiwanie — 100 partii'); ax.set_ylim(0,max(s[field+'_A'],s[field+'_B'])*1.15)
        fig.tight_layout(); fig.savefig(OUT/(name+'.png'),dpi=160); plt.close(fig)
    for h in HEURISTICS:
        data = [s for s in summaries if s['typ']=='limit' and s['heurystyka_A']==h]
        plot_outcomes(data, f'{h} z limitem vs pełna alfa-beta',f'03_limit_{h}')
    for a,b in combinations(HEURISTICS,2):
        data = [s for s in summaries if s['typ']=='heurystyki' and s['heurystyka_A']==a and s['heurystyka_B']==b]
        plot_outcomes(data, f'{a} vs {b} — jednakowa głębokość',f'04_{a}_vs_{b}')
    for field, ylabel in [('stany','Średnia liczba stanów na partię'),('czas','Średni czas obliczeń na partię [s]')]:
        fig, ax = plt.subplots(figsize=(8,4.5))
        for h in HEURISTICS:
            data = [s for s in summaries if s['typ']=='limit' and s['heurystyka_A']==h]
            ax.plot([s['glebokosc'] for s in data],[s[field+'_A'] for s in data],marker='o',label=h)
        ax.axhline(summaries[0][field+'_B'],linestyle='--',label='Pełna alfa-beta (odniesienie)')
        ax.set_yscale('log'); ax.set_xticks(range(1,10)); ax.set_xlabel('Limit głębokości'); ax.set_ylabel(ylabel+' (skala log)'); ax.legend(); ax.grid(alpha=.25)
        fig.tight_layout(); fig.savefig(OUT/f'05_limit_{field}.png',dpi=160); plt.close(fig)

def plot_outcomes(data,title,name):
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(8,4.5))
    d=[s['glebokosc'] for s in data]; w=[s['wygrane_A'] for s in data]; r=[s['remisy'] for s in data]; l=[s['wygrane_B'] for s in data]
    ax.bar(d,w,label='Wygrane A'); ax.bar(d,r,bottom=w,label='Remisy'); ax.bar(d,l,bottom=[x+y for x,y in zip(w,r)],label='Wygrane B')
    ax.set_xticks(d); ax.set_ylim(0,100); ax.set_xlabel('Limit głębokości'); ax.set_ylabel('Liczba partii'); ax.set_title(title); ax.legend(loc='upper center',bbox_to_anchor=(.5,-.15),ncol=3)
    fig.tight_layout(); fig.savefig(OUT/(name+'.png'),dpi=160); plt.close(fig)

def test():
    board = [EMPTY]*9
    for strategy in (FULL, AB):
        _, score, stats = choose_move(board, 'X', strategy)
        assert score == 0 and board == [EMPTY]*9
        assert stats.nodes == (7865 if strategy.pruning else 549946)
        print(f'{strategy.name}: {stats.nodes} stanów, ocena {score}')
    for board, player in [(list('XX OO    '), 'X'), (list('OO XX X  '), 'O')]:
        for strategy in (FULL, AB, Strategy('limit', True, 1, 'H1')):
            assert choose_move(board, player, strategy)[0] == 2
    for board in product(' XO', repeat=9):
        if terminal_value(board) is None:
            assert all(abs(h(board)) < 100 for h in HEURISTICS.values())
    print('Testy zakończone poprawnie.')

if __name__ == '__main__':
    option = ask('1 - Gra, 2 - Eksperymenty, 3 - Testy: ', ('1','2','3'))
    if option == '1': play()
    elif option == '2': run()
    else: test()
