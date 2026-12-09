from pyspark.sql import functions as F
from common import BASE, get_spark, read_bronze

spark = get_spark("02_qualite")
df = read_bronze(spark).cache()
n = df.count()
print(f"Bronze : {n} lignes | colonnes = {df.columns}")

hr = F.trim("hrmn").cast("int")
lat = F.col("lat").cast("double")
controles = {
    "Num_Acc en double": df.groupBy("Num_Acc").count().filter("count > 1"),
    "hrmn invalide (>2359 ou minutes>59)": df.filter(hr.isNull() | (hr > 2359) | (hr % 100 > 59)),
    "hrmn sans zéros de tête (<4 chiffres)": df.filter(F.length(F.trim("hrmn")) < 4),
    "lat/long manquant ou 0": df.filter(lat.isNull() | (lat == 0)),
    "dep codé sur 3 caractères": df.filter(F.length(F.trim("dep")) == 3),
    "atm manquant": df.filter(F.col("atm").isNull()),
    "col manquant": df.filter(F.col("col").isNull()),
    "adr manquante": df.filter(F.col("adr").isNull()),
}
rows = []
for nom, bad in controles.items():
    k = bad.count()
    rows.append((nom, k, round(100 * k / n, 2)))
    print(f"\n### {nom} : {k} lignes ({100 * k / n:.2f} %)")
    if k:
        bad.show(3, truncate=False)

rapport = spark.createDataFrame(rows, ["controle", "lignes", "pct"])
rapport.show(truncate=False)
rapport.coalesce(1).write.mode("overwrite").option("header", True).csv(f"{BASE}/qualite/rapport")
spark.stop()