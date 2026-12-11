# Trame de travail 8 semaines — équipe dialyse

Cycle de 8 semaines pour 6 IDE à 100 %, 1 IDE à 80 % et 1 IDE à 60 %.

## Contenu
- **Trame_dialyse_8_semaines.xlsx** : le document principal (feuilles « Trame 8 semaines », « Synthèse », « Légende et règles »)
- **solveur.py** : moteur de planification (génère et valide la trame)
- **gen_excel.py** : génération du fichier Excel coloré
- **trame.json** : données de la trame retenue

## Règles intégrées
- Lun/Mer/Ven : 3 matins (SM1, SM2, UASm) + 3 soirs (SA1, SA2, UASa) — Mar/Jeu/Sam : 3 matins (SM1, SM2, SM3), pas de soir — Dimanche : non travaillé.
- 1 samedi travaillé sur 2 (semaines impaires : IDE 1-2-3 ; paires : IDE 4-5-6) ; pas de samedi pour les 80 % / 60 %.
- Vendredi soir tenu par les infirmières du samedi matin ; infirmière du vendredi sans samedi = matin (règle demandée).
- 2 jours de repos consécutifs dont un dimanche, garantis au minimum tous les 15 jours.
- Jours de repos hebdomadaires différents d'une semaine à l'autre ; enchaînement soir → matin interdit (sauf ven soir → sam matin).
- REM : poste sans horaire attitré, une semaine complète par infirmière et par cycle (rotation des 8).
- Week-end de 3 jours (ven-sam-dim) pour chaque infirmière, une fois par cycle.

## Couleurs
SM1/SM2/SM3 bleu clair · SA1/SA2/UASa rose pâle · UASm orange · UASa jaune · REM vert fluo · Repos/CP vert foncé.
