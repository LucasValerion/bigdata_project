
set -euo pipefail
cd "$(dirname "$0")/.."
export LAB_BUCKET_NAME="$KUBERNETES_NAMESPACE"
S3_ENDPOINT_URL=$(aws configure get endpoint_url --profile default || echo "https://$AWS_S3_ENDPOINT")
REGION=$(aws configure get region --profile default || echo us-east-1)
echo "== $(date '+%F %T') | namespace=$LAB_BUCKET_NAME | ingestion bronze"

kubectl delete job ingest-bronze --ignore-not-found
kubectl create configmap projet-s3-config \
  --from-literal=AWS_ENDPOINT_URL="$S3_ENDPOINT_URL" \
  --from-literal=AWS_DEFAULT_REGION="$REGION" \
  --from-literal=LAB_BUCKET_NAME="$LAB_BUCKET_NAME" \
  --dry-run=client -o yaml | kubectl apply -f -
aws configure export-credentials --profile 'default' --format env-no-export \
  | grep -E '^AWS_(ACCESS_KEY_ID|SECRET_ACCESS_KEY|SESSION_TOKEN)=' > /tmp/s3.env
kubectl create secret generic projet-s3-credentials --from-env-file=/tmp/s3.env \
  --dry-run=client -o yaml | kubectl apply -f -
rm -f /tmp/s3.env

kubectl apply -f k8s/job-ingest-bronze.yaml
kubectl wait --for=condition=complete job/ingest-bronze --timeout=300s
kubectl logs job/ingest-bronze --all-containers=true
aws s3 --profile 'default' ls "s3://$LAB_BUCKET_NAME/projet/bronze/"