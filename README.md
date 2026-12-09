# Framework Big Data — bigdata_project

## Auteurs
- VALÉRION Lucas
- BOULANGER Julien

ING4 — Promo 2028

## Prérequis
- Compte Onyxia (namespace `user-j-boulanger-ece`) avec un service `vscode-pyspark` démarré
- Profil S3 `default` configuré (script « S3 Profile Details » de la page *Stockage de données* d'Onyxia)
- Outils présents dans le service : `aws`, `kubectl`, `duckdb`, `uv`, `pyspark`, `git`
- Dépendances Python installées avec `uv` : `<À COMPLÉTER>`

## Jeu de données
- Nom : `<À COMPLÉTER>`
- URL : `<À COMPLÉTER>`
- Licence : `<À COMPLÉTER>`
- Date de téléchargement : `<À COMPLÉTER>`
- Taille : `<À COMPLÉTER>` Mo (contrainte : 1 à 5 Mo)

## Chemins S3
Bucket : `<Mettre le nom du bucket>`

| Zone | Chemin |
|---|---|
| Données brutes | `s3://user-l-valerion-ece/bronze/` |
| Données traitées (silver) | `s3://user-l-valerion-ece/silver/` |
| Jeu de données final (gold) | `s3://user-l-valerion-ece/gold/` |
