"""SILVER -> GOLD : schéma en étoile (faits + dimensions) + agrégat qui répond à la question."""
from common import BASE, get_spark

spark = get_spark("04_gold")
sql = spark.sql
sql("CREATE NAMESPACE IF NOT EXISTS projet.gold")

# Dimension date : générée, 1 ligne par jour entre le 1er et le dernier accident
sql("""
CREATE OR REPLACE TABLE projet.gold.dim_date USING iceberg AS
WITH bornes AS (
    SELECT min(date) AS a, max(date) AS b FROM projet.silver.accidents
),
jours AS (
    SELECT explode(sequence(a, b, INTERVAL 1 DAY)) AS d FROM bornes
)
SELECT CAST(date_format(d, 'yyyyMMdd') AS INT) AS date_key,
       d AS date_complete,
       year(d) AS annee,
       quarter(d) AS trimestre,
       month(d) AS mois,
       date_format(d, 'MMMM') AS nom_mois,
       dayofweek(d) AS jour_semaine,
       dayofweek(d) IN (1, 7) AS est_weekend
FROM jours
""")

# Dimension heure : générée, 24 lignes
sql("""
CREATE OR REPLACE TABLE projet.gold.dim_heure USING iceberg AS
WITH heures AS (
    SELECT explode(sequence(0, 23)) AS h
)
SELECT h AS heure_key,
       h AS heure,
       format_string('%02dh-%02dh', CAST(floor(h / 3) * 3 AS INT), CAST(floor(h / 3) * 3 + 3 AS INT)) AS tranche,
       (h BETWEEN 7 AND 9) OR (h BETWEEN 17 AND 19) AS heure_de_pointe
FROM heures
""")

# Dimension département : clé de substitution
sql("""
CREATE OR REPLACE TABLE projet.gold.dim_departement USING iceberg AS
WITH deps AS (
    SELECT DISTINCT dep FROM projet.silver.accidents
)
SELECT row_number() OVER (ORDER BY dep) AS dep_key, dep
FROM deps
""")

# Table de faits : grain = 1 accident
sql("""
CREATE OR REPLACE TABLE projet.gold.fact_accidents USING iceberg AS
SELECT s.num_acc,
       CAST(date_format(s.date, 'yyyyMMdd') AS INT) AS date_key,
       s.heure AS heure_key,
       d.dep_key,
       s.lum, s.atm, s.collision, s.agglomeration
FROM projet.silver.accidents s
LEFT JOIN projet.gold.dim_departement d ON d.dep <=> s.dep
""")

# Agrégat qui répond à la question, reconstruit depuis l'étoile
sql("""
CREATE OR REPLACE TABLE projet.gold.accidents_par_tranche USING iceberg AS
WITH base AS (
    SELECT h.tranche,
           CASE WHEN dd.est_weekend THEN 'week-end' ELSE 'semaine' END AS type_jour
    FROM projet.gold.fact_accidents f
    JOIN projet.gold.dim_date  dd ON dd.date_key = f.date_key
    JOIN projet.gold.dim_heure h  ON h.heure_key = f.heure_key
),
agg AS (
    SELECT tranche, type_jour, count(*) AS nb_accidents
    FROM base
    GROUP BY tranche, type_jour
)
SELECT tranche, type_jour, nb_accidents,
       round(100.0 * nb_accidents / sum(nb_accidents) OVER (PARTITION BY type_jour), 2) AS pct_du_type_jour
FROM agg
""")

# Export Parquet du résultat final (lu par DuckDB pour la vérification)
spark.table("projet.gold.accidents_par_tranche").coalesce(1) \
     .write.mode("overwrite").parquet(f"{BASE}/gold_export/accidents_par_tranche")


def v(q):
    return sql(q).collect()[0][0]


# Validation (comme dans les labs)
n_silver = v("SELECT count(*) FROM projet.silver.accidents")
n_fact = v("SELECT count(*) FROM projet.gold.fact_accidents")
n_gold = v("SELECT sum(nb_accidents) FROM projet.gold.accidents_par_tranche")
orphelins = v("""
SELECT count(*) FROM projet.gold.fact_accidents f
LEFT JOIN projet.gold.dim_date dd ON dd.date_key = f.date_key
LEFT JOIN projet.gold.dim_heure h ON h.heure_key = f.heure_key
LEFT JOIN projet.gold.dim_departement d ON d.dep_key = f.dep_key
WHERE dd.date_key IS NULL OR h.heure_key IS NULL OR d.dep_key IS NULL
""")
assert n_silver == n_fact, f"{n_silver} != {n_fact}"
assert n_silver == n_gold, f"{n_silver} != {n_gold}"
assert orphelins == 0, f"{orphelins} accidents sans ligne de dimension"

for t in ["dim_date", "dim_heure", "dim_departement", "fact_accidents", "accidents_par_tranche"]:
    n = v("SELECT count(*) FROM projet.gold." + t)
    print(f"{t:<25} {n} lignes")

sql("SELECT * FROM projet.gold.accidents_par_tranche ORDER BY type_jour, tranche").show(20)

top = sql("""
SELECT tranche, sum(nb_accidents) AS n
FROM projet.gold.accidents_par_tranche
GROUP BY tranche ORDER BY n DESC LIMIT 1
""").collect()[0]
print(f"RÉPONSE : la tranche {top['tranche']} concentre le plus d'accidents "
      f"({top['n']}, soit {100 * top['n'] / n_silver:.2f} %)")
print("VALIDATION OK : silver = fact = gold, aucune clé orpheline")
spark.stop()