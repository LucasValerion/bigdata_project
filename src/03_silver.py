import time
from pyspark.sql import functions as F
from common import get_spark, read_bronze

t0 = time.time()
spark = get_spark("03_silver")
bronze = read_bronze(spark)
n0 = bronze.count()

hhmm = F.lpad(F.trim("hrmn"), 4, "0")
an = F.col("an").cast("int")
dep = F.trim("dep")
silver = (
    bronze.dropDuplicates(["Num_Acc"])
    .withColumn("heure", hhmm.substr(1, 2).cast("int"))
    .withColumn("minute", hhmm.substr(3, 2).cast("int"))
    .filter(F.col("heure").between(0, 23) & F.col("minute").between(0, 59))
    .withColumn("annee", F.when(an < 100, an + 2000).otherwise(an))
    .withColumn("date", F.expr("make_date(annee, cast(mois as int), cast(jour as int))"))
    .filter(F.col("date").isNotNull())
    .withColumn("dep", F.when(dep == "201", "2A").when(dep == "202", "2B")
                .when((F.length(dep) == 3) & dep.endswith("0") & ~dep.startswith("97"), dep.substr(1, 2))
                .otherwise(dep))
    .select(
        F.col("Num_Acc").alias("num_acc"),
        "date", "annee",
        F.col("mois").cast("int").alias("mois"),
        F.col("jour").cast("int").alias("jour"),
        "heure", "minute", "dep",
        F.trim("com").alias("com"),
        F.col("lum").cast("int").alias("lum"),
        F.col("agg").cast("int").alias("agglomeration"),
        F.col("int").cast("int").alias("intersection"),
        F.col("atm").cast("int").alias("atm"),
        F.col("col").cast("int").alias("collision"),
        F.col("lat").cast("double").alias("lat"),
        F.col("long").cast("double").alias("long"),
    )
)

spark.sql("CREATE NAMESPACE IF NOT EXISTS projet.silver")
silver.writeTo("projet.silver.accidents").partitionedBy(F.col("mois")).createOrReplace()

n1 = spark.table("projet.silver.accidents").count()
print(f"BRONZE = {n0} lignes | SILVER = {n1} lignes | écartées = {n0 - n1}")
spark.sql("SELECT snapshot_id, operation, committed_at FROM projet.silver.accidents.snapshots").show(truncate=False)
spark.sql("SELECT file_path, record_count, file_size_in_bytes FROM projet.silver.accidents.files").show(5, truncate=False)
print(f"Durée : {time.time() - t0:.1f} s")
spark.stop()