import time            
import heapq          
import math            
import itertools       
import random          
from collections import deque  
import matplotlib.pyplot as plt 


def pobierz_sasiadow(obecny, wiersze, kolumny, labirynt):
    kierunki = [(-1, 0), (1, 0), (0, -1), (0, 1)] 
    sasiedzi = []                                
    
    for dr, dc in kierunki:                       
        r, c = obecny[0] + dr, obecny[1] + dc    
        if 0 <= r < wiersze and 0 <= c < kolumny and labirynt[r][c] == 0:
            sasiedzi.append((r, c))             
    return sasiedzi                              

def generuj_losowy_labirynt(wiersze, kolumny, gestosc_przeszkod):
    while True:                             
        labirynt = [[1 if random.random() < gestosc_przeszkod else 0 for _ in range(kolumny)] for _ in range(wiersze)]
        start = (0, 0)                            
        cel = (wiersze - 1, kolumny - 1)         
        labirynt[start[0]][start[1]] = 0         
        labirynt[cel[0]][cel[1]] = 0              
        
        test = rozwiaz_labirynt_bfs_dfs(labirynt, start, cel, algorytm='BFS')
        if test['znaleziono']:                    
            return labirynt, start, cel          


def h1_manhattan(stan, cel, labirynt=None):
    return abs(stan[0] - cel[0]) + abs(stan[1] - cel[1])

def h2_euklidesowa(stan, cel, labirynt=None):
    return math.sqrt((stan[0] - cel[0])**2 + (stan[1] - cel[1])**2)

def hdod_ciasne_sciany(stan, cel, labirynt):
    manhattan = abs(stan[0] - cel[0]) + abs(stan[1] - cel[1])
    if stan == cel:                                          
        return 0                                             
        
    wiersze, kolumny = len(labirynt), len(labirynt[0])       
    liczba_scian = 0                                          
    
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:        
        r, c = stan[0] + dr, stan[1] + dc                    
        if not (0 <= r < wiersze and 0 <= c < kolumny) or labirynt[r][c] == 1:
            liczba_scian += 1                                
            
    if liczba_scian >= 3:
        kara = 5.0                                          
    elif liczba_scian == 2:
        kara = 0.5                                           
    else:
        kara = 0.0                                           
        
    return manhattan + kara                               


def rozwiaz_labirynt_befs(labirynt, start, cel, funkcja_h, debug=False):
    wiersze, kolumny = len(labirynt), len(labirynt[0]) 
    czas_start = time.perf_counter()                
    
    odwiedzone = set()                             
    rodzic = {start: None}                         
    licznik = itertools.count()                     
    struktura_otwartych = []                    
    heapq.heappush(struktura_otwartych, (funkcja_h(start, cel, labirynt), next(licznik), start))
    
    zbior_otwartych = {start}                       
    maks_rozmiar_otwartych = 1                    
    znaleziono = False                            
    stan_celu = None                               
    
    while struktura_otwartych:                    
        maks_rozmiar_otwartych = max(maks_rozmiar_otwartych, len(struktura_otwartych))
        
        wartosc_h, _, obecny = heapq.heappop(struktura_otwartych)
        zbior_otwartych.remove(obecny)              
        
        if debug:                               
            print(f"[DEBUG BeFS] Rozwijany stan: {obecny}, H: {wartosc_h:.3f}") 
        
        if obecny == cel:                         
            znaleziono = True                       
            stan_celu = obecny                      
            break                                  
            
        odwiedzone.add(obecny)                    
        
        for sasiad in pobierz_sasiadow(obecny, wiersze, kolumny, labirynt):
            if sasiad not in odwiedzone and sasiad not in zbior_otwartych:
                rodzic[sasiad] = obecny           
                heapq.heappush(struktura_otwartych, (funkcja_h(sasiad, cel, labirynt), next(licznik), sasiad))
                zbior_otwartych.add(sasiad)      

    czas_wykonania = time.perf_counter() - czas_start
    sciezka = []                                   
    if znaleziono:                               
        biezacy = stan_celu                         
        while biezacy is not None:                  
            sciezka.append(biezacy)               
            biezacy = rodzic[biezacy]               
        sciezka.reverse()                          
        
    return {                                    
        'znaleziono': znaleziono,
        'dlugosc_sciezki': max(0, len(sciezka) - 1), 
        'rozmiar_zamknietych': len(odwiedzone),     
        'rozmiar_otwartych_koniec': len(zbior_otwartych), 
        'maks_rozmiar_otwartych': maks_rozmiar_otwartych, 
        'czas_wykonania': czas_wykonania,         
        'sciezka': sciezka                         
    }

def rozwiaz_labirynt_bfs_dfs(labirynt, start, cel, algorytm='BFS'):
    wiersze, kolumny = len(labirynt), len(labirynt[0]) 
    czas_start = time.perf_counter()             
    
    odwiedzone = set()                              
    rodzic = {start: None}                          
    
    if algorytm == 'BFS':
        struktura_otwartych = deque([start])        
    else:
        struktura_otwartych = [start]              
        
    zbior_otwartych = {start}                      
    maks_rozmiar_otwartych = 1                     
    znaleziono = False                              
    stan_celu = None                               
    
    while struktura_otwartych:                      
        maks_rozmiar_otwartych = max(maks_rozmiar_otwartych, len(struktura_otwartych))
        
        if algorytm == 'BFS':
            obecny = struktura_otwartych.popleft()  
        else:
            obecny = struktura_otwartych.pop()     
            
        zbior_otwartych.remove(obecny)            
        
        if obecny == cel:                         
            znaleziono = True
            stan_celu = obecny
            break
            
        odwiedzone.add(obecny)                     
        
        for sasiad in pobierz_sasiadow(obecny, wiersze, kolumny, labirynt): 
            if sasiad not in odwiedzone and sasiad not in zbior_otwartych:
                rodzic[sasiad] = obecny            
                if algorytm == 'BFS':
                    struktura_otwartych.append(sasiad) 
                else:
                    struktura_otwartych.append(sasiad)
                zbior_otwartych.add(sasiad)       

    czas_wykonania = time.perf_counter() - czas_start 
    sciezka = []                                 
    if znaleziono:                                
        biezacy = stan_celu
        while biezacy is not None:
            sciezka.append(biezacy)
            biezacy = rodzic[biezacy]
        sciezka.reverse()
        
    return {                                     
        'znaleziono': znaleziono,
        'dlugosc_sciezki': max(0, len(sciezka) - 1),
        'rozmiar_zamknietych': len(odwiedzone),
        'rozmiar_otwartych_koniec': len(zbior_otwartych),
        'maks_rozmiar_otwartych': maks_rozmiar_otwartych,
        'czas_wykonania': czas_wykonania,
        'sciezka': sciezka
    }

class Puzzle:
    def __init__(self, size=3, board=None, shuffle_moves=100):
        self.size = size                         
        self.board = [row[:] for row in board] if board else self.create_board()
        if board is None and shuffle_moves > 0:    
            self.shuffle(moves=shuffle_moves)    

    def create_board(self):
        return [[(i*self.size + j + 1) % (self.size)**2 for j in range(self.size)] for i in range(self.size)]

    def find_zero(self):
        for i in range(self.size):
            for j in range(self.size):
                if self.board[i][j] == 0:
                    return i, j

    def shuffle(self, moves=100):
        odwrotny = {'u': 'd', 'd': 'u', 'l': 'r', 'r': 'l'} 
        ostatni = None                             
        for _ in range(moves):
            mozliwe = ['u', 'd', 'l', 'r']        
            if ostatni:
                mozliwe.remove(odwrotny[ostatni])  
            kierunek = random.choice(mozliwe)      
            if self.move(kierunek):               
                ostatni = kierunek                  

    def move(self, direction):
        moves = {
            'u': (1, 0),
            'd': (-1, 0),
            'l': (0, -1),
            'r': (0, 1),
        }
        di, dj = moves.get(direction, (0, 0))     
        xi, xj = self.find_zero()                  
        i = di + xi                                 
        j = dj + xj                               
        if 0 <= i < self.size and 0 <= j < self.size: 
            self.board[i][j], self.board[xi][xj] = self.board[xi][xj], self.board[i][j] 
            return True                            
        return False                                

    def get_neighbors(self):
        sasiedzi = []
        for kierunek in ['u', 'd', 'l', 'r']:
            kopia = Puzzle(size=self.size, board=self.board) 
            if kopia.move(kierunek):              
                sasiedzi.append(kopia)            
        return sasiedzi

    def is_solved(self, goal=None):
        goal = goal if goal else self.create_board()
        return self.board == goal

    def display(self):
        for row in self.board:
            print(" ".join([f'{n}' for n in row]))

    def heuristic(self, goal=None):
        goal = goal if goal else self.create_board()
        h = 0
        for i in range(self.size):
            for j in range(self.size):
                if self.board[i][j] != 0:
                    for gi in range(self.size):
                        for gj in range(self.size):
                            if self.board[i][j] == goal[gi][gj]:
                                h += abs(i - gi) + abs(j - gj) 
        return h

    def heuristic_misplaced(self, goal=None):
        goal = goal if goal else self.create_board()
        h = 0
        for i in range(self.size):
            for j in range(self.size):
                if self.board[i][j] != 0 and self.board[i][j] != goal[i][j]:
                    h += 1                         
        return h

    def __eq__(self, other):
        return isinstance(other, Puzzle) and self.board == other.board

    def __hash__(self):
       
        return hash(tuple(tuple(row) for row in self.board))


def rozwiaz_puzzle(start_puzzle, algorytm='BeFS', tryb_h='manhattan'):
    czas_start = time.perf_counter()               
    goal_board = start_puzzle.create_board()       
    
    def oblicz_h(stan):
        return stan.heuristic(goal_board) if tryb_h == 'manhattan' else stan.heuristic_misplaced(goal_board)

    odwiedzone = set()                             
    rodzic = {start_puzzle: None}                 
    zbior_otwartych = {start_puzzle}               
    maks_rozmiar_otwartych = 1                     
    licznik = itertools.count()                     
    
    if algorytm == 'BFS':
        struktura = deque([start_puzzle])          
    elif algorytm == 'DFS':
        struktura = [start_puzzle]                 
    elif algorytm == 'BeFS':
        struktura = []                            
        heapq.heappush(struktura, (oblicz_h(start_puzzle), next(licznik), start_puzzle))
        
    znaleziono = False                             
    obecny = None                                  
    
    while struktura:                                
        maks_rozmiar_otwartych = max(maks_rozmiar_otwartych, len(struktura))
        
        if algorytm == 'BFS':
            obecny = struktura.popleft()
        elif algorytm == 'DFS':
            obecny = struktura.pop()
        elif algorytm == 'BeFS':
            _, _, obecny = heapq.heappop(struktura)
            
        zbior_otwartych.remove(obecny)
        
        if obecny.is_solved(goal_board):           
            znaleziono = True
            break
            
        odwiedzone.add(obecny)                     
        
        for sasiad in obecny.get_neighbors():      
            if sasiad not in odwiedzone and sasiad not in zbior_otwartych:
                rodzic[sasiad] = obecny
                zbior_otwartych.add(sasiad)
                if algorytm == 'BeFS':
                    heapq.heappush(struktura, (oblicz_h(sasiad), next(licznik), sasiad))
                else:
                    struktura.append(sasiad)

    czas_wykonania = time.perf_counter() - czas_start 
    sciezka = []
    if znaleziono:                                  
        biezacy = obecny
        while biezacy is not None:
            sciezka.append(biezacy)
            biezacy = rodzic[biezacy]
            
    return {                                        
        'algorytm': algorytm,
        'znaleziono': znaleziono,
        'liczba_ruchow': max(0, len(sciezka) - 1),
        'rozmiar_zamknietych': len(odwiedzone),
        'maks_rozmiar_otwartych': maks_rozmiar_otwartych,
        'czas_wykonania': czas_wykonania
    }


def eksperyment_heurystyki():
    print("\n Rozpoczynam eksperyment 1: Analiza Heurystyk ")
    gestosci = [0.0, 0.1, 0.2, 0.3]                 
    h_funkcje = [
        ('Manhattan', h1_manhattan), 
        ('Euklides', h2_euklidesowa), 
        ('H_dod (Ciasne sciany)', hdod_ciasne_sciany)
    ]
    
    wyniki_czas = {nazwa: [] for nazwa, _ in h_funkcje}    
    wyniki_closed = {nazwa: [] for nazwa, _ in h_funkcje}  
    wyniki_dlugosc = {nazwa: [] for nazwa, _ in h_funkcje}
    wyniki_open = {nazwa: [] for nazwa, _ in h_funkcje}    
    
    for g in gestosci:
        labirynt, start, cel = generuj_losowy_labirynt(30, 30, g) 
        for nazwa, func in h_funkcje:
            res = rozwiaz_labirynt_befs(labirynt, start, cel, func) 
            wyniki_czas[nazwa].append(res['czas_wykonania'])
            wyniki_closed[nazwa].append(res['rozmiar_zamknietych'])
            wyniki_dlugosc[nazwa].append(res['dlugosc_sciezki'])
            wyniki_open[nazwa].append(res['maks_rozmiar_otwartych'])
            
    fig, axs = plt.subplots(2, 2, figsize=(15, 10))   
    fig.suptitle('Porównanie heurystyk w BeFS (Zależność od gęstości)') 
    axs = axs.flatten()                              
    
    for nazwa in wyniki_czas:
        axs[0].plot(gestosci, wyniki_czas[nazwa], marker='o', label=nazwa)    
        axs[1].plot(gestosci, wyniki_closed[nazwa], marker='o', label=nazwa)  
        axs[2].plot(gestosci, wyniki_dlugosc[nazwa], marker='o', label=nazwa) 
        axs[3].plot(gestosci, wyniki_open[nazwa], marker='o', label=nazwa)    
        
    axs[0].set_title('Czas wykonania [s]')
    axs[1].set_title('Liczba stanów w Closed')
    axs[2].set_title('Długość ścieżki')
    axs[3].set_title('Maksymalny rozmiar Open')
    
    for ax in axs:
        ax.set_xlabel('Gęstość przeszkód')
        ax.legend()
        ax.grid(True)
    plt.tight_layout()
    plt.show()                                     

def eksperyment_algorytmy():
    print("\n Rozpoczynam eksperyment 2: BeFS vs BFS vs DFS ")
    gestosci = [0.0, 0.1, 0.2, 0.3]
    algorytmy = ['BeFS (Manhattan)', 'BFS', 'DFS']
    
    wyniki_czas = {a: [] for a in algorytmy}
    wyniki_closed = {a: [] for a in algorytmy}
    wyniki_dlugosc = {a: [] for a in algorytmy}
    wyniki_open = {a: [] for a in algorytmy}
    
    for g in gestosci:
        labirynt, start, cel = generuj_losowy_labirynt(30, 30, g)
        
        res_befs = rozwiaz_labirynt_befs(labirynt, start, cel, h1_manhattan)
        wyniki_czas['BeFS (Manhattan)'].append(res_befs['czas_wykonania'])
        wyniki_closed['BeFS (Manhattan)'].append(res_befs['rozmiar_zamknietych'])
        wyniki_dlugosc['BeFS (Manhattan)'].append(res_befs['dlugosc_sciezki'])
        wyniki_open['BeFS (Manhattan)'].append(res_befs['maks_rozmiar_otwartych'])
        
        res_bfs = rozwiaz_labirynt_bfs_dfs(labirynt, start, cel, 'BFS')
        wyniki_czas['BFS'].append(res_bfs['czas_wykonania'])
        wyniki_closed['BFS'].append(res_bfs['rozmiar_zamknietych'])
        wyniki_dlugosc['BFS'].append(res_bfs['dlugosc_sciezki'])
        wyniki_open['BFS'].append(res_bfs['maks_rozmiar_otwartych'])
        
        res_dfs = rozwiaz_labirynt_bfs_dfs(labirynt, start, cel, 'DFS')
        wyniki_czas['DFS'].append(res_dfs['czas_wykonania'])
        wyniki_closed['DFS'].append(res_dfs['rozmiar_zamknietych'])
        wyniki_dlugosc['DFS'].append(res_dfs['dlugosc_sciezki'])
        wyniki_open['DFS'].append(res_dfs['maks_rozmiar_otwartych'])
        
    fig, axs = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('Porównanie BeFS vs BFS vs DFS (Labirynt)')
    axs = axs.flatten()
    
    for a in algorytmy:
        axs[0].plot(gestosci, wyniki_czas[a], marker='o', label=a)
        axs[1].plot(gestosci, wyniki_closed[a], marker='o', label=a)
        axs[2].plot(gestosci, wyniki_dlugosc[a], marker='o', label=a)
        axs[3].plot(gestosci, wyniki_open[a], marker='o', label=a)
        
    axs[0].set_title('Czas wykonania [s]')
    axs[1].set_title('Liczba stanów w Closed')
    axs[2].set_title('Długość ścieżki')
    axs[3].set_title('Maksymalny rozmiar Open')
    
    for ax in axs:
        ax.set_xlabel('Gęstość przeszkód')
        ax.legend()
        ax.grid(True)
    plt.tight_layout()
    plt.show()                                    

def eksperyment_puzzle():
    print("\n Rozpoczynam eksperyment 3: 8-Puzzle (Rosnąca trudność) ")
    trudnosci = [5, 10, 15, 20]
    algorytmy = ['BFS', 'DFS', 'BeFS (Zla Pozycja)', 'BeFS (Manhattan)']
    
    wyniki_czas = {a: [] for a in algorytmy}
    wyniki_closed = {a: [] for a in algorytmy}
    wyniki_dlugosc = {a: [] for a in algorytmy}
    wyniki_open = {a: [] for a in algorytmy}
    x_axis = {a: [] for a in algorytmy}
    
    for k in trudnosci:
        stan = Puzzle(size=3, shuffle_moves=k)
        print(f"\nStopień trudności: {k} losowych ruchów od celu")
        
        for algo in algorytmy:
            if algo == 'DFS':   # if algo == 'DFS' and k > 5:
                print(f"  {algo:20} -> Pominięto (DFS zająłby zbyt dużo czasu)")
                continue
                
            if algo == 'BFS': res = rozwiaz_puzzle(stan, 'BFS')
            elif algo == 'DFS': res = rozwiaz_puzzle(stan, 'DFS')
            elif algo == 'BeFS (Zla Pozycja)': res = rozwiaz_puzzle(stan, 'BeFS', tryb_h='misplaced')
            elif algo == 'BeFS (Manhattan)': res = rozwiaz_puzzle(stan, 'BeFS', tryb_h='manhattan')
            
            print(f"  {algo:20} -> Czas: {res['czas_wykonania']:.4f}s | Closed: {res['rozmiar_zamknietych']:5d} | Ścieżka: {res['liczba_ruchow']}")
            
            wyniki_czas[algo].append(res['czas_wykonania'])
            wyniki_closed[algo].append(res['rozmiar_zamknietych'])
            wyniki_dlugosc[algo].append(res['liczba_ruchow'])
            wyniki_open[algo].append(res['maks_rozmiar_otwartych'])
            x_axis[algo].append(k)

    fig, axs = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('Porównanie algorytmów dla 8-Puzzle (skala logarytmiczna)')
    axs = axs.flatten()
    
    for a in algorytmy:
        if not x_axis[a]: continue
        styl_linii = '-' if len(x_axis[a]) > 1 else ''
        
        axs[0].plot(x_axis[a], wyniki_czas[a], marker='o', linestyle=styl_linii, label=a)
        axs[1].plot(x_axis[a], wyniki_closed[a], marker='o', linestyle=styl_linii, label=a)
        axs[2].plot(x_axis[a], wyniki_dlugosc[a], marker='o', linestyle=styl_linii, label=a)
        axs[3].plot(x_axis[a], wyniki_open[a], marker='o', linestyle=styl_linii, label=a)
        
    axs[0].set_title('Czas wykonania [s]')
    axs[1].set_title('Liczba stanów w Closed')
    axs[2].set_title('Długość ścieżki')
    axs[3].set_title('Maksymalny rozmiar Open')
    
    for ax in axs:
        ax.set_yscale('log')
        ax.set_xlabel('Liczba ruchów generujących stan (k)')
        ax.set_xticks(trudnosci)
        ax.legend()
        ax.grid(True)
    plt.tight_layout()
    plt.show()                                

if __name__ == '__main__':
    print("DEMO 1: Wymagane statystyki końcowe, brak rozwiązania i flaga debug")
    labirynt_bez_wyjscia = [                       
        [0, 0, 1],
        [1, 1, 1],
        [0, 0, 0]
    ]
    res_brak = rozwiaz_labirynt_befs(labirynt_bez_wyjscia, (0,0), (2,2), h1_manhattan, debug=True)
    if not res_brak['znaleziono']:                
        print("Nie znaleziono rozwiązania! Cel jest nieosiągalny\n")
        
    eksperyment_heurystyki()                      
    eksperyment_algorytmy()                         
    eksperyment_puzzle()                           