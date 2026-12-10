#!/usr/bin/env bash
# Vérification indépendante avec DuckDB : bronze (CSV) recalculé vs gold (Parquet produit par Spark)
set -euo pipefail
cd "$(dirname "$0")/.."
export LAB_BUCKET_NAME="$KUBERNETES_NAMESPACE"
eval "$(aws configure export-credentials --profile default --format env)"
EP=$(aws configure get endpoint_url --profile default || echo "https://$AWS_S3_ENDPOINT")
EP=${EP#https://}; EP=${EP#http://}; EP=${EP%/}

echo "== $(date '+%F %T') | namespace=$LAB_BUCKET_NAME | $(duckdb --version)"

# Le fichier source est en Windows-1252 : conversion en UTF-8 dans /tmp (le bronze S3 reste intact)
mkdir -p /tmp/verif
aws s3 --profile 'default' cp "s3://$LAB_BUCKET_NAME/projet/bronze/caracteristiques-2018.csv" /tmp/verif/bronze_cp1252.csv --quiet
iconv -c -f WINDOWS-1252 -t UTF-8 /tmp/verif/bronze_cp1252.csv > /tmp/verif/bronze_utf8.csv
echo "Bronze téléchargé et converti : $(wc -l < /tmp/verif/bronze_utf8.csv) lignes (en-tête compris)"

{
  echo "CREATE OR REPLACE SECRET projet_s3 (TYPE s3, KEY_ID '$AWS_ACCESS_KEY_ID', SECRET '$AWS_SECRET_ACCESS_KEY', SESSION_TOKEN '${AWS_SESSION_TOKEN:-}', ENDPOINT '$EP', REGION 'us-east-1', URL_STYLE 'path', SCOPE 's3://$LAB_BUCKET_NAME/projet');"
  echo "SET VARIABLE bucket = 's3://$LAB_BUCKET_NAME/projet';"
  echo "SET VARIABLE bronze_csv = '/tmp/verif/bronze_utf8.csv';"
  cat src/05_verify.sql
} | duckdb -bail