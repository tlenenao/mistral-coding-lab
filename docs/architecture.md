# Architecture

## Vue d'ensemble

```text
Portainer Stack
  └── coding-lab (unique conteneur)
        ├── Python supervisor (cycles bornés)
        ├── Mistral Vibe CLI (une session à la fois au départ)
        └── /data (volume Docker nommé persistant)
              ├── workspace/   projet et dépôt Git local
              ├── state/       progression, décisions, état de reprise
              ├── logs/        logs de cycles
              ├── reports/     rapport et archive finale
              └── vibe/        configuration et état Vibe
                       │
                       └── HTTP OpenAI-compatible
                             vLLM externe existant (inchangé)
```

## Pourquoi Vibe

La CLI Vibe documente un mode programmatique `--prompt-file`, `--max-turns`, `--output json` et une configuration provider OpenAI-compatible. Le superviseur lance des sessions indépendantes afin de limiter la dérive du contexte. Références : documentation Mistral liée dans le README.

## Configuration provider

Le fichier `/data/vibe/config.toml` est généré au démarrage depuis les variables d'environnement. Le provider utilise `api_base`, `api_key_env_var`, `api_style = "openai"`, `backend = "generic"`. Le modèle exact est injecté comme identifiant exposé par l'API.

Le serveur vLLM doit renvoyer les usages de tokens dans les réponses en streaming (`stream_options.include_usage`) pour que Vibe mesure correctement la consommation. À valider sur le serveur existant, sans le modifier.

## Supervision

- Une session Vibe séquentielle au départ ; concurrence multi-agent désactivée par défaut.
- Une tâche bornée par session, maximum de tours et timeout.
- État écrit sur volume après chaque cycle.
- Logs séparés par cycle et fichier JSONL de métriques.
- Durées autorisées : 5 h et 72 h.
- Aucun démarrage de mission sans `workspace/MISSION.md`.

## Éléments à valider avant généralisation

1. Version exacte de Vibe et disponibilité des options CLI dans cette version.
2. Syntaxe/config TOML, modèle, endpoint, auth et streaming avec votre build vLLM.
3. Besoin de compatibilité tool calling et comportement réel des outils shell/fichiers.
4. Limites de mémoire/CPU/disque adaptées au nœud Portainer.
5. Persistance du processus après redéploiement et récupération après arrêt brutal.
6. Politique réseau sortante effective au niveau de l'infrastructure.
7. Export de volume et procédure de récupération depuis Portainer.
8. Le mécanisme de reprise doit être testé : le superviseur actuel est un squelette et le marqueur STOP est à finaliser.

## Multi-agent

Les rôles architecte, développeur, QA et reviewer restent une cible d'évaluation, pas une promesse déjà implémentée. Mesurer d'abord le mode mono-agent. N'activer plusieurs sessions qu'après validation du tool calling, de l'isolation des espaces de travail et du coût en contexte.
