#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Trame de travail 8 semaines - equipe dialyse.
100% = 5 jours/semaine, 80% = 4, 60% = 3 (postes + REM).
Week-end de 3 jours sam-dim-lun : le lundi n'est pas pose, l'IDE
enchaine 5 jours de travail (mardi-samedi) la semaine suivante."""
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
CONTRACT = {**{n: 5 for n in FT}, 'P1': 4, 'P2': 3}


def contract(n):
    return 5 if n in FT else (4 if n == 'P1' else 3)


def sat_group(w):
    return GA if w % 2 == 1 else GB


def rot(lst, k):
    k %= len(lst)
    return lst[k:] + lst[:k]


def prev_tj(w):
    """IDE qui enchaine 5 jours apres son WE de 3 jours (semaine w)."""
    return TROISJ[w - 1 if w > 1 else 8]


def chain_days(n):
    """Jours travailles obligatoires de la semaine de chainage."""
    if n in FT:
        return ['Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi']
    if n == 'P1':
        return ['Mardi', 'Mercredi', 'Jeudi', 'Vendredi']
    return ['Mardi', 'Mercredi', 'Jeudi']


def week_quota(w, cum_rem, rng):
    """Objectifs de POSTES par infirmiere pour la semaine w."""
    sg, rem, tj = sat_group(w), REM[w], TROISJ[w]
    ch = prev_tj(w)
    t = {n: 0 for n in NURSES}
    forced = {ch: len(chain_days(ch))}
    if rem != 'P1':
        t['P1'] = 4
    if rem != 'P2':
        t['P2'] = 3
    for n, v in forced.items():
        t[n] = v
    others_ft = [n for n in FT if n != rem and n not in forced]
    need = 27 - t['P1'] - t['P2'] - sum(v for n, v in forced.items() if n not in ('P1', 'P2'))
    base = {n: 4 for n in others_ft}
    diff = need - 4 * len(others_ft)
    cand = [n for n in others_ft]
    rng.shuffle(cand)
    order_dn = sorted(cand, key=lambda n: cum_rem[n])
    rng.shuffle(cand)
    order_up = sorted(cand, key=lambda n: -cum_rem[n])
    i = 0
    while diff < 0:
        n = order_dn[i % len(order_dn)]
        if base[n] > 3:
            base[n] -= 1
            diff += 1
        i += 1
        if i > 60:
            return None
    i = 0
    while diff > 0:
        n = order_up[i % len(order_up)]
        if base[n] < 5:
            base[n] += 1
            diff -= 1
        i += 1
        if i > 60:
            return None
    for n in others_ft:
        if not 3 <= base[n] <= 5:
            return None
        t[n] = base[n]
    t[rem] = 0
    if sum(t.values()) != 27:
        return None
    return t


def solve_week(w, rng, gcount, prev_rest, cum_rem):
    sg, rem, tj = sat_group(w), REM[w], TROISJ[w]
    ch = prev_tj(w)
    workers = [n for n in NURSES if n != rem]
    t = week_quota(w, cum_rem, rng)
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

    sg_set = set(sg)
    eve = defaultdict(set)
    ch_days = set(chain_days(ch)) if ch else set()

    # lundi : exactement 6 postes pour 6 disponibles (REM + chainage exclus)
    mon_avail = [n for n in workers if n != ch]
    rng.shuffle(mon_avail)
    for code, n in zip(['SM1', 'SM2', 'UASm'], mon_avail[:3]):
        assign[('Lundi', code)] = n
        days[n].add('Lundi')
        wcodes[n].append(code)
    for code, n in zip(['SA1', 'SA2', 'UASa'], mon_avail[3:]):
        assign[('Lundi', code)] = n
        days[n].add('Lundi')
        eve[n].add('Lundi')
        wcodes[n].append(code)

    posts = [(d, c) for d in DAYS for c in POSTS[d] if (d, c) not in assign]

    def can(n, d, c):
        if d in days[n] or len(days[n]) + 1 > t[n]:
            return False
        if d == 'Samedi':
            return False
        if n == ch and d not in ch_days:
            return False
        if d == 'Vendredi':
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

    node_limit = [120000]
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
        if len(days[n]) != t[n]:
            return None

    # cellules completes : postes + REM + Repos (pas de CP)
    week = {}
    for (d, c), n in filled.items():
        week[(n, d)] = c
    cells = {}
    for n in NURSES:
        if n == rem:
            for i, d in enumerate(DAYS):
                cells[(n, d)] = 'REM' if i < contract(n) else 'Repos'
            continue
        budget = contract(n) - sum(1 for (nn, d) in week if nn == n)
        free = [d for d in DAYS if d not in ('Samedi', 'Dimanche')
                and (n, d) not in week]
        if n == ch:
            free = [d for d in free if d != 'Lundi']
        order_free = free[:]
        rng.shuffle(order_free)
        rem_days = set()
        for d in order_free:
            if budget > 0:
                rem_days.add(d)
                budget -= 1
        if budget > 0:
            return None
        for d in DAYS:
            if (n, d) in week:
                cells[(n, d)] = week[(n, d)]
            elif d in rem_days:
                cells[(n, d)] = 'REM'
            else:
                cells[(n, d)] = 'Repos'

    rest_wd = {n: set(DAYS[:5]) - days[n] for n in workers}
    rest_wd[rem] = set(DAYS[:5])
    score = 0.0
    for n in workers:
        for c in set(wcodes[n]):
            score += 0.05 * (gcount[n][c] + wcodes[n].count(c)) ** 2
        ev = sum(wcodes[n].count(c) for c in EVE)
        score += 0.3 * ev ** 2
        if prev_rest.get(n) == rest_wd[n]:
            score += 6
    return cells, rest_wd, score


def build(seed):
    rng = random.Random(seed)
    gcount = defaultdict(lambda: defaultdict(int))
    weeks, rests = {}, {}
    score = 0.0
    cum_rem = defaultdict(int)
    for w in range(1, 9):
        res = None
        for _ in range(150):
            res = solve_week(w, rng, gcount, rests.get(w - 1, {}), cum_rem)
            if res:
                break
        if not res:
            return None
        cells, rest_wd, sc = res
        weeks[w] = cells
        rests[w] = rest_wd
        score += sc
        for (n, d), c in cells.items():
            if c not in ('REM', 'Repos'):
                gcount[n][c] += 1
            if c == 'REM':
                cum_rem[n] += 1
    return weeks, score


def validate(weeks):
    errs = []
    postset = {'SM1', 'SM2', 'SM3', 'UASm', 'SA1', 'SA2', 'SA3', 'UASa'}
    for w in range(1, 9):
        week = weeks[w]
        tj = TROISJ[w]
        ch = prev_tj(w)
        want = {(d, c) for d in DAYS for c in POSTS[d]}
        got = {(d, c) for (n, d), c in week.items() if c in postset}
        if want != got:
            errs.append(f'S{w}: couverture incorrecte ({len(got)} vs {len(want)})')
        if any(c == 'CP' for c in week.values()):
            errs.append(f'S{w}: cellules CP interdites')
        sg = sat_group(w)
        sat_n = {n for (n, d), c in week.items() if d == 'Samedi' and c not in ('Repos', 'REM')}
        if sat_n != set(sg):
            errs.append(f'S{w}: samedis {sat_n} != {set(sg)}')
        if any(c == 'REM' for (n, d), c in week.items() if d == 'Samedi'):
            errs.append(f'S{w}: REM le samedi')
        fri_e = {n for (n, d), c in week.items() if d == 'Vendredi' and c in EVE}
        if fri_e != set(sg):
            errs.append(f'S{w}: vendredi soir {fri_e} != samedis {set(sg)}')
        rem = REM[w]
        for n in NURSES:
            cells_n = {d: c for (nn, d), c in week.items() if nn == n}
            posts_n = sorted(d for d, c in cells_n.items() if c in postset)
            n_rem = sum(1 for c in cells_n.values() if c == 'REM')
            if n == rem:
                if posts_n or n_rem != contract(n):
                    errs.append(f'S{w}: REM {n} incorrecte ({posts_n}, {n_rem} REM)')
                continue
            if len(posts_n) + n_rem != contract(n):
                errs.append(f'S{w} {n}: {len(posts_n)} postes + {n_rem} REM != {contract(n)} jours')
            if len(posts_n) != len(set(posts_n)):
                errs.append(f'S{w} {n}: 2 postes le meme jour')
            if n == ch:
                if cells_n.get('Lundi') != 'Repos':
                    errs.append(f'S{w} {n}: chainage, lundi non repos')
                if posts_n != sorted(chain_days(n)):
                    errs.append(f'S{w} {n}: chainage incorrect ({posts_n})')
        for n in NURSES:
            lst = [(d, c) for (nn, d), c in week.items()
                   if nn == n and c in postset]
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
        if sum(1 for (nn, d), c in week.items() if nn == rem and c == 'REM') != contract(rem):
            errs.append(f'S{w}: REM {rem} incomplte')
        if tj == ch:
            errs.append(f'S{w}: tj et chainage meme infirmiere')
    for n in NURSES:
        ws = sorted(w for w in range(1, 9)
                    if any((n, d) in weeks[w] and weeks[w][(n, d)] in postset
                           and d == 'Samedi' for d in DAYS))
        if n in FT:
            exp = [w for w in range(1, 9) if w % 2 == (1 if n in GA else 0)]
            if ws != exp:
                errs.append(f'{n}: samedis {ws} != {exp}')
        elif ws:
            errs.append(f'{n}: travaille le samedi {ws}')
    if sorted(REM.values()) != sorted(NURSES):
        errs.append('REM: rotation incorrecte')
    for w in range(1, 9):
        if REM[w] == TROISJ[w] or REM[w] == prev_tj(w):
            errs.append(f'S{w}: conflit REM / WE3j / chainage')
    for n in NURSES:
        ws = [w for w in range(1, 9) if TROISJ[w] == n]
        if len(ws) != 1:
            errs.append(f'{n}: WE 3j semaines {ws}')
    return errs


def main():
    best = None
    import time
    t0 = time.time()
    for seed in range(300):
        r = build(seed)
        if r is None:
            continue
        weeks, score = r
        errs = validate(weeks)
        if errs:
            print(f'seed {seed}: INVALIDE: {errs[:3]}', flush=True)
            continue
        if best is None or score < best[1]:
            best = (weeks, score, seed)
            print(f'seed {seed}: score {score:.1f} [{time.time()-t0:.0f}s]', flush=True)
        if best[1] < 95 or time.time() - t0 > 420:
            break
    if best is None:
        raise SystemExit('Aucune trame valide trouvee')
    weeks, score, seed = best
    print(f'RETENUE seed {seed} score {score:.1f}')
    import json
    out = {str(w): {f'{n}|{d}': c for (n, d), c in weeks[w].items()}
           for w in weeks}
    with open('/workspace/trame_dialyse/trame.json', 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    return weeks


if __name__ == '__main__':
    main()
