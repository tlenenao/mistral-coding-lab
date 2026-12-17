# Export et récupération

## Création de l'archive

Depuis la console du conteneur :

```sh
/opt/lab/bin/lab export
```

L'archive est écrite dans `/data/reports/mistral-coding-lab-<UTC>.tar.gz`. Elle contient workspace, état, logs, rapports et configuration/état Vibe. Vérifier son contenu avant partage : elle peut inclure du code privé et des traces d'exécution.

## Récupération

Le volume nommé est persistant, mais Portainer ne garantit pas une fonction universelle de téléchargement direct du contenu d'un volume. Selon la version et les droits Portainer, utiliser la console/outil de fichiers du conteneur pour récupérer l'archive, ou créer temporairement un mécanisme d'export contrôlé après validation par l'administrateur.

Ne pas publier un port HTTP d'export sans authentification. Ne pas ajouter un conteneur de sauvegarde ou un bind mount hôte pour contourner cette étape sans décision explicite.

## Conservation

Ne pas supprimer `mistral_coding_lab_data` au redéploiement. Un arrêt ou un remplacement du conteneur ne doit pas effacer le volume.
