# Déploiement Portainer

## Variables à renseigner

| Variable | Exemple / consigne |
|---|---|
| `VLLM_BASE_URL` | URL joignable depuis le conteneur, avec suffixe `/v1` |
| `VLLM_MODEL` | Identifiant exact retourné par `GET /v1/models` |
| `VLLM_API_KEY` | Secret attendu par l'API (ne pas le mettre dans Git) |
| `VIBE_VERSION` | Version PyPI de `mistral-vibe` validée et épinglée |
| `LAB_DURATION_HOURS` | `5` pour le premier essai, ou `72` |
| `LAB_MAX_TURNS` | Limite de tours par session |
| `LAB_MAX_CYCLES` | Garde-fou du superviseur |

## Étapes

1. Créer une Stack depuis le dépôt GitHub.
2. Renseigner les variables dans l'interface Portainer.
3. Vérifier que le DNS et le routage du conteneur permettent de joindre le serveur vLLM externe.
4. Déployer et vérifier les logs.
5. Copier le vrai cahier des charges dans `/data/workspace/MISSION.md`.
6. Exécuter `/opt/lab/bin/lab doctor` puis `/opt/lab/bin/lab start` depuis la console du conteneur.

## Important

- Cette stack suppose un déploiement Docker Compose standard, pas un déploiement Swarm validé.
- `host.docker.internal` n'est pas garanti sous Linux : utiliser une adresse/DNS réellement routable depuis le conteneur.
- Ne pas supprimer le volume `mistral_coding_lab_data) lors d'une mise à jour ou suppression de stack.
- Le volume est nommé explicitement pour faciliter sa conservation.
- Aucun port n'est publié.
- La variable `VIBE_VERSION` est volontairement obligatoire : ne pas utiliser `latest`. Épingler une version après validation par Claude.
