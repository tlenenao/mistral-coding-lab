# Sécurité et limites

## Contrôles dans le Compose

- Processus non-root UID/GID 10001.
- Aucun socket Docker, montage hôte ou port entrant.
- Root filesystem en lecture seule ; volume de données explicitement monté en écriture.
- `no-new-privileges`, suppression de toutes les capabilities, limite de PID.
- Répertoires temporaires en tmpfs.
- Limites CPU et mémoire initiales à ajuster selon l'hôte.

## Limites importantes

Le conteneur a besoin d'un accès sortant pour installer Vibe, récupérer des dépendances et consulter la documentation. Docker Compose seul ne fournit pas une politique egress allowlist robuste. Il faut appliquer le filtrage réseau au niveau du réseau/pare-feu/proxy de l'infrastructure si une allowlist stricte est requise.

Un agent avec exécution shell et approbation automatique est puissant. L'isolation du conteneur réduit le périmètre d'impact mais ne remplace pas un bac à sable dédié ni un filtrage réseau. Ne pas fournir de secrets applicatifs autres que la clé vLLM nécessaire. Le workspace doit être considéré comme non fiable après exécution d'un agent.

Le Compose est un point de départ à faire auditer avant d'y confier du code ou des données sensibles.
