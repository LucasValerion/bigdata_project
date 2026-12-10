set -uo pipefail
cd "$(dirname "$0")/.."
export LAB_BUCKET_NAME="$KUBERNETES_NAMESPACE"
eval "$(aws configure export-credentials --profile default --format env)"
B="s3://$LAB_BUCKET_NAME/projet"
TIMEFORMAT='   -> %R s'
mkdir -p /tmp/bench /tmp/verif
echo "== $(date '+%F %T') | namespace=$LAB_BUCKET_NAME"

for p in 8 200; do
  echo "A. Spark bronze->silver, shuffle.partitions=$p"
  time (SHUFFLE_PARTITIONS=$p bash src/submit.sh src/03_silver.py > /tmp/bench/spark_$p.log 2>&1) \
    || echo "   ECHEC (voir /tmp/bench/spark_$p.log)"
done

echo "B. DuckDB : même agrégat par heure sur le CSV bronze (converti en UTF-8)"
if [ ! -s /tmp/verif/bronze_utf8.csv ]; then
  aws s3 --profile 'default' cp "$B/bronze/caracteristiques-2018.csv" /tmp/verif/bronze_cp1252.csv --quiet
  iconv -c -f WINDOWS-1252 -t UTF-8 /tmp/verif/bronze_cp1252.csv > /tmp/verif/bronze_utf8.csv
fi
time (duckdb -c "SELECT substr(lpad(trim(hrmn),4,'0'),1,2) AS h, count(*)
                 FROM read_csv('/tmp/verif/bronze_utf8.csv', header=true, all_varchar=true)
                 GROUP BY 1" > /tmp/bench/duckdb.log 2>&1) \
  || echo "   ECHEC (voir /tmp/bench/duckdb.log)"

echo "C. Tailles"
aws s3 --profile 'default' ls "$B/bronze/" --recursive --summarize --human-readable | tail -2
aws s3 --profile 'default' ls "$B/warehouse/silver/accidents/data/" --recursive --summarize --human-readable | tail -2
aws s3 --profile 'default' ls "$B/warehouse/silver/accidents/metadata/" --recursive --summarize --human-readable | tail -2
echo "== $(date '+%F %T') | fin des mesures"