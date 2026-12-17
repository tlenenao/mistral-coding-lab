# Mistral Coding Lab

Laboratoire Docker jetable pour évaluer un agent de développement autonome avec **Mistral Vibe CLI** et un serveur d'inférence OpenAI-compatible déjà existant.

> **État : socle initial à auditer.** Ce dépôt n'est pas encore une image validée ni une preuve de compatibilité avec votre build vLLM/Mistral Small. Le premier déploiement doit être un test contrôlé, pas une mise en production.

## Principes non négociables

- Le serveur vLLM reste externe et inchangé : aucun service vLLM dans cette stack.
- Un seul conteneur applicatif et des volumes Docker nommés ; aucun bind mount requis.
- Le dépôt Git de travail, les checkpoints, journaux et rapports restent dans le volume persistant.
- Aucun push GitHub automatique depuis le laboratoire. Git local (branches et commits) est autorisé.
- Pas de socket Docker, pas de montage de répertoires hôte, pas d'accès à l'infrastructure de production.
- Exécution CLI sans interface web ni port entrant.
- Export final de l'ensemble du laboratoire en archive compressée.
- Sessions courtes et bornées pour préserver le contexte du modèle (~16K tokens).

## Démarrage rapide

1. Dans Portainer, créer une Stack depuis ce dépôt.
2. Définir les variables décrites dans [docs/portainer.md](docs/portainer.md).
3. Déployer, puis consulter les logs du conteneur.
4. Déposer le cahier des charges dans `/data/workspace/MISSION.md` via la console du conteneur ou le mécanisme de transfert documenté.
5. Lancer le laboratoire avec `/opt/lab/bin/lab start`.
6. À la fin, lancer `/opt/lab/bin/lab export` et récupérer l'archive selon [docs/export.md](docs/export.md).

Le conteneur ne lance pas de mission sans cahier des charges explicite.

## Configuration minimale

| Variable | Rôle |
|---|---|
| `VLLM_BASE_URL` | URL complète de base, généralement terminée par `/v1` |
| `VLLM_MODEL` | Identifiant exact du modèle exposé par `/v1/models` |
| `VLLM_API_KEY` | Clé attendue par le serveur ; peut être une valeur factice si l'API n'en exige pas |
| `LAB_DURATION_HOURS` | Durée maximale : 5 ou 72 |
| `LAB_MAX_TURNS` | Limite de tours Vibe par cycle |
| `LAB_MAX_CYCLES` | Garde-fou du nombre de cycles |

Ne jamais placer de secret dans le cahier des charges, le dépôt Git ou le workspace.

## Documentation

- [Architecture et décisions](docs/architecture.md)
- [Déploiement Portainer](docs/portainer.md)
- [Sécurité et limites](docs/security.md)
- [Export et récupération](docs/export.md)
- [Mission d'audit pour Claude](docs/claude-mission.md)
- [État du projet](docs/STATUS.md)

## Documentation amont

- [Mistral Vibe CLI](https://docs.mistral.ai/vibe/code/cli)
- [Mode programmatique](https://docs.mistral.ai/vibe/code/cli/work-with-cli)
- [Configuration des providers et modèles](https://docs.mistral.ai/vibe/code/cli/configuration)
