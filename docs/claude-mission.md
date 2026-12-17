# Mission Claude — audit critique et essai réel du Mistral Coding Lab

Tu es chargé d'auditer ce dépôt sans complaisance, puis de proposer et réaliser un essai contrôlé avec l'accord de l'utilisateur.

## Règle de conduite

Ne considère pas les choix existants comme validés. Tu dois mesurer leurs impacts, vérifier les mécanismes réels et distinguer :
- ce qui est confirmé par documentation officielle ;
- ce qui est confirmé par inspection du code ;
- ce qui est confirmé uniquement par un test réel ;
- ce qui reste une hypothèse ou un risque.

Ne réécris pas silencieusement l'architecture. Présente les arbitrages, leurs conséquences, les options et ta recommandation. L'utilisateur prendra les décisions structurantes avec toi.

## Phase 1 — audit du dépôt

1. Lire l'intégralité du dépôt.
2. Vérifier les versions actuelles de Docker Compose, Python, uv, Mistral Vibe CLI et les options CLI utilisées.
3. Valider la syntaxe Compose, les permissions UID/GID, les chemins en lecture seule, tmpfs, volumes et comportement Portainer.
4. Auditer le superviseur Python : reprise, arrêt propre, marqueur d'arrêt, timeout, processus enfant, journalisation, états corrompus, idempotence et concurrence.
5. Vérifier le format de sortie JSON de Vibe et la façon de mesurer les tokens, durées et erreurs.
6. Vérifier la configuration provider OpenAI-compatible avec un modèle nommé par l'utilisateur et un endpoint vLLM externe.
7. Vérifier la prise en charge du tool calling par le modèle exact, les schémas d'outils, les réponses malformées, les appels shell et la qualité des modifications.
8. Examiner les limites de sécurité : exécution shell auto-approuvée, accès réseau, lecture hors workspace, exfiltration potentielle, secrets, privilèges du conteneur.
9. Vérifier que l'export est réellement récupérable via l'interface Portainer utilisée.
10. Lister les défauts bloquants, importants et mineurs.

## Phase 2 — propositions et décisions

Fournir un rapport d'audit avec :
- constat ;
- preuve ou méthode de vérification ;
- impact utilisateur / exploitation ;
- niveau de risque ;
- alternatives ;
- recommandation ;
- décision requise de l'utilisateur.

Ne pas lancer de déploiement réel avant d'avoir signalé les points bloquants et obtenu l'accord sur les changements qui modifient les contraintes initiales.

## Phase 3 — corrections

Après décision :
- corriger le dépôt ;
- ajouter des tests automatisés ;
- valider `docker compose config` et construire l'image ;
- vérifier le fonctionnement sans vLLM local dans la stack ;
- ne jamais modifier le serveur vLLM externe ;
- ne jamais ajouter un bind mount hôte, socket Docker ou port entrant sans accord explicite.

## Phase 4 — déploiement et essai de 5 heures

Avec autorisation explicite :
1. Déployer la stack dans Portainer.
2. Confirmer la connectivité API et le modèle exact via `/v1/models`.
3. Tester une session courte puis un cycle complet.
4. Vérifier commits locaux, tests, checkpoint et reprise.
5. Exécuter un essai de 5 heures avec un cahier des charges de test convenu.
6. Surveiller les ressources du conteneur, les logs, les erreurs API, latences, usage tokens si disponible, nombre de cycles, tâches achevées, tests et régressions.
7. Ne pas interpréter l'absence de crash comme une preuve de qualité logicielle.

## Phase 5 — rapport final

Écrire `reports/TEST-5H.md` avec :
- environnement et versions exactes ;
- configuration non secrète ;
- chronologie ;
- sessions et tours ;
- tâches terminées / abandonnées ;
- commits et état Git ;
- tests réussis / échoués ;
- latence, tokens et débit si les données sont exposées ;
- erreurs tool calling et erreurs API ;
- consommation CPU/RAM/disque observée ;
- incidents, reprises et perte éventuelle de travail ;
- qualité du code et écarts aux critères d'acceptation ;
- limites de mesure ;
- conclusion argumentée et recommandations.

## Multi-agent et Superpowers

Ne présume pas que quatre agents simultanés améliorent le résultat. Mesurer d'abord le mono-agent. Ensuite, si le modèle et Vibe le permettent réellement, comparer 1, 2 puis 3 agents, en évitant les écritures concurrentes sur le même arbre (worktrees isolés si validés).

Évaluer les rôles architecte (lecture seule), développeur (écriture), QA (tests) et reviewer (lecture seule). Étudier Superpowers comme méthode/skills chargés à la demande ; vérifier les compatibilités et les licences avant installation. Ne pas ajouter LangGraph, CrewAI, Redis ou une base vectorielle sans preuve de nécessité.

## Interdictions

- Aucun push distant automatique.
- Aucune opération sur la production ou l'infrastructure externe.
- Aucune modification du serveur vLLM.
- Aucun secret dans Git, logs, rapport ou prompt.
- Aucun déploiement ni test long sans autorisation explicite de l'utilisateur.
