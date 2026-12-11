#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Trame de travail 8 semaines - equipe dialyse.
Moteur de planification + validation."""
import random
from collections import defaultdict

DAYS = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi']
DAY_IDX = {d: i for i, d in enumerate(DAYS)}
POSTS = {
    'Lundi':    ['SM1', 'SM2', 'UASm', 'SA1', 'SA2', 'UASa'],
    'Mardi':    ['SM1', 'SM2', 'SM3'],
    'Mercredi': ['SM1', 'SM2', 'UASm', 'SA1', 'SA2', 'UASa'],
    'Jeudi':    ['SM1', 'SM2', 'SM3'],
    'Vendredi': ['SM1', 'SM2', 'UASm', 'SA1', 'SA2', 'UASa'],
    'Samedi':   ['SM1', 'SM2', 'SM3'],
}
EVE = {'SA1', 'SA2', 'UASa'}
NURSES = ['F1', 'F2', 'F3', 'F4', 'F5', 'F6', 'P1', 'P2']
FT = [f'F{i}' for i in range(1, 7)]
LABEL = {**{f'F{i}': f'IDE {i} (100%)' for i in range(1, 7)},
         'P1': 'IDE 7 (80%)', 'P2': 'IDE 8 (60%)'}
GA, GB = ['F1', 'F2', 'F3'], ['F4', 'F5', 'F6']
REM = {1: 'F6', 2: 'F1', 3: 'F5', 4: 'P1', 5: 'F4', 6: 'F2', 7: 'P2', 8: 'F3'}
TROISJ = {1: 'F4', 2: 'F2', 3: 'F6', 4: 'F3', 5: 'F5', 6: 'F1', 7: 'P1', 8: 'P2'}
MAXD = {**{n: 5 for n in FT}, 'P1': 4, 'P2': 3}
MIND = {**{n: 3 for n in FT}, 'P1': 3, 'P2': 2}


def sat_group(w):
    return GA if w % 2 == 1 else GB


def rot(lst, k):
    k %= len(lst)
    return lst[k:] + lst[:k]


def week_quota(w, run_p1, run_p2, rng):
    """Choix des quotas de jours de la semaine w.
    Retourne dict infirmiere -> nombre exact de jours, ou None."""
    sg, rem, tj = sat_group(w), REM[w], TROISJ[w]
    others = [n for n in NURSES if n not in sg and n != rem]
    non_sat_ft = [n for n in others if n in FT]
    rem_is_ft = rem in FT

    if rem_is_ft:
        opts = [(3, 3), (4, 2), (4, 3)]
    elif rem == 'P1':
        opts = [(0, 2), (0, 3)]
    else:
        opts = [(3, 0), (4, 0)]
    best, best_cost = None, None
    for p1, p2 in opts:
        p1 = p1 if 'P1' in others else 0
        p2 = p2 if 'P2' in others else 0
        n1 = run_p1[0] + p1
        d1 = run_p1[1] + 1
        n2 = run_p2[0] + p2
        d2 = run_p2[1] + 1
        cost = abs(n1 / d1 - 3.2) + 1.5 * abs(n2 / d2 - 2.4) + rng.random() * 0.3
        if best_cost is None or cost < best_cost:
            best, best_cost = (p1, p2), cost
    p1, p2 = best
    t = {n: 0 for n in NURSES}
    for n in sg:
        t[n] = 4
    if 'P1' in others:
        t['P1'] = p1
    if 'P2' in others:
        t['P2'] = p2
    need = 15 - sum(t[n] for n in others if n not in non_sat_ft)
    fts = non_sat_ft[:]
    rng.shuffle(fts)
    base = {n: 3 for n in fts}
    extra = need - sum(base.values())
    order = fts[:]
    i = 0
    while extra > 0 and i < 200:
        n = order[i % len(order)]
        cap = 4 if n == tj else 5
        if base[n] < cap:
            base[n] += 1
            extra -= 1
        i += 1
    if extra > 0:
        return None
    for n in fts:
        t[n] = base[n]
    t[rem] = 0
    assert sum(t.values()) == 27, (w, t)
    return t


def solve_week(w, rng, gcount, prev_rest, run_p1, run_p2):
    sg, rem, tj = sat_group(w), REM[w], TROISJ[w]
    workers = [n for n in NURSES if n != rem]
    t = week_quota(w, run_p1, run_p2, rng)
    if t is None:
        return None

    assign = {}
    days = defaultdict(set)
    wcodes = defaultdict(list)
    for code, n in zip(POSTS['Samedi'], rot(sg, w)):
        assign[('Samedi', code)] = n
        days[n].add('Samedi')
        wcodes[n].append(code)
    for code, n in zip(['SA1', 'SA2', 'UASa'], rot(sg, w + 1)):
        assign[('Vendredi', code)] = n
        days[n].add('Vendredi')
        wcodes[n].append(code)

    posts = [(d, c) for d in DAYS for c in POSTS[d] if (d, c) not in assign]

    sg_set = set(sg)
    eve = defaultdict(set)

    def count(n):
        return len(days[n])

    def can(n, d, c):
        if d in days[n] or len(days[n]) + 1 > t[n]:
            return False
        if d == 'Samedi':
            return False
        if d == 'Vendredi':
            if n == tj:
                return False
            if (c in EVE) != (n in sg_set):
                return False
        i = DAY_IDX[d]
        if c in EVE:
            if i + 1 < 6 and DAYS[i + 1] in days[n]:
                return False
        else:
            if i - 1 >= 0 and DAYS[i - 1] in eve[n]:
                return False
        return True

    node_limit = [300000]
    filled = dict(assign)

    def quotas_reachable():
        for n in workers:
            k = len(days[n])
            if k > t[n] or 6 - k < t[n] - k:
                return False
        return True

    def dfs(remaining):
        if node_limit[0] <= 0:
            return False
        if not remaining:
            return True
        if not quotas_reachable():
            return False
        best, best_opts = None, None
        for (d, c) in remaining:
            opts = [n for n in workers if can(n, d, c)]
            if best is None or len(opts) < len(best_opts):
                best, best_opts = (d, c), opts
                if len(opts) <= 1:
                    break
        if not best_opts:
            return False
        d, c = best
        rest = [p for p in remaining if p != best]
        keyed = []
        for n in best_opts:
            cost = (1.5 * gcount[n][c] + 4 * wcodes[n].count(c)
                    + rng.random() * 1.2)
            keyed.append((cost, n))
        keyed.sort()
        for _, n in keyed:
            node_limit[0] -= 1
            filled[(d, c)] = n
            days[n].add(d)
            wcodes[n].append(c)
            if c in EVE:
                eve[n].add(d)
            if dfs(rest):
                return True
            del filled[(d, c)]
            days[n].discard(d)
            wcodes[n].remove(c)
            if c in EVE:
                eve[n].discard(d)
        return False

    if not dfs(posts):
        return None

    for n in workers:
        if count(n) != t[n]:
            return None
    week = {}
    for (d, c), n in filled.items():
        week[(n, d)] = c
    rest_wd = {n: set(DAYS[:5]) - {d for (nn, d) in week if nn == n}
               for n in workers}
    rest_wd[rem] = set(DAYS[:5])
    score = 0.0
    for n in workers:
        for c in set(wcodes[n]):
            score += 0.05 * (gcount[n][c] + wcodes[n].count(c)) ** 2
        ev = sum(wcodes[n].count(c) for c in EVE)
        score += 0.3 * ev ** 2
        if prev_rest.get(n) == rest_wd[n]:
            score += 6
    return week, rest_wd, score


def build(seed):
    rng = random.Random(seed)
    gcount = defaultdict(lambda: defaultdict(int))
    weeks, rests = {}, {}
    score = 0.0
    run_p1, run_p2 = (0, 0), (0, 0)
    for w in range(1, 9):
        res = None
        for _ in range(150):
            res = solve_week(w, rng, gcount, rests.get(w - 1, {}), run_p1, run_p2)
            if res:
                break
        if not res:
            return None
        week, rest_wd, sc = res
        weeks[w] = week
        rests[w] = rest_wd
        score += sc
        p1d = sum(1 for (n, d) in week if n == 'P1')
        p2d = sum(1 for (n, d) in week if n == 'P2')
        if REM[w] != 'P1':
            run_p1 = (run_p1[0] + p1d, run_p1[1] + 1)
        if REM[w] != 'P2':
            run_p2 = (run_p2[0] + p2d, run_p2[1] + 1)
        for (n, d), c in week.items():
            gcount[n][c] += 1
    return weeks, score


def validate(weeks):
    errs = []
    for w in range(1, 9):
        week = weeks[w]
        want = {(d, c) for d in DAYS for c in POSTS[d]}
        got = {(d, c) for (n, d), c in week.items()}
        if len(got) != len(week):
            errs.append(f'S{w}: doublons de postes')
        if want != got:
            errs.append(f'S{w}: couverture incorrecte ({len(got)} vs {len(want)})')
        per = defaultdict(list)
        for (n, d), c in week.items():
            per[n].append((d, c))
        for n, lst in per.items():
            ds = [d for d, _ in lst]
            if len(ds) != len(set(ds)):
                errs.append(f'S{w} {n}: 2 postes le meme jour')
            if MAXD[n] < len(lst):
                errs.append(f'S{w} {n}: {len(lst)} jours > max {MAXD[n]}')
        sg = sat_group(w)
        sat_n = {n for (n, d), c in week.items() if d == 'Samedi'}
        if sat_n != set(sg):
            errs.append(f'S{w}: samedis {sat_n} != {set(sg)}')
        fri_e = {n for (n, d), c in week.items() if d == 'Vendredi' and c in EVE}
        if fri_e != set(sg):
            errs.append(f'S{w}: vendredi soir {fri_e} != samedis {set(sg)}')
        tj = TROISJ[w]
        wrk_tj = {d for d, _ in per.get(tj, [])}
        if 'Vendredi' in wrk_tj or 'Samedi' in wrk_tj or len(wrk_tj) > 4:
            errs.append(f'S{w}: WE 3j {tj} non respecte ({wrk_tj})')
        for n, lst in per.items():
            for d, c in lst:
                i = DAY_IDX[d]
                if c in EVE and i + 1 < 6:
                    nxt = DAYS[i + 1]
                    if nxt == 'Samedi':
                        continue
                    if any(d2 == nxt for d2, _ in lst):
                        errs.append(f'S{w} {n}: soir {d} -> travail {nxt}')
                if c not in EVE and i - 1 >= 0:
                    pv = DAYS[i - 1]
                    if d == 'Samedi':
                        continue
                    if any(d2 == pv and c2 in EVE for d2, c2 in lst):
                        errs.append(f'S{w} {n}: matin {d} apres soir {pv}')
    for n in NURSES:
        ws = sorted(w for w in range(1, 9)
                    if any((n, d) in weeks[w] and d == 'Samedi' for d in DAYS))
        if n in FT:
            exp = [w for w in range(1, 9) if w % 2 == (1 if n in GA else 0)]
            if ws != exp:
                errs.append(f'{n}: samedis {ws} != {exp}')
        elif ws:
            errs.append(f'{n}: travaille le samedi {ws}')
    if sorted(REM.values()) != sorted(NURSES):
        errs.append('REM: rotation incorrecte')
    for w in range(1, 9):
        if any(n == REM[w] for (n, d) in weeks[w]):
            errs.append(f'S{w}: la REM travaille un poste fixe')
        tj = TROISJ[w]
        if tj == REM[w]:
            errs.append(f'S{w}: REM et WE 3j meme infirmiere')
    for n in NURSES:
        ws = [w for w in range(1, 9) if TROISJ[w] == n]
        if len(ws) != 1:
            errs.append(f'{n}: WE 3j semaines {ws}')
    return errs


def main():
    best = None
    for seed in range(600):
        r = build(seed)
        if r is None:
            continue
        weeks, score = r
        errs = validate(weeks)
        if errs:
            print(f'seed {seed}: INVALIDE: {errs[:3]}')
            continue
        if best is None or score < best[1]:
            best = (weeks, score, seed)
            print(f'seed {seed}: score {score:.1f} (nouveau meilleur)')
        if best[1] < 95:
            break
    if best is None:
        raise SystemExit('Aucune trame valide trouvée')
    weeks, score, seed = best
    print(f'Trame valide retenue - seed {seed}, score {score:.1f}')
    import json
    out = {str(w): {f'{n}|{d}': c for (n, d), c in weeks[w].items()}
           for w in weeks}
    with open('/workspace/trame_dialyse/trame.json', 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    return weeks


if __name__ == '__main__':
    main()
