set -euo pipefail
spark-submit --master 'local[*]' \
  --packages org.apache.iceberg:iceberg-spark-runtime-4.1_2.13:1.11.0 "$@"