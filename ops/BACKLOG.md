# Call Path Notes backlog (Astra study v2, 20/12/2026)

Subjects ready to script. The producer takes the first subject with an empty `Script` column in the series it needs (rotate series: no two videos of one day from the same series), writes the script, then fills `Script` with the video id in the same commit. Add new subjects at the end of a series (viewer questions and comments first). Problem / solution / saveable columns are notes in French; scripts stay in English.

Series letters: A Change without breaking (A01 = 008-friday-change), B From test to production, C Let the business change it safely, D See it before the customer does, E What a call really costs, F Broken customer journeys.


## Series A — Change without breaking

| Ref | Title | Hook (first 2 s) | Problem | Solution | Saveable | Script |
|---|---|---|---|---|---|---|
| A02 | How to Test a Shared Greeting Safely | Three lines. One bad greeting. | Message utilisé par plusieurs parcours | Isoler la copie et vérifier tous les consommateurs | Checklist de test en trois étapes | 009-shared-greeting |
| A03 | Who Changed the Greeting? | Nobody remembers the edit. | Modification sans origine identifiable | Journaliser auteur, heure, objet et différence | Modèle de journal à quatre champs | 017-greeting-log |
| A04 | Review the Change, Not the Whole Flow | Spot the difference. | Revue trop longue et superficielle | Comparer les versions et les branches modifiées | Grille de revue des différences | 020-diff-review |
| A05 | The Hidden Dependencies of One Queue | One queue. Five dependencies. | Impact indirect d'une suppression | Recenser les parcours consommateurs | Carte des dépendances | 021-queue-dependencies |
| A06 | Could You Roll Back This Change? | Your rollback fails. | Retour arrière non préparé | Conserver et tester la version précédente | Checklist de retour arrière | 022-rollback-test |
| A07 | Is Your Contact Center Backup Usable? | The backup won't restore. | Sauvegarde incomplète | Restaurer dans un environnement isolé | Fiche de preuve de restauration | 023-backup-restore |
| A08 | When Two Admins Edit the Same Flow | Your change just disappeared. | Écrasement concurrent | Contrôler la version avant publication | Règle de comparaison de version | 024-concurrent-edit |
| A09 | The Emergency Change Nobody Documented | An urgent edit. No record. | Intervention urgente devenue invisible | Capturer le minimum et programmer la revue | Formulaire d'urgence | 025-emergency-change |
| A10 | Can You Explain Yesterday's Configuration? | What changed yesterday? | Difficulté à reconstituer un état | Relier inventaire, versions et journal | Modèle de comparaison quotidienne | 026-yesterday-config |
| A11 | When Is a Change Really Finished? | Published. Still broken. | Clôture trop précoce | Valider le parcours et les indicateurs après changement | Critères de clôture | 027-change-done |

## Series B — From test to production

| Ref | Title | Hook (first 2 s) | Problem | Solution | Saveable | Script |
|---|---|---|---|---|---|---|
| B01 | Why Sales Calls Reach Billing | Billing answers sales calls. | Mauvaise correspondance de file | Vérifier les destinations réelles | Tableau choix, attendu, obtenu | 010-queue-map |
| B02 | What Happens When Nobody Presses a Key? | Nobody pressed anything. | Branche d'absence de saisie oubliée | Tester silence, erreur et abandon | Matrice des entrées | 015-no-input |
| B03 | Same Queue Name, Different Destination | Same name. Wrong queue. | Homonymes entre environnements | Maintenir les correspondances approuvées | Tableau des identifiants | 032-same-queue-name |
| B04 | The Missing File That Breaks a Menu | The greeting is silent. | Ressource absente à l'import | Vérifier chaque dépendance avant promotion | Inventaire des ressources | 033-missing-prompt |
| B05 | Your Test Called a Real Customer | That was a real number. | Destination réelle accessible en test | Remplacer les destinations par des ressources isolées | Checklist d'isolation | 034-test-real-number |
| B06 | Build a Contact Center Smoke Test | Can five calls find it? | Absence de jeu de tests reproductible | Définir cinq parcours représentatifs | Catalogue d'appels de référence | 035-smoke-test |
| B07 | Your Approved Version Is Already Outdated | Production changed overnight. | Dérive après validation | Recomparer l'état de référence avant livraison | Règle d'arrêt sur dérive | 036-config-drift |
| B08 | The Integration Missing in Production | The menu works. Then silence. | Intégration indisponible | Vérifier les dépendances et la branche de secours | Fiche de contrôle d'intégration | 037-missing-integration |
| B09 | Half a Release Can Be Worse | Only half went live. | Promotion partielle incohérente | Identifier les unités dépendantes à livrer ensemble | Carte du lot de livraison | 038-half-release |
| B10 | The First Call After Deployment | Who makes the first call? | Absence de recette après livraison | Exécuter un parcours autorisé et vérifier le résultat | Fiche de recette post-livraison | 039-first-call |

## Series C — Let the business change it safely

| Ref | Title | Hook (first 2 s) | Problem | Solution | Saveable | Script |
|---|---|---|---|---|---|---|
| C01 | Why Friday Closed the Line on Monday | Closed again on Monday? | Modification récurrente involontaire | Employer une exception datée | Test avant, pendant, après | 011-holiday-hours |
| C02 | Whose Noon Is It? | Two offices. One noon. | Fuseaux horaires confondus | Définir le fuseau de chaque règle | Tableau heure locale et référence | 016-time-zone |
| C03 | The Emergency Message That Never Ended | Yesterday's warning is playing. | Annonce temporaire persistante | Prévoir une date d'expiration | Checklist de durée de validité | 044-message-expiry |
| C04 | Listen Before You Publish | Did you hear that mistake? | Prononciation ou contenu incorrect | Préécouter et faire confirmer le message | Grille de validation audio | 045-prompt-preview |
| C05 | Who Should Change Opening Hours? | Everyone has admin access. | Droits excessifs | Limiter les objets et actions par rôle | Matrice rôle et autorisation | 046-edit-rights |
| C06 | The Empty Cell That Misroutes Calls | One empty cell. | Valeur absente dans une table | Valider valeurs obligatoires et cas par défaut | Contrôle de table | 047-empty-cell |
| C07 | One Spreadsheet, Fifty Wrong Routes | Fifty rows changed. | Modification en masse trop large | Prévisualiser les différences et échantillonner | Checklist d'import | 048-bulk-import |
| C08 | Which Changes Need Approval? | Should this need approval? | Processus identique pour tous les risques | Classer les changements par impact | Matrice risque et validation | 049-approval-levels |
| C09 | Undo Yesterday's Business Update | Bring yesterday back. | Mauvaise correction manuelle | Conserver la valeur précédente et tester sa remise en place | Fiche de restauration métier | 050-undo-update |
| C10 | Who Owns This Phone Number? | Nobody owns this line. | Responsabilité ambiguë | Définir propriétaire, suppléant et validateur | Registre de propriété | 051-line-owner |

## Series D — See it before the customer does

| Ref | Title | Hook (first 2 s) | Problem | Solution | Saveable | Script |
|---|---|---|---|---|---|---|
| D01 | Which Callback Is Due First? | Which callback comes first? | Urgence masquée par l'ordre d'arrivée | Comparer la marge restante | Formule échéance moins maintenant | 012-callback-window |
| D02 | Three Calls, One Callback Request | Three attempts. One request. | Confusion entre demandes et tentatives | Regrouper les essais par demande | Tableau des statuts | 056-callback-attempts |
| D03 | The Average Wait Is Hiding Something | Average wait looks fine. | Attente extrême invisible | Comparer moyenne et plus ancienne attente | Duo d'indicateurs | 057-oldest-wait |
| D04 | Zero Calls Can Be an Incident | Nobody called today. | Chute de trafic interprétée comme du calme | Comparer le trafic au comportement attendu | Fiche de détection d'anomalie | 058-zero-calls |
| D05 | Your Agents Are Online but Unreachable | Online. Still unavailable. | Présence différente de l'éligibilité | Vérifier état, compétences et affectation | Checklist de couverture | 059-online-unreachable |
| D06 | Can Customers Actually Reach You? | The dashboard is green. | Supervision limitée aux composants | Tester périodiquement un parcours autorisé | Scénario de test de bout en bout | 060-test-call |
| D07 | Detect a Menu Loop Before Complaints | Same menu. Fourth visit. | Boucle non détectée | Compter les passages répétés par contact | Règle de détection de répétition | 061-menu-loop |
| D08 | The Right Queue, the Wrong Language | Wrong language again. | Erreur de sélection linguistique | Tester langue, message et destination | Matrice multilingue | 062-wrong-language |
| D09 | Why Nobody Responds to Alerts | Another hundred alerts. | Fatigue des alertes | Associer condition, responsable et action | Modèle d'alerte exploitable | 063-alert-fatigue |
| D10 | Is the Incident Really Over? | Green again. Are we sure? | Rétablissement déclaré trop vite | Vérifier parcours, trafic et demandes restantes | Checklist de rétablissement | 064-incident-over |

## Series E — What a call really costs

| Ref | Title | Hook (first 2 s) | Problem | Solution | Saveable | Script |
|---|---|---|---|---|---|---|
| E01 | Cheaper Calls, Costlier Resolutions | Cheaper calls. Costlier fixes. | Mauvais indicateur économique | Comparer coût par appel et par résolution | Deux formules | 013-resolution-cost |
| E02 | What Happens When a Case Reopens? | Closed. Then reopened. | Résolution comptée plusieurs fois | Définir une règle de réouverture | Convention de décompte | 068-reopened-case |
| E03 | What Thirty Extra Seconds Add Up To | Just thirty seconds? | Temps cumulé ignoré | Multiplier durée inutile et volume | Calculateur de minutes | 069-thirty-seconds |
| E04 | The Cost of One Extra Transfer | Another transfer. Another wait. | Temps supplémentaire lié aux transferts | Séparer attente, traitement et consultation | Tableau des composants du temps | 070-extra-transfer |
| E05 | The Price of Calling Twice | Same issue. Two calls. | Contacts répétés invisibles | Regrouper les appels par motif et dossier | Taux de répétition | 071-calling-twice |
| E06 | How Much Does a Failed Callback Cost? | Nobody picked up. | Tentatives infructueuses mal mesurées | Isoler les ressources consommées par tentative | Fiche de coût par tentative | 072-failed-callback |
| E07 | Do You Need Every Minute Transcribed? | Every minute gets processed. | Volume de transcription mal compris | Mesurer volumes et besoins de traitement | Tableau volume, usage et coût | 073-transcription-volume |
| E08 | What Are Old Recordings Costing You? | Still storing last year? | Croissance du stockage | Comparer volumes, durées et règles de conservation applicables | Inventaire du stockage | 074-old-recordings |
| E09 | Who Pays for Shared Contact Center Costs? | Whose bill is this? | Coûts communs non attribués | Séparer coûts directs et indirects | Modèle d'allocation | 075-shared-costs |
| E10 | Read Your Contact Center Bill Backwards | The bill went up. Why? | Hausse de facture inexpliquée | Décomposer volume, prix et périmètre | Tableau de réconciliation | 076-bill-backwards |

## Series F — Broken customer journeys

| Ref | Title | Hook (first 2 s) | Problem | Solution | Saveable | Script |
|---|---|---|---|---|---|---|
| F01 | Your Two-Minute Wait Took Twenty | Two minutes? Really? | Estimation d'attente imprécise | Comparer annonces et attentes observées | Tableau d'écart d'estimation | 014-hold-estimate |
| F02 | Why Transfers Lose Your Story | Start again, please. | Contexte perdu entre conseillers | Vérifier les champs transmis | Checklist de transfert | 079-transfer-context |
| F03 | Why Did the Bot Change Languages? | Wrong language. Again. | Préférence linguistique perdue | Suivre la valeur à chaque étape | Test de persistance de langue | 080-language-switch |
| F04 | One Missing Word Changed the Meaning | It missed one word. | Erreur critique de transcription | Comparer les mots sensibles à l'audio autorisé | Grille de vérification sémantique | 081-transcript-word |
| F05 | The Summary Forgot the Promise | Where's the promised refund? | Engagement absent du résumé | Comparer action, responsable et échéance | Modèle de résumé | 082-summary-promise |
| F06 | Every Agent Passed. Customers Disagreed. | Perfect score. Unhappy callers. | Grille qualité incomplète | Ajouter des critères de résultat | Grille qualité orientée résolution | 083-quality-score |
| F07 | Why You Verify Yourself Twice | I already did that. | Répétition d'identification mal expliquée | Contrôler le contexte transmis et les exigences restantes | Carte des étapes de vérification | 084-double-verification |
| F08 | Your Complaint Became a Sales Request | That's not why I called. | Motif mal classé | Comparer motif initial et résultat final | Tableau de confusion des motifs | 085-reason-code |
| F09 | Why Your Ticket Closed Too Early | Closed without a fix. | Fermeture administrative prématurée | Définir une preuve de résolution | Critères de fermeture | 086-ticket-closed |
| F10 | Did the Customer Actually Get Help? | Was it really solved? | Mesure limitée à la prise en charge | Examiner résultat et contacts ultérieurs | Fiche de résolution de bout en bout | 087-real-resolution |
