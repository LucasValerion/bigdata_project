# Framework Big Data — bigdata_project

## Auteurs
- VALÉRION Lucas
- BOULANGER Julien

ING4 — Promo 2028

## Prérequis
- Compte Onyxia avec un service `vscode-pyspark` démarré
- Profil S3 `default` configuré (script « S3 Profile Details » de la page *Stockage de données* d'Onyxia)
- Outils présents dans le service : `aws`, `kubectl`, `duckdb`, `uv`, `pyspark`, `git`
- Dépendances Python installées avec `uv` : `<À COMPLÉTER>`

## Jeu de données
- Nom : `<À COMPLÉTER>`
- URL : `<À COMPLÉTER>`
- Licence : `<À COMPLÉTER>`
- Date de téléchargement : `<À COMPLÉTER>`
- Taille : `<À COMPLÉTER>` Mo (contrainte : 1 à 5 Mo)

## Problématique
`<À COMPLÉTER : 3 phrases maximum>`

## Chemins S3
Bucket : `s3://<NAMESPACE>/` — `<NAMESPACE>` est le namespace Onyxia du compte qui exécute le pipeline (de la forme `user-<identifiant>`, affiché par `echo $KUBERNETES_NAMESPACE`). `<À COMPLÉTER : namespace utilisé pour le rendu>`

| Zone | Chemin |
|---|---|
| Données brutes | `s3://<NAMESPACE>/bronze/` |
| Données traitées (silver) | `s3://<NAMESPACE>/silver/` |
| Jeu de données final (gold) | `s3://<NAMESPACE>/gold/` |

## Procédure de reproduction
1. Onyxia → Catalogue → lancer `vscode-pyspark`, l'ouvrir, puis ouvrir un terminal.
2. Configurer le profil S3 (script « S3 Profile Details ») et définir le bucket :
   ```bash
   export LAB_BUCKET_NAME="$KUBERNETES_NAMESPACE"
   aws s3 --profile default ls
   ```
3. Cloner le dépôt :
   ```bash
   git clone https://github.com/LucasValerion/bigdata_project.git && cd bigdata_project
   ```
4. Bronze (dépôt des données brutes sur S3) : `<À COMPLÉTER>`
5. Silver (nettoyage et tests qualité) : `<À COMPLÉTER>`
6. Gold (jeu de données final) : `<À COMPLÉTER>`
7. Vérification indépendante du résultat : `<À COMPLÉTER>`
