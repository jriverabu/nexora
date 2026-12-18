# Sube los modelos 3D y los planos al bucket "catalog" de Supabase. Pide las claves aqui y no las guarda.
param(
    [string]$Endpoint = "https://rxyltolvqhhkpqxotdul.storage.supabase.co/storage/v1/s3",
    [string]$Region = "us-east-1",
    [string]$Bucket = "catalog"
)

$root = Split-Path -Parent $PSScriptRoot
$id = Read-Host "Access key ID de Supabase"
$secret = Read-Host "Secret access key (no se ve al pegar)" -AsSecureString

docker build -t nexora-catalog -f "$root\marketplace-cad-worker\tools\catalog-builder\Dockerfile" "$root\marketplace-cad-worker\tools"
if ($LASTEXITCODE -ne 0) { Write-Host "No se pudo construir la imagen. Revisa que Docker Desktop este abierto."; exit 1 }

$env:S3_ACCESS_KEY_ID = $id.Trim()
$env:S3_SECRET_ACCESS_KEY = (New-Object System.Net.NetworkCredential("", $secret)).Password.Trim()
$env:CATALOG_GIT_SHA = (git -C $root rev-parse --short=7 HEAD)
try {
    docker run --rm -v "$root\marketplace-cad-worker\tools\catalog-builder\sources\drones:/sources/drones:ro" `
        -e S3_ACCESS_KEY_ID -e S3_SECRET_ACCESS_KEY -e CATALOG_GIT_SHA `
        -e S3_ENDPOINT=$Endpoint -e S3_REGION=$Region -e S3_BUCKET=$Bucket `
        --entrypoint sh nexora-catalog -ec "catalog-builder build --group all --out /tmp/out --sources /sources && catalog-builder verify --out /tmp/out && catalog-builder upload --out /tmp/out"
    if ($LASTEXITCODE -eq 0) { Write-Host "Listo: los modelos quedaron subidos." } else { Write-Host "La subida fallo. Copia las ultimas lineas, sin claves, y mandalas." }
}
finally {
    Remove-Item Env:S3_ACCESS_KEY_ID, Env:S3_SECRET_ACCESS_KEY -ErrorAction SilentlyContinue
}
