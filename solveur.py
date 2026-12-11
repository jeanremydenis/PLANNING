#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Trame de travail 8 semaines - equipe dialyse.
100% = 5 jours/semaine, 80% = 4, 60% = 3 (postes + REM).
Toutes les IDE (temps partiels inclus) travaillent 1 samedi sur 2 :
3 postes (SM1-SM3) + 1 REM-samedi par samedi, en 2 groupes de 4.
Week-end de 3 jours sam-dim-lun : lundi non pose, chainage derriere."""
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
GA4 = ['F1', 'F2', 'F3', 'P1']   # samedis des semaines impaires
GB4 = ['F4', 'F5', 'F6', 'P2']   # samedis des semaines paires
REM = {1: 'F6', 2: 'F1', 3: 'F5', 4: 'P1', 5: 'P2', 6: 'F2', 7: 'F4', 8: 'F3'}
TROISJ = {1: 'F4', 2: 'F2', 3: 'F6', 4: 'F3', 5: 'F5', 6: 'F1', 7: 'P2', 8: 'P1'}


def contract(n):
    return 5 if n in FT else (4 if n == 'P1' else 3)


def on_group(w):
    return GA4 if w % 2 == 1 else GB4


def off_group(w):
    return GB4 if w % 2 == 1 else GA4


def rot(lst, k):
    k %= len(lst)
    return lst[k:] + lst[:k]


def prev_tj(w):
    """IDE qui enchaine apres son WE de 3 jours (semaine w)."""
    return TROISJ[w - 1 if w > 1 else 8]


def rem_sam(w):
    """IDE en REM le samedi de la semaine w (3e... 4e samedi)."""
    return TROISJ[w + 1 if w < 8 else 1]


def week_quota(w):
    """Objectifs de POSTES par infirmiere pour la semaine w."""
    rem_full, tj, ch, rs = REM[w], TROISJ[w], prev_tj(w), rem_sam(w)
    t = {n: None for n in NURSES}
    t[rem_full] = 0
    t[tj] = contract(tj)
    t[ch] = contract(ch)
    if rs not in FT:
        t[rs] = 3 if rs == 'P1' else 2
    others = [n for n in NURSES if n not in (rem_full, tj, ch, rs)]
    for n in others:
        if n == 'P1':
            t[n] = 4
        elif n == 'P2':
            t[n] = 3
    flex = ([rs] if rs in FT else []) + [n for n in others if n in FT]
    need = 27 - sum(v for v in t.values() if v is not None)
    base = {n: 4 for n in flex}
    lo = {n: (3 if n != rs else 3) for n in flex}
    hi = {n: (4 if n == rs else 5) for n in flex}
    diff = need - 4 * len(flex)
    i = 0
    while diff < 0:
        moved = False
        for n in sorted(flex, key=lambda x: i % len(flex)):
            if diff < 0 and base[n] > lo[n]:
                base[n] -= 1
                diff += 1
                moved = True
        if not moved:
            return None
        i += 1
        if i > 40:
            return None
    i = 0
    while diff > 0:
        moved = False
        for n in sorted(flex, key=lambda x: i % len(flex)):
            if diff > 0 and base[n] < hi[n]:
                base[n] += 1
                diff -= 1
                moved = True
        if not moved:
            return None
        i += 1
        if i > 40:
            return None
    for n in flex:
        t[n] = base[n]
    if sum(t.values()) != 27:
        return None
    return t


def solve_week(w, rng, gcount, cum_rem):
    rem_full, tj, ch, rs = REM[w], TROISJ[w], prev_tj(w), rem_sam(w)
    on, off = on_group(w), off_group(w)
    t = week_quota(w)
    if t is None:
        return None

    assign = {}
    days = defaultdict(set)
    eve = defaultdict(set)
    wcodes = defaultdict(list)

    posted = [n for n in on if n != rs]
    fri_m = [n for n in off if n != rem_full]
    for code, n in zip(POSTS['Samedi'], rot(posted, w)):
        assign[('Samedi', code)] = n
        days[n].add('Samedi')
        wcodes[n].append(code)
    for code, n in zip(['SA1', 'SA2', 'UASa'], rot(posted, w + 1)):
        assign[('Vendredi', code)] = n
        days[n].add('Vendredi')
        eve[n].add('Vendredi')
        wcodes[n].append(code)
    for code, n in zip(['SM1', 'SM2', 'UASm'], rot(fri_m, w)):
        assign[('Vendredi', code)] = n
        days[n].add('Vendredi')
        wcodes[n].append(code)

    mon_avail = [n for n in NURSES if n not in (rem_full, ch)]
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

    posts = [(d, c) for d in ['Mardi', 'Mercredi', 'Jeudi'] for c in POSTS[d]]

    PREV_DAY = {'Mardi': 'Lundi', 'Mercredi': 'Mardi', 'Jeudi': 'Mercredi'}

    def can(n, d, c):
        if d in days[n] or len(days[n]) + 1 > t[n]:
            return False
        if c in EVE:
            if d == 'Mercredi' and 'Jeudi' in days[n]:
                return False
        elif PREV_DAY[d] in eve[n]:
            return False
        return True

    node_limit = [80000]
    filled = dict(assign)

    def quotas_reachable():
        for n in NURSES:
            if n == rem_full:
                continue
            k, dfs_days = len(days[n]), 3 - sum(1 for d in days[n] if d in ('Mardi', 'Mercredi', 'Jeudi'))
            need_dfs = t[n] - (len(days[n]) - dfs_days)
            if need_dfs > dfs_days:
                return False
        return True

    def dfs(remaining):
        if node_limit[0] <= 0:
            return False
        if not remaining:
            return True
        best, best_opts = None, None
        for (d, c) in remaining:
            opts = [n for n in NURSES
                    if n != rem_full and t[n] is not None and can(n, d, c)]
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
            cost = 1.5 * gcount[n][c] + 4 * wcodes[n].count(c) + rng.random() * 1.2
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
    for n in NURSES:
        if n != rem_full and len([d for d in days[n]]) != t[n]:
            return None

    cells = {}
    for n in NURSES:
        worked = {d: c for (d, c), nn in filled.items() if nn == n}
        if n == rem_full:
            for i, d in enumerate(DAYS):
                cells[(n, d)] = 'REM' if i < contract(n) else 'Repos'
            continue
        if n == ch:
            cells[(n, 'Lundi')] = 'Repos'
        budget = contract(n) - t[n]
        if n == rs:
            cells[(n, 'Vendredi')] = 'Repos'
            cells[(n, 'Samedi')] = 'REM'
            budget -= 1
        for d in ['Mardi', 'Mercredi', 'Jeudi']:
            if d in worked:
                cells[(n, d)] = worked[d]
            elif budget > 0:
                cells[(n, d)] = 'REM'
                budget -= 1
            else:
                cells[(n, d)] = 'Repos'
        for d in ['Lundi', 'Vendredi', 'Samedi']:
            if d in worked:
                cells[(n, d)] = worked[d]
            elif (n, d) not in cells:
                cells[(n, d)] = 'Repos'
        if budget > 0:
            return None
    return cells


def build(seed):
    rng = random.Random(seed)
    gcount = defaultdict(lambda: defaultdict(int))
    weeks = []
    cum_rem = defaultdict(int)
    for w in range(1, 9):
        res = None
        for _ in range(200):
            res = solve_week(w, rng, gcount, cum_rem)
            if res:
                break
        if not res:
            return None
        cells = res
        weeks.append(cells)
        for n in NURSES:
            for d in DAYS:
                c = cells[(n, d)]
                if c not in ('REM', 'Repos'):
                    gcount[n][c] += 1
                if c == 'REM':
                    cum_rem[n] += 1
    return weeks


def validate(weeks):
    errs = []
    postset = {'SM1', 'SM2', 'SM3', 'UASm', 'SA1', 'SA2', 'SA3', 'UASa'}
    for w in range(1, 9):
        week = weeks[w] if isinstance(weeks, dict) else weeks[w - 1]
        rem_full, tj, ch, rs = REM[w], TROISJ[w], prev_tj(w), rem_sam(w)
        on, off = on_group(w), off_group(w)
        want = {(d, c) for d in DAYS for c in POSTS[d]}
        got = {(d, c) for (n, d), c in week.items() if c in postset}
        if want != got:
            errs.append(f'S{w}: couverture incorrecte')
        if any(c == 'CP' for c in week.values()):
            errs.append(f'S{w}: cellules CP interdites')
        posted = {n for (n, d), c in week.items()
                  if d == 'Samedi' and c in postset}
        sat_rem = {n for (n, d), c in week.items()
                   if d == 'Samedi' and c == 'REM'}
        if posted != set(on) - {rs}:
            errs.append(f'S{w}: samedis postes {posted} != {set(on) - {rs}}')
        if sat_rem != {rs}:
            errs.append(f'S{w}: REM samedi {sat_rem} != {rs}')
        if any(week[(n, 'Samedi')] not in ('Repos',) for n in off):
            errs.append(f'S{w}: groupe OFF travaille le samedi')
        fri_e = {n for (n, d), c in week.items() if d == 'Vendredi' and c in EVE}
        fri_m = {n for (n, d), c in week.items()
                 if d == 'Vendredi' and c not in ('Repos', 'REM') and c not in EVE}
        if fri_e != set(on) - {rs}:
            errs.append(f'S{w}: vendredi soir {fri_e} != samedis postes')
        if fri_m != set(off) - {rem_full}:
            errs.append(f'S{w}: vendredi matin {fri_m} != {set(off) - {rem_full}}')
        for n in NURSES:
            cells_n = {d: c for (nn, d), c in week.items() if nn == n}
            posts_n = sorted(d for d, c in cells_n.items() if c in postset)
            n_rem = sum(1 for c in cells_n.values() if c == 'REM')
            days_n = len(posts_n) + n_rem
            if n == rem_full:
                if posts_n or n_rem != contract(n) or cells_n['Samedi'] != 'Repos':
                    errs.append(f'S{w}: REM {n} incorrecte')
                continue
            if days_n != contract(n):
                errs.append(f'S{w} {n}: {days_n} jours != {contract(n)}')
            if len(posts_n) != len(set(posts_n)):
                errs.append(f'S{w} {n}: 2 postes le meme jour')
            if n == ch:
                if cells_n['Lundi'] != 'Repos':
                    errs.append(f'S{w} {n}: chainage, lundi non repos')
                extra = sorted(d for d in posts_n if d in ('Mardi', 'Mercredi', 'Jeudi'))
                if n in FT:
                    ok = set(extra) == {'Mardi', 'Mercredi', 'Jeudi'} and \
                        cells_n['Vendredi'] in EVE and cells_n['Samedi'] in postset
                elif n == 'P1':
                    ok = len(extra) == 2
                else:
                    ok = len(extra) == 1
                if not ok:
                    errs.append(f'S{w} {n}: chainage incorrect ({posts_n})')
            if n == rs:
                if cells_n['Vendredi'] != 'Repos' or cells_n['Samedi'] != 'REM':
                    errs.append(f'S{w} {n}: REM-samedi incorrecte')
                n_mmth = sum(1 for d in ['Lundi', 'Mardi', 'Mercredi', 'Jeudi']
                             if cells_n[d] != 'Repos')
                want_mmth = contract(n) - 1
                if n_mmth != want_mmth:
                    errs.append(f'S{w} {n}: REM-samedi {n_mmth} jours lun-jeu != {want_mmth}')
            if n == tj:
                if cells_n['Samedi'] != 'Repos':
                    errs.append(f'S{w} {n}: tj travaille le samedi')
                if n in FT and any(cells_n[d] == 'Repos'
                                   for d in ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi']):
                    errs.append(f'S{w} {n}: tj 100% avec un jour de semaine repos')
            if n not in (ch, tj, rs, rem_full) and n in on:
                if cells_n['Vendredi'] not in EVE or cells_n['Samedi'] not in postset:
                    errs.append(f'S{w} {n}: groupe ON incorrect')
            if n in off and n not in (tj, rem_full):
                if cells_n['Vendredi'] not in postset or cells_n['Vendredi'] in EVE:
                    errs.append(f'S{w} {n}: groupe OFF vendredi incorrect')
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
        if tj == ch or tj == rs or tj == rem_full or ch == rs or ch == rem_full or rs == rem_full:
            errs.append(f'S{w}: conflit de roles')
    for n in NURSES:
        sat_on = [w for w in range(1, 9)
                  if (weeks[w] if isinstance(weeks, dict) else weeks[w - 1])[(n, 'Samedi')] != 'Repos']
        exp = [w for w in range(1, 9) if n in on_group(w)]
        if sat_on != exp:
            errs.append(f'{n}: samedis {sat_on} != {exp}')
        rs_ws = [w for w in range(1, 9) if rem_sam(w) == n]
        if len(rs_ws) != 1:
            errs.append(f'{n}: REM-samedi semaines {rs_ws}')
        rem_ws = [w for w in range(1, 9) if REM[w] == n]
        tj_ws = [w for w in range(1, 9) if TROISJ[w] == n]
        if len(rem_ws) != 1 or len(tj_ws) != 1:
            errs.append(f'{n}: REM {rem_ws} / WE3j {tj_ws}')
        for w in range(1, 9):
            if REM[w] == TROISJ[w] or REM[w] == rem_sam(w) or TROISJ[w] == rem_sam(w) \
                    or prev_tj(w) == rem_sam(w) or prev_tj(w) == REM[w]:
                errs.append(f'S{w}: chevauchement de roles')
    return errs


def main():
    import time
    import json
    best = None
    t0 = time.time()
    for seed in range(300):
        r = build(seed)
        if r is None:
            continue
        errs = validate(r)
        if errs:
            print(f'seed {seed}: INVALIDE: {errs[:3]}', flush=True)
            continue
        gcount = defaultdict(lambda: defaultdict(int))
        score = 0.0
        for cells in r:
            for n in NURSES:
                codes = [cells[(n, d)] for d in DAYS if cells[(n, d)] not in ('REM', 'Repos')]
                for c in set(codes):
                    score += 0.05 * (gcount[n][c] + codes.count(c)) ** 2
                    gcount[n][c] += codes.count(c)
                ev = sum(codes.count(c) for c in EVE)
                score += 0.3 * ev ** 2
        if best is None or score < best[1]:
            best = (r, score, seed)
            print(f'seed {seed}: score {score:.1f} [{time.time()-t0:.0f}s]', flush=True)
        if best[1] < 60 or time.time() - t0 > 420:
            break
    if best is None:
        raise SystemExit('Aucune trame valide trouvee')
    weeks, score, seed = best
    print(f'RETENUE seed {seed} score {score:.1f}')
    out = {str(w): {f'{n}|{d}': c for (n, d), c in weeks[w - 1].items()}
           for w in range(1, 9)}
    with open('/workspace/trame_dialyse/trame.json', 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    return weeks


if __name__ == '__main__':
    main()
