#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generation du fichier Excel de la trame 8 semaines."""
import json
from collections import defaultdict
import solveur as S
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter

DAYS = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche']
EVE_CODES = {'SA1', 'SA2', 'SA3', 'UASa'}
POST_CODES = {'SM1', 'SM2', 'SM3', 'UASm', 'SA1', 'SA2', 'SA3', 'UASa'}

F_SM = PatternFill('solid', fgColor='ADD8E6')      # bleu clair
F_SA = PatternFill('solid', fgColor='FFC0CB')      # rose pâle
F_UASM = PatternFill('solid', fgColor='FFC000')    # orange
F_UASA = PatternFill('solid', fgColor='FFFF00')    # jaune
F_REM = PatternFill('solid', fgColor='00FF00')     # vert fluo
F_REPOS = PatternFill('solid', fgColor='006400')   # vert foncé
F_H1 = PatternFill('solid', fgColor='2F5597')
F_H2 = PatternFill('solid', fgColor='4472C4')
F_CHK = PatternFill('solid', fgColor='F2F2F2')

THIN = Side(style='thin', color='BFBFBF')
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
CENTER = Alignment(horizontal='center', vertical='center')
WHITE = Font(color='FFFFFF', bold=True)

data = json.load(open('/workspace/trame_dialyse/trame.json'))
weeks = {}
for w, dd in data.items():
    weeks[int(w)] = {(n, d): c for k, c in dd.items() for n, d in [k.split('|')]}
assert not S.validate(weeks), 'trame invalide'

wb = Workbook()

# ---------------------------------------------------------------- trame
ws = wb.active
ws.title = 'Trame 8 semaines'
ws.sheet_view.showGridLines = False
ws.column_dimensions['A'].width = 17
for i in range(2, 9):
    ws.column_dimensions[get_column_letter(i)].width = 12.5

ws.merge_cells('A1:H1')
c = ws['A1']
c.value = 'TRAME DE TRAVAIL — ÉQUIPE DIALYSE — CYCLE DE 8 SEMAINES'
c.font = Font(bold=True, size=14, color='1F3864')
c.alignment = CENTER
ws.merge_cells('A2:H2')
c = ws['A2']
c.value = ('100 % = 5 j/sem, 80 % = 4 j, 60 % = 3 j (postes + REM)  •  '
           'Lun/Mer/Ven : 3 matins + 3 soirs  •  Mar/Jeu/Sam : 3 matins, pas de soir  •  Dimanche : non travaillé')
c.font = Font(italic=True, size=9, color='595959')
c.alignment = CENTER


def style_day_cell(cell, code, rem_full=False):
    cell.value = code
    cell.alignment, cell.border = CENTER, BORDER
    cell.font = Font(size=9)
    if code == 'REM':
        cell.fill = F_REM
        cell.font = Font(size=9, bold=rem_full)
    elif code == 'Repos':
        cell.value, cell.fill, cell.font = 'Repos', F_REPOS, Font(color='FFFFFF', size=9)
    elif code.startswith('SM'):
        cell.fill = F_SM
    elif code in ('SA1', 'SA2', 'SA3'):
        cell.fill = F_SA
    elif code == 'UASm':
        cell.fill = F_UASM
    elif code == 'UASa':
        cell.fill = F_UASA


row = 4
for w in range(1, 9):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=8)
    tj_lbl = S.LABEL[S.TROISJ[w]]
    ch = S.prev_tj(w)
    ch_lbl = f'{S.LABEL[ch]} (+5 j enchaînés)' if ch in S.FT else f'{S.LABEL[ch]} (+{S.contract(ch)} j enchaînés)'
    c = ws.cell(row=row, column=1,
                value=f'SEMAINE {w}   —   REM semaine complète : {S.LABEL[S.REM[w]]}'
                      f'   —   Samedi : 3 postés + REM : {S.LABEL[S.rem_sam(w)]}'
                      f'   —   Week-end de 3 jours : {tj_lbl}   —   Chainage semaine {w+1 if w < 8 else 1} : {ch_lbl}')
    c.fill, c.font, c.alignment = F_H1, WHITE, CENTER
    row += 1
    hdr = ['Infirmière'] + DAYS
    for j, v in enumerate(hdr, start=1):
        c = ws.cell(row=row, column=j, value=v)
        c.fill, c.font, c.alignment, c.border = F_H2, WHITE, CENTER, BORDER
    row += 1
    for n in S.NURSES:
        c = ws.cell(row=row, column=1, value=S.LABEL[n])
        c.border = BORDER
        c.font = Font(bold=True, size=10)
        for j, d in enumerate(DAYS, start=2):
            cell = ws.cell(row=row, column=j)
            if d == 'Dimanche':
                cell.value, cell.fill, cell.font = 'Repos', F_REPOS, Font(color='FFFFFF', size=9)
                cell.alignment, cell.border = CENTER, BORDER
                continue
            style_day_cell(cell, weeks[w][(n, d)], rem_full=(S.REM[w] == n))
        row += 1
    for lbl, is_eve in (('Couverture matin', False), ('Couverture soir', True)):
        c = ws.cell(row=row, column=1, value=lbl)
        c.font = Font(italic=True, size=8, color='595959')
        c.border = BORDER
        for j, d in enumerate(DAYS, start=2):
            cell = ws.cell(row=row, column=j)
            cell.border, cell.alignment = BORDER, CENTER
            cell.fill = F_CHK
            if d == 'Dimanche':
                cell.value, cell.font = '—', Font(color='9E9E9E', size=8)
                continue
            need = 3 if (is_eve and d in ('Lundi', 'Mercredi', 'Vendredi')) else \
                   (0 if is_eve else 3)
            got = sum(1 for (n, dd), code in weeks[w].items()
                      if dd == d and code in POST_CODES and (code in EVE_CODES) == is_eve)
            if need == 0:
                cell.value, cell.font = 'fermé', Font(color='9E9E9E', size=8)
            else:
                ok = got == need
                cell.value = f'{got}/{need}'
                cell.font = Font(size=8, bold=True,
                                 color='006100' if ok else '9C0006')
        row += 1
    row += 1

ws.freeze_panes = 'B4'
ws.page_setup.orientation = 'landscape'
ws.page_setup.fitToWidth = 1
ws.page_setup.fitToHeight = 0

# ---------------------------------------------------------------- synthese
sy = wb.create_sheet('Synthèse')
sy.sheet_view.showGridLines = False
sy.merge_cells('A1:Q1')
c = sy['A1']
c.value = 'SYNTHÈSE PAR INFIRMIÈRE — CYCLE DE 8 SEMAINES'
c.font = Font(bold=True, size=13, color='1F3864')
c.alignment = CENTER

g = defaultdict(lambda: defaultdict(int))
tot = defaultdict(int)
remd = defaultdict(int)
ev = defaultdict(int)
sat = defaultdict(list)
restpats = defaultdict(set)
for w in range(1, 9):
    dn = defaultdict(list)
    for (n, d), code in weeks[w].items():
        if code == 'REM':
            remd[n] += 1
            continue
        g[n][code] += 1
        tot[n] += 1
        if code in S.EVE:
            ev[n] += 1
        dn[n].append(d)
    for n in S.NURSES:
        if S.REM[w] != n:
            restpats[n].add(tuple(sorted(set(S.DAYS[:5]) - set(dn.get(n, [])))))
    for n in S.NURSES:
        if weeks[w][(n, 'Samedi')] != 'Repos':
            sat[n].append(w)

ETP = {n: ('100 %' if n in S.FT else ('80 %' if n == 'P1' else '60 %')) for n in S.NURSES}
rem_week = {v: k for k, v in S.REM.items()}
tj_week = {v: k for k, v in S.TROISJ.items()}
cols = ['Infirmière', 'ETP', 'Semaine REM', 'Week-end de 3 jours',
        'Samedis travaillés', 'Nb samedis', 'SM1', 'SM2', 'SM3', 'UASm',
        'SA1', 'SA2', 'UASa', 'Soirs', 'Postes', 'Jours REM', 'Total jours']
for j, v in enumerate(cols, start=1):
    c = sy.cell(row=3, column=j, value=v)
    c.fill, c.font, c.alignment, c.border = F_H2, WHITE, CENTER, BORDER
r = 4
for n in S.NURSES:
    vals = [S.LABEL[n], ETP[n], f'S{rem_week[n]}',
            f'S{tj_week[n]} (sam-dim-lun)',
            ', '.join(f'S{x}' for x in sat[n]) or '—', len(sat[n]),
            g[n]['SM1'], g[n]['SM2'], g[n]['SM3'], g[n]['UASm'],
            g[n]['SA1'], g[n]['SA2'], g[n]['UASa'], ev[n], tot[n], remd[n],
            tot[n] + remd[n]]
    for j, v in enumerate(vals, start=1):
        c = sy.cell(row=r, column=j, value=v)
        c.border = BORDER
        c.alignment = CENTER if j > 1 else Alignment(vertical='center')
    r += 1
c = sy.cell(row=r, column=1, value='ÉQUIPE')
c.font = Font(bold=True)
totals = ['', '', '8 sem.', '8 semaines', '32', sum(len(v) for v in sat.values()),
          sum(g[n]['SM1'] for n in S.NURSES), sum(g[n]['SM2'] for n in S.NURSES),
          sum(g[n]['SM3'] for n in S.NURSES), sum(g[n]['UASm'] for n in S.NURSES),
          sum(g[n]['SA1'] for n in S.NURSES), sum(g[n]['SA2'] for n in S.NURSES),
          sum(g[n]['UASa'] for n in S.NURSES), sum(ev.values()),
          sum(tot.values()), sum(remd.values()),
          sum(tot.values()) + sum(remd.values())]
for j, v in enumerate(totals, start=2):
    c = sy.cell(row=r, column=j, value=v)
    c.font = Font(bold=True)
    c.alignment, c.border = CENTER, BORDER
    c.fill = F_CHK
sy.column_dimensions['A'].width = 16
for i in range(2, 18):
    sy.column_dimensions[get_column_letter(i)].width = 12

r += 2
notes = [
    'Chaque infirmière est planifiée sur ses jours contractuels : 100 % = 5 j/semaine, 80 % = 4 j, 60 % = 3 j (postes + REM).',
    'Les journées non postées (« en plus ») sont des journées REM : poste sans horaire attitré, en renfort/remplacement.',
    'Une infirmière différente chaque semaine est en REM toute la semaine (rotation sur les 8) ; chacune a sa semaine complète de REM.',
    "Chaque infirmière bénéficie d'un week-end de 3 jours (samedi-dimanche-lundi) une fois par cycle, en semaine sans samedi travaillé : le lundi n'est pas posé, l'IDE enchaîne ses jours de travail la semaine suivante (5 j mardi-samedi pour les 100 %).",
    "Toutes les IDE (temps partiels inclus) travaillent 1 samedi sur 2 : chaque samedi compte 3 postés (SM1-SM3) + 1 IDE en renfort REM (colonne samedi = REM) ; chacune fait 4 samedis par cycle, dont 3 postés et 1 REM.",
    'Repos consécutifs de 2 jours dont un dimanche garantis au minimum tous les 15 jours (samedi non travaillé une semaine sur 2 → bloc samedi-dimanche).',
    "Jours de repos variables d'une semaine à l'autre ; les congés (9-10 semaines/an) se positionnent en semaines dédiées, couvertes par la REM.",
]
for txt in notes:
    sy.merge_cells(start_row=r, start_column=1, end_row=r, end_column=17)
    c = sy.cell(row=r, column=1, value='• ' + txt)
    c.font = Font(size=9, color='404040')
    r += 1

# ---------------------------------------------------------------- legende
lg = wb.create_sheet('Légende et règles')
lg.sheet_view.showGridLines = False
lg.column_dimensions['A'].width = 16
lg.column_dimensions['B'].width = 62
lg.column_dimensions['C'].width = 16
lg.merge_cells('A1:C1')
c = lg['A1']
c.value = 'LÉGENDE ET RÈGLES DE LA TRAME'
c.font = Font(bold=True, size=13, color='1F3864')

legend = [
    ('SM1 / SM2 / SM3', 'Poste du matin — secteurs 1, 2, 3 (tous les jours ; le secteur 3 existe mar/jeu/sam)', F_SM, '000000'),
    ('SA1 / SA2 / SA3', 'Poste du soir — secteurs 1, 2, 3 (lun/mer/ven uniquement ; SA3 prévu mais non utilisé : pas de soir mar-jeu-sam)', F_SA, '000000'),
    ('UASm', 'Poste du matin « UAS » (lun/mer/ven)', F_UASM, '000000'),
    ('UASa', 'Poste du soir « UAS » (lun/mer/ven)', F_UASA, '000000'),
    ('REM', 'Journée ou semaine sans horaire attitré (poste flottant « en plus » : renfort, remplacements, tâches transverses). Une infirmière différente chaque semaine est en REM toute la semaine (rotation sur les 8).', F_REM, '000000'),
    ('Repos', 'Jour de repos hebdomadaire (les CP se positionnent en semaines dédiées, même couleur le cas échéant)', F_REPOS, 'FFFFFF'),
]
r = 3
for code, desc, fill, fg in legend:
    c = lg.cell(row=r, column=1, value=code)
    c.fill, c.font, c.alignment, c.border = fill, Font(bold=True, color=fg, size=9), CENTER, BORDER
    c = lg.cell(row=r, column=2, value=desc)
    c.font = Font(size=9)
    c.alignment = Alignment(wrap_text=True, vertical='center')
    r += 1

r += 1
sections = [
    ('Besoins couverts chaque semaine', [
        'Lundi, mercredi, vendredi : 3 infirmières le matin (SM1, SM2, UASm) et 3 le soir (SA1, SA2, UASa).',
        'Mardi, jeudi, samedi : 3 infirmières postées le matin (SM1, SM2, SM3), aucun poste du soir ; le samedi s\'ajoute 1 IDE en renfort REM (4 IDE présentes).',
        'Dimanche : unité non travaillée (colonne affichée comme les samedis non travaillés).',
        'Soit 27 postes par semaine, tous couverts par la trame.',
    ]),
    ('Règles intégrées', [
        'Travail du matin ou du soir uniquement, un seul poste par jour.',
        'Pas de travail le dimanche.',
        '1 samedi sur 2 pour TOUTES les IDE, temps partiels inclus : semaines impaires = IDE 1-2-3 + IDE 7 (80 %), semaines paires = IDE 4-5-6 + IDE 8 (60 %) ; chaque IDE fait exactement 4 samedis par cycle (3 postés + 1 REM), jamais deux de suite.',
        'Le 4e samedi est tenu en REM (renfort sans horaire attitré) par l\'IDE qui sera en week-end de 3 jours la semaine suivante ; 32 samedis du cycle = 4 × 8 IDE.',
        "Vendredi soir est tenu par les infirmières qui travaillent le samedi matin ; toute infirmière qui travaille le vendredi sans faire le samedi est du matin (règle demandée).",
        'Enchaînement soir → matin le lendemain interdit, sauf vendredi soir → samedi matin (indissociable de la règle du vendredi).',
        '2 jours de repos consécutifs dont un dimanche au minimum tous les 15 jours (garantis par le bloc samedi-dimanche des semaines sans samedi travaillé).',
        'Jours de repos en semaine différents chaque semaine (4 à 6 configurations différentes par infirmière sur le cycle).',
        "Week-end de 3 jours (samedi-dimanche-lundi) pour chaque infirmière une fois par cycle : le lundi n'est pas posé, il est compensé par le samedi travaillé de la semaine suivante (5 jours consécutifs mardi-samedi pour les 100 %).",
    ]),
    ("Hypothèses et points d'attention", [
        'Chaque IDE couvre exactement ses jours contractuels : 100 % = 5 j/semaine (postes + REM), 80 % = 4 j, 60 % = 3 j.',
        "L'unité ouvre 27 postes/semaine pour une équipe de 32-34 jours contractuels hors REM : l'écart (≈ 5 à 7 journées/semaine) constitue le poste REM flottant, qui absorbera aussi les remplacements pendant les 9-10 semaines de CP annuelles (posées en semaines dédiées).",
        "Le week-end de 3 jours (sam-dim-lun) ne coûte aucun jour : le lundi n'est pas posé, l'IDE 100 % enchaîne 5 jours de travail consécutifs (mardi-samedi) la semaine suivante ; les 80 %/60 % enchaînent leurs 4/3 jours (mardi-vendredi/jeudi).",
        'Les horaires précis (heures de début/fin des phases matin/soir) restent à paramétrer selon le fonctionnement de l\'unité.',
        'Les noms IDE 1 à IDE 8 sont à remplacer par les noms réels ; le cycle est reproductible à l\'identique.',
    ]),
]
for title, items in sections:
    lg.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
    c = lg.cell(row=r, column=1, value=title)
    c.font = Font(bold=True, size=11, color='FFFFFF')
    c.fill = F_H2
    r += 1
    for it in items:
        lg.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
        c = lg.cell(row=r, column=1, value='• ' + it)
        c.font = Font(size=9, color='404040')
        c.alignment = Alignment(wrap_text=True, vertical='top')
        lg.row_dimensions[r].height = 24
        r += 1
    r += 1

out = '/workspace/trame_dialyse/Trame_dialyse_8_semaines.xlsx'
wb.save(out)
print('OK', out)
