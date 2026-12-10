SET TimeZone = 'UTC';

CREATE TEMP TABLE bronze AS
SELECT * FROM read_csv(getvariable('bronze_csv'),
                       header = true, delim = ',', all_varchar = true);

CREATE TEMP TABLE duck AS
WITH dedup AS (
    SELECT DISTINCT ON (Num_Acc) * FROM bronze ORDER BY Num_Acc
), parsed AS (
    SELECT lpad(trim(hrmn), 4, '0') AS hhmm,
           TRY_CAST(an AS INTEGER) AS an_i,
           TRY_CAST(mois AS INTEGER) AS mois_i,
           TRY_CAST(jour AS INTEGER) AS jour_i
    FROM dedup
), typed AS (
    SELECT TRY_CAST(substr(hhmm, 1, 2) AS INTEGER) AS heure,
           TRY_CAST(substr(hhmm, 3, 2) AS INTEGER) AS minute,
           TRY_CAST(printf('%04d-%02d-%02d',
                           CASE WHEN an_i < 100 THEN an_i + 2000 ELSE an_i END,
                           mois_i, jour_i) AS DATE) AS d
    FROM parsed
)
SELECT printf('%02dh-%02dh', (heure // 3) * 3, (heure // 3) * 3 + 3) AS tranche,
       CASE WHEN isodow(d) IN (6, 7) THEN 'week-end' ELSE 'semaine' END AS type_jour,
       count(*) AS nb_duckdb
FROM typed
WHERE heure BETWEEN 0 AND 23 AND minute BETWEEN 0 AND 59 AND d IS NOT NULL
GROUP BY ALL;

CREATE TEMP TABLE spark AS
SELECT tranche, type_jour, nb_accidents AS nb_spark
FROM read_parquet(getvariable('bucket') || '/gold_export/accidents_par_tranche/*.parquet');

CREATE TEMP TABLE cmp AS
SELECT tranche, type_jour, nb_duckdb, nb_spark, nb_duckdb = nb_spark AS ok
FROM duck FULL JOIN spark USING (tranche, type_jour);

SELECT * FROM cmp ORDER BY type_jour, tranche;
SELECT CASE WHEN (SELECT count(*) FROM cmp WHERE ok IS NOT TRUE) = 0
            THEN 'VERIFICATION OK : DuckDB et Spark identiques'
            ELSE error('ECARTS entre DuckDB et Spark') END AS resultat;