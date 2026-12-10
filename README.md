# Framework Big Data — bigdata_project

## Auteurs
- VALÉRION Lucas
- BOULANGER Julien

ING4 - Groupe 04 - Promo 2028 

## Prérequis
- Compte Onyxia avec un service `vscode-pyspark` lancé avec : image personnalisée `inseefrlab/onyxia-vscode-pyspark:py3.13.15-spark4.1.1` (Python 3.13.15, Spark 4.1.1), rôle Kubernetes `admin` (nécessaire pour créer le Job Kubernetes), CPU 2000m, mémoire 2500Mi minimum.
- Profil S3 `default` configuré par Onyxia (le service le fournit au démarrage).
- Outils déjà présents dans l'image : `git`, `aws`, `kubectl`, `spark-submit`, `duckdb`, `iconv`. Aucun environnement virtuel ni de `pip install` : rien à installer.
- Accès Internet : le Job Kubernetes télécharge le CSV sur data.gouv.fr, et Spark télécharge au premier lancement le paquet `iceberg-spark-runtime-4.1_2.13:1.11.0` depuis Maven Central.

## Jeu de données
- **Nom** : Bases de données annuelles des accidents corporels de la circulation routière — fichier *Caractéristiques 2018* (fichier BAAC, ONISR / ministère de l'Intérieur).
- **URL** : https://static.data.gouv.fr/resources/base-de-donnees-accidents-corporels-de-la-circulation/20191014-111741/caracteristiques-2018.csv (page du jeu de données : https://www.data.gouv.fr/datasets/53698f4ca3a729239d2036df/)
- **Licence** : Licence Ouverte / Open Licence
- **Date de téléchargement** : 9 décembre 2026
- **Taille** : 4,4 Mio (57 783 lignes), CSV encodé en Windows-1252

## Problématique
Quelle tranche horaire concentre le plus d'accidents corporels en France en 2018 ? La répartition diffère-t-elle entre semaine et week-end ? Le résultat est calculé avec Spark (Iceberg, schéma en étoile), puis recalculé de façon indépendante avec DuckDB.

## Chemins S3
Les scripts utilisent le bucket de l'utilisateur qui les lance (`$KUBERNETES_NAMESPACE`). Chemins du run de référence (bucket `user-j-boulanger-ece`) :

| Couche | Chemin |
|---|---|
| Brut (bronze) | `s3://user-j-boulanger-ece/projet/bronze/caracteristiques-2018.csv` |
| Traité (silver, Iceberg/Parquet) | `s3://user-j-boulanger-ece/projet/warehouse/silver/accidents/` |
| Traité (gold, Iceberg/Parquet) | `s3://user-j-boulanger-ece/projet/warehouse/gold/` |
| Export du résultat (Parquet) | `s3://user-j-boulanger-ece/projet/gold_export/accidents_par_tranche/` |

Le pipeline a aussi été exécuté dans le bucket `user-l-valerion-ece`, avec la même arborescence.

## Procédure de reproduction
Dans le terminal du service Onyxia :
1. `cd /home/onyxia/work && git clone https://github.com/LucasValerion/bigdata_project.git && cd bigdata_project` (ou se placer dans le répertoire souhaité)
2. `aws s3 --profile default ls` (vérifie que les identifiants S3 fonctionnent)
3. Ingestion bronze (Job Kubernetes, `k8s/job-ingest-bronze.yaml`) : `bash src/01_ingest.sh`
4. Contrôles qualité : `bash src/submit.sh src/02_quality.py`
5. Silver : `bash src/submit.sh src/03_silver.py`
6. Gold (schéma en étoile) : `bash src/submit.sh src/04_gold_star.py`
7. Vérification indépendante avec DuckDB : `bash src/05_verify.sh`
8. Mesures de performance (alternatives) : `bash src/06_benchmark.sh`

Reprise : si une commande échoue avec `ExpiredToken`, supprimer puis relancer le service Onyxia, refaire les étapes 1 et 2, puis relancer l'étape en échec. Les captures de preuve sont dans `evidence/`.
