Param(
  [string]$ProjectId = $Env:GOOGLE_CLOUD_PROJECT,
  [string]$Region = "us-central1",
  [string]$ServiceName = "tattvya-ai-api",
  [string]$ImageTag = "tattvya-ai-api:latest"
)

Write-Host "Building local image..."
docker build -t $ImageTag . || exit 1

Write-Host "Configuring gcloud project $ProjectId";
gcloud config set project $ProjectId || exit 1

$registry="gcr.io/$ProjectId/tattvya-ai-api"
Write-Host "Tagging image as $registry";
docker tag $ImageTag $registry || exit 1

Write-Host "Pushing image to registry";
docker push $registry || exit 1

Write-Host "Deploying to Cloud Run (FastAPI)";
gcloud run deploy $ServiceName `
  --image $registry `
  --region $Region `
  --platform managed `
  --allow-unauthenticated `
  --set-env-vars GEMINI_API_KEY=$Env:GEMINI_API_KEY || exit 1

Write-Host "Deployment complete. Retrieve URL:";
gcloud run services describe $ServiceName --region $Region --format "value(status.url)"
