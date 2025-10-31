# Řešení úlohy pro NAIL062

Toto je řešení domácí úlohy pro předmět Výroková a predikátová logika (NAIL062). Program zakóduje, vyřeší a dekóduje
problém **izomorfismu grafů** pomocí redukce na SAT.
Použitý SAT solver je [Glucose](https://www.labri.fr/perso/lsimon/research/glucose/),
konkrétně [Glucose 4.2.1](https://github.com/audemard/glucose/releases/tag/4.2.1).

Toto řešení obsahuje zkompilovaný UNIX binární soubor Glucose solveru (`glucose-syrup`).

# Dokumentace

## Popis problému

Dva grafy $G_1 = (V_1, E_1)$ a $G_2 = (V_2, E_2)$ jsou **izomorfní**, pokud existuje bijekce $f \colon V_1 \to V_2$
taková, že:

$$\forall x, y \in V_1: \{x, y\} \in E_1 \Leftrightarrow \{f(x), f(y)\} \in E_2$$

Jinými slovy, existuje vzájemně jednoznačné mapování mezi vrcholy obou grafů, které zachovává hrany.
Problém izomorfismu grafů je rozhodovací problém, který se ptá, zda jsou dva zadané grafy izomorfní.

Tento program pomocí SAT solveru určí, zda jsou dva na vstupu zadané grafy izomorfní, a pokud jsou, najde
příslušnou bijekci. Řešení je možno i vizualizovat pomocí nepovinné závislosti `matplotlib`.

### Formát vstupu

Instance problému je textový soubor obsahující dva grafy v následujícím formátu:

```
n1
m1
u1 v1
u2 v2
...
um1 vm1
n2
m2
u1 v1
u2 v2
...
um2 vm2
```

Kde:

- `n1` je počet vrcholů prvního grafu (očíslované 0 až n1-1)
- `m1` je počet hran prvního grafu
- Následuje `m1` řádků se dvojicemi vrcholů reprezentujících hrany
- `n2` je počet vrcholů druhého grafu
- `m2` je počet hran druhého grafu
- Následuje `m2` řádků se dvojicemi vrcholů reprezentujících hrany

Příklad (trojúhelníky):

```
3
3
0 1
1 2
2 0
3
3
0 1
1 2
2 0
```

## Kódování do CNF

Kódování funguje pro libovolné velikosti grafů. Pokud $|V_1| \neq |V_2|$, formule bude přirozeně nesplnitelná díky
podmínkám bijekce (nelze vytvořit bijekci mezi množinami různých velikostí). SAT solver tuto nesplnitelnost zjistí
automaticky bez nutnosti speciálního ošetření.

### Proměnné

Pro zakódování problému izomorfismu grafů do SAT používám proměnné $f(u, v)$ pro každý vrchol $u$ prvního grafu a každý
vrchol $v$ druhého grafu. Proměnná $f(u, v)$ je pravdivá, právě když vrchol $u$ z prvního grafu se mapuje na vrchol $v$
z druhého grafu.

#### Identifikace proměnných v DIMACS

V DIMACS formátu CNF jsou proměnné reprezentovány kladnými celými čísly. Formát vyžaduje:

- Hlavičku: `p cnf <počet_proměnných> <počet_klauzulí>`
- Každou klauzuli jako řádek: kladná čísla pro literály, záporná pro negace, ukončeno 0
- Příklad: `-1 -2 0` znamená $\neg f(0,0) \vee \neg f(0,1)$

Mapuji proměnnou $f(u, v)$ na jedinečný identifikátor proměnné:

$$\text{id}(f(u, v)) = u \cdot n_2 + v + 1$$

kde $n_2 = |V_2|$ je počet vrcholů druhého grafu. Přičítám $1$, protože DIMACS čísla proměnných začínají od $1$.

**Příklad:** Pro $n = 3$:

- $f(0,0) = 1$, $f(0,1) = 2$, $f(0,2) = 3$
- $f(1,0) = 4$, $f(1,1) = 5$, $f(1,2) = 6$
- $f(2,0) = 7$, $f(2,1) = 8$, $f(2,2) = 9$

### Formule v CNF

Musím zajistit, že mapování $f$ je bijekce a zachovává hrany. To vyjádřím následujícími formulemi, které přímo
odpovídají definici izomorfismu:

#### (a) Každý vrchol z grafu 1 se mapuje na právě jeden vrchol z grafu 2

Pro každý vrchol $u \in V_1$:

- **Alespoň jeden**: $\bigvee_{v \in V_2} f(u, v)$
- **Nejvýše jeden**: $\bigwedge_{v_1, v_2 \in V_2, v_1 < v_2} (\neg f(u, v_1) \vee \neg f(u, v_2))$

**Převod do CNF:** První podmínka je již jedna klauzule. Druhá vytváří binární klauzule pro každou dvojici vrcholů.

**Příklad DIMACS** pro $u=0$, $n=3$:

```
1 2 3 0          // alespoň jeden: f(0,0) ∨ f(0,1) ∨ f(0,2)
-1 -2 0          // nejvýše jeden: ¬f(0,0) ∨ ¬f(0,1)
-1 -3 0          // ¬f(0,0) ∨ ¬f(0,2)
-2 -3 0          // ¬f(0,1) ∨ ¬f(0,2)
```

#### (b) Každý vrchol z grafu 2 je obrazem právě jednoho vrcholu z grafu 1

Pro každý vrchol $v \in V_2$:

- **Alespoň jeden**: $\bigvee_{u \in V_1} f(u, v)$
- **Nejvýše jeden**: $\bigwedge_{u_1, u_2 \in V_1, u_1 < u_2} (\neg f(u_1, v) \vee \neg f(u_2, v))$

Společně s podmínkou (a) toto zajišťuje, že $f$ je bijekce. Pokud $|V_1| \neq |V_2|$, tyto podmínky budou nesplnitelné.

**Příklad DIMACS** pro $v=0$, $n_1 = n_2 = 3$:

```
1 4 7 0          // alespoň jeden: f(0,0) ∨ f(1,0) ∨ f(2,0)
-1 -4 0          // nejvýše jeden: ¬f(0,0) ∨ ¬f(1,0)
-1 -7 0          // ¬f(0,0) ∨ ¬f(2,0)
-4 -7 0          // ¬f(1,0) ∨ ¬f(2,0)
```

#### \(c\) Mapování zachovává hrany z grafu 1

Pro každou hranu $\{u, w\} \in E_1$ musí existovat odpovídající hrana v $E_2$. To znamená, že pokud $f(u, v)$
a $f(w, x)$ jsou oba pravdivé, pak $\{v, x\}$ musí být hrana v $E_2$.

Ekvivalentně obměněnou implikací: Pro každou hranu $\{u, w\} \in E_1$ a každou dvojici vrcholů $v, x \in V_2$ takovou,
že $\{v, x\} \notin E_2$:

$$\neg f(u, v) \vee \neg f(w, x)$$

To zaručuje, že vrcholy spojené hranou v grafu 1 se mapují na vrcholy spojené hranou v grafu 2.

**Příklad DIMACS** pro hranu $(0,1) \in E_1$ a dvojici $(v=1, x=2)$ kde $(1,2) \notin E_2$:

```
-2 -6 0          // ¬f(0,1) ∨ ¬f(1,2)
```

#### (d) Mapování zachovává hrany z grafu 2

Podobně jako \(c\) pro každou hranu $\{v, x\} \in E_2$ a každou dvojici vrcholů $u, w \in V_1$ takovou,
že $\{u, w\} \notin E_1$:

$$\neg f(u, v) \vee \neg f(w, x)$$

Společně s podmínkou \(c\) toto zajišťuje obousměrnou
ekvivalenci: $\{u, w\} \in E_1 \Leftrightarrow \{f(u), f(w)\} \in E_2$.

### Ekvivalence s definicí izomorfismu

Splnitelnost formulí přímo odpovídá definici
izomorfismu $\exists f: \forall x, y \in V_1: \{x, y\} \in E_1 \Leftrightarrow \{f(x), f(y)\} \in E_2$:

- **Formule (a) + (b)** zajišťují, že $f$ je bijekce (vzájemně jednoznačné zobrazení)
- **Formule \(c\)** zajišťuje implikaci $\{x, y\} \in E_1 \Rightarrow \{f(x), f(y)\} \in E_2$
- **Formule (d)** zajišťuje implikaci $\{f(x), f(y)\} \in E_2 \Rightarrow \{x, y\} \in E_1$

### Složitost kódování

Nechť $n_1 = |V_1|$, $n_2 = |V_2|$, $m_1 = |E_1|$ a $m_2 = |E_2|$.

**Počet proměnných**: $n_1 \times n_2$

**Počet klauzulí**:

- (a) Každý vrchol z $V_1$ mapuje na právě jeden vrchol z $V_2$:
    - Alespoň jeden: $n_1$ klauzulí
    - Nejvýše jeden: $n_1 \times \binom{n_2}{2}$ binárních klauzulí
- (b) Každý vrchol z $V_2$ je obrazem právě jednoho vrcholu z $V_1$:
    - Alespoň jeden: $n_2$ klauzulí
    - Nejvýše jeden: $n_2 \times \binom{n_1}{2}$ binárních klauzulí
- \(c\) Zachování hran z $E_1$: $\mathcal{O}(m_1 \cdot n_2^2)$ klauzulí
- (d) Zachování hran z $E_2$: $\mathcal{O}(m_2 \cdot n_1^2)$ klauzulí

Celkový počet
klauzulí: $\mathcal{O}(n_1 + n_2 + n_1 n_2^2 + n_2 n_1^2 + m_1 n_2^2 + m_2 n_1^2) = \mathcal{O}(n_1 n_2 (n_1 + n_2) + m_1 n_2^2 + m_2 n_1^2)$

Pro $n_1 = n_2 = n$ a $m_1 = m_2 = m$: $\mathcal{O}(n^3 + m n^2)$

## Uživatelská dokumentace

### Instalace

Předpoklady:

- Python 3.6 nebo novější
- Zkompilovaný SAT solver (Glucose)

Volitelné závislosti:

```bash
# Pro vizualizaci grafů
pip install matplotlib

# Pro generování instancí a benchmarking
pip install networkx
```

### Základní použití

```bash
python3 graph_iso.py -i <vstupní_soubor> [volby]
```

### Parametry příkazové řádky

- `-h`, `--help`: Zobrazí nápovědu a ukončí program
- `-i INPUT`, `--input INPUT`: **Povinný**. Cesta k souboru s instancí problému
- `-o OUTPUT`, `--output OUTPUT`: Výstupní soubor pro DIMACS formát (CNF formule). Výchozí: `formula.cnf`
- `-s SOLVER`, `--solver SOLVER`: SAT solver, který má být použit. Výchozí: `glucose-syrup`
- `-v {0,1}`, `--verb {0,1}`: Úroveň verbosity SAT solveru. Výchozí: 1
- `--visualize`: Zobrazí vizualizaci grafů pomocí matplotlib (vyžaduje nainstalovaný matplotlib)

### Příklady použití

```bash
# Základní použití
python3 graph_iso.py -i instances/triangle-iso.in

# S uložením CNF formule
python3 graph_iso.py -i instances/k5-iso.in -o output.cnf

# S vizualizací
python3 graph_iso.py -i instances/square-iso.in --visualize

# Tichý režim
python3 graph_iso.py -i instances/peterson-iso.in -v 0
```

### Formát výstupu

Program vypíše:

1. Výstup SAT solveru (statistiky, čas běhu)
2. Výsledek: zda jsou grafy izomorfní
3. Pokud jsou izomorfní: konkrétní mapování vrcholů
4. Verifikaci správnosti mapování

Příklad výstupu pro izomorfní grafy:

```
##################################################################
###########[ Graph Isomorphism Result ]###########################
##################################################################

The graphs ARE isomorphic!

Isomorphism mapping (Graph1 vertex -> Graph2 vertex):
0 -> 0
1 -> 1
2 -> 2

Verification:
All edges preserved correctly!
```


### Generování instancí

Pro generování náhodných instancí použijte skript `generate_graph.py`:

**Parametry:**

- `n`: Počet vrcholů v grafech (povinný)
- `--isomorphic`: Vygeneruje izomorfní grafy náhodnou permutací (SAT instance)
- `--regular`: Vygeneruje k-regulární grafy s různými stupni (obvykle UNSAT)
- `--random`: Vygeneruje náhodné grafy se stejným počtem hran (obvykle UNSAT)
- `--seed`: Náhodné seed pro reprodukovatelnost (volitelné)

**Příklady:**

```bash
# Vygenerovat izomorfní grafy s 10 vrcholy
./generate_graph.py 10 --isomorphic --seed 42 > instance.in

# Vygenerovat k-regulární neizomorfní grafy s 15 vrcholy
./generate_graph.py 15 --regular --seed 100 > instance_unsat.in

# Vygenerovat náhodné grafy se stejným počtem hran (20 vrcholů)
./generate_graph.py 20 --random > instance_random.in
```

### Benchmark

Pro systematické měření výkonu na různých velikostech grafů použijte skript `benchmark.py`:

**Parametry:**

- `--min-n`: Minimální počet vrcholů (výchozí: 3)
- `--max-n`: Maximální počet vrcholů (výchozí: 20)
- `--step`: Krok mezi velikostmi (výchozí: 1)
- `--seed`: Náhodné seed pro reprodukovatelnost (volitelné)
- `--solver`: Cesta k SAT solveru (výchozí: glucose-syrup)
- `--timeout`: Timeout pro jednu instanci v sekundách (výchozí: 300)
- `--output-plot`: Výstupní soubor pro graf (výchozí: benchmark_results.png)
- `--output-json`: Výstupní soubor pro JSON výsledky (výchozí: benchmark_results.json)

**Testované kategorie:**

Pro každou velikost n generuje tři instance:

1. **Isomorphic (SAT)**: Izomorfní náhodné grafy
2. **Regular (UNSAT)**: K-regulární grafy s různými stupni
3. **Random (UNSAT)**: Náhodné grafy se stejným počtem hran

**Příklady:**

```bash
# Základní benchmark od 4 do 60 vrcholů s krokem 4
./benchmark.py --min-n 4 --max-n 60 --step 4 --seed 42

# Rychlý test malých grafů
./benchmark.py --min-n 5 --max-n 20 --step 5

# Delší timeout pro větší grafy
./benchmark.py --min-n 40 --max-n 80 --step 4 --timeout 600
```

**Výstup:**

- Průběžný výpis testování s real-time výsledky
- Tabulky s časy pro všechny tři kategorie
- JSON soubor s kompletními daty (`benchmark_results.json`)
- PNG graf výsledků (`benchmark_results.png`, pokud je matplotlib nainstalována)

## Popis přiložených instancí

V adresáři `instances/` se nachází následující testovací instance:

**Malé, analyzovatelné splnitelné instance:**

- `triangle-iso.in` - Dva identické trojúhelníky ($K_3$): $|V_1| = |V_2| = 3$, $|E_1| = |E_2| = 3$
- `square-iso.in` - Dva izomorfní čtyřcykly ($C_4$) s různým popisem hran: $|V_1| = |V_2| = 4$, $|E_1| = |E_2| = 4$
- `k5-iso.in` - Dva identické kompletní grafy ($K_5$): $|V_1| = |V_2| = 5$, $|E_1| = |E_2| = 10$

**Malé nesplnitelné instance:**

- `empty-vs-incomplete-unsat.in` - Prázdný graf vs. trojúhelník: $|V_1| = |V_2| = 3$, $|E_1| = 0$, $|E_2| = 3$ (různý
počet hran, UNSAT díky podmínce zachování hran)
- `triangle-vs-path-unsat.in` - Trojúhelník ($K_3$) vs. cesta ($P_3$): $|V_1| = |V_2| = 3$, $|E_1| = 3$, $|E_2| = 2$ (
různý počet hran, UNSAT díky podmínce zachování hran)
- `diff-sizes-unsat.in` - Trojúhelník vs. čtyřcyklus: $|V_1| = 3$, $|V_2| = 4$ (různý počet vrcholů, UNSAT díky
podmínkám
bijekce)

**Střední instance:**

- `cube-iso.in` - Dva izomorfní grafy krychle ($Q_3$): $|V_1| = |V_2| = 8$, $|E_1| = |E_2| = 12$
- `peterson-iso.in` - Dva izomorfní Petersenovy grafy: $|V_1| = |V_2| = 10$, $|E_1| = |E_2| = 15$

**Těžké instance (>10s):**

- `hard-iso-56.in` - Dva izomorfní náhodné grafy: $|V_1| = |V_2| = 56$ (SAT, ~15.7s)
- `hard-unsat-48.in` - Dva k-regulární neizomorfní grafy: $|V_1| = |V_2| = 48$ (UNSAT, ~16.8s)

## Experimenty

Experimenty byly spuštěny na AMD Ryzen 7 PRO 8840U s 16 CPU a 30 GB RAM na Linux 6.12.56-1-lts. Čas byl
měřen pomocí `time.perf_counter()`.

Pro systematické měření výkonu byl použit skript `benchmark.py` s následujícími parametry:

```bash
./benchmark.py --min-n 4 --max-n 60 --step 4 --seed 42
```

Benchmark testuje tři kategorie:

1. **Isomorphic (SAT)**: Náhodné izomorfní grafy
2. **Regular (UNSAT)**: K-regulární grafy s různými stupni
3. **Random (UNSAT)**: Náhodné grafy se stejným počtem hran

**Výsledky pro SAT instance (izomorfní grafy):**

| Vrcholy (n) | Čas (s) | Vrcholy (n) | Čas (s) | Vrcholy (n) | Čas (s) |
|-------------|---------|-------------|---------|-------------|---------|
| 4           | 0.003   | 28          | 0.266   | 52          | 7.604   |
| 8           | 0.004   | 32          | 0.437   | 56          | 19.394  |
| 12          | 0.011   | 36          | 1.618   | 60          | 20.060  |
| 16          | 0.025   | 40          | 1.332   |             |         |
| 20          | 0.052   | 44          | 3.942   |             |         |
| 24          | 0.121   | 48          | 9.825   |             |         |

**Výsledky pro UNSAT instance (k-regulární grafy):**

| Vrcholy (n) | Čas (s) | Vrcholy (n) | Čas (s) | Vrcholy (n) | Čas (s) |
|-------------|---------|-------------|---------|-------------|---------|
| 8           | 0.004   | 32          | 0.916   | 56          | 33.627  |
| 12          | 0.009   | 36          | 1.730   | 60          | 55.953  |
| 16          | 0.029   | 40          | 3.484   |             |         |
| 20          | 0.071   | 44          | 6.842   |             |         |
| 24          | 0.171   | 48          | 13.179  |             |         |
| 28          | 0.376   | 52          | 17.574  |             |         |

**Výsledky pro UNSAT instance (náhodné grafy se stejným počtem hran):**

| Vrcholy (n) | Čas (s) | Vrcholy (n) | Čas (s) | Vrcholy (n) | Čas (s) |
|-------------|---------|-------------|---------|-------------|---------|
| 8           | 0.005   | 32          | 0.504   | 56          | 30.793  |
| 12          | 0.010   | 36          | 1.543   | 60          | 17.018  |
| 16          | 0.025   | 40          | 1.988   |             |         |
| 20          | 0.044   | 44          | 2.688   |             |         |
| 24          | 0.149   | 48          | 8.978   |             |         |
| 28          | 0.296   | 52          | 7.626   |             |         |

**Pozorování:**

- K-regulární UNSAT instance jsou nejtěžší z UNSAT kategorií. To dává smysl, neboť regulární grafy mají všechny
stupně stejné, nelze tedy jednoduše vyloučit izomorfismus. Dle mě se tento jev promítne i při různých zkratkových
technikách SAT solveru,
které mohou selhat. Pro dostatečně velké $k$ (použil jsem $k = \frac{n(n-1)}{2}$) mají regulární grafy mnoho hran, což
také může komplikovat složitost.
- Náhodné grafy o stejném počtu hran měly až na výjimky podobné časy jako izomorfní grafy.
- Exponenciální růst složitosti (lze dobře vidět na logaritmické škále níž)
- Timeout (300s) nebyl dosažen pro žádnou instanci do n=60

**Vizualizace výsledků:**

![Graf výkonu](benchmark_results.png)

## Reference

- [Glucose SAT Solver](https://www.labri.fr/perso/lsimon/research/glucose/)
- [Graph Isomorphism Problem—Wikipedia](https://en.wikipedia.org/wiki/Graph_isomorphism_problem)
- [Are regular graphs the hardest instance for graph isomorphism?](https://mathoverflow.net/a/281320)
- [DIMACS CNF Format](https://www.cs.utexas.edu/users/moore/acl2/manuals/current/manual/index-seo.php/SATLINK____DIMACS)
