# Instala y levanta Nexora desde cero con Docker. Uso:  .\setup.ps1
# Puertos ocupados:  .\setup.ps1 -FrontendPort 3100 -MinioPort 9300
param(
    [int]$FrontendPort = 3000,
    [int]$BackendPort = 8000,
    [int]$PostgresPort = 5432,
    [int]$MinioPort = 9000,
    [int]$MinioConsolePort = 9001,
    [int]$MailUiPort = 8025,
    [int]$MailSmtpPort = 1025,
    [string]$AdminEmail = "admin@example.com",
    [string]$Project = "nexora"
)
$ErrorActionPreference = "Stop"
$compose = Join-Path $PSScriptRoot "marketplace-platform\compose"
$examples = Join-Path $PSScriptRoot "marketplace-platform\env-examples"

docker info --format "{{.ServerVersion}}" | Out-Null
if ($LASTEXITCODE -ne 0) { throw "Docker no responde. Abre Docker Desktop y vuelve a ejecutar." }

function New-Secret([int]$Bytes = 24) {
    $buffer = New-Object byte[] $Bytes
    [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($buffer)
    return -join ($buffer | ForEach-Object { $_.ToString("x2") })
}

function Write-EnvFile($Path, $Lines) {
    [IO.File]::WriteAllText($Path, (($Lines -join "`n") + "`n"), (New-Object Text.UTF8Encoding($false)))
}

function Set-Values($Source, $Target, $Values) {
    $lines = Get-Content $Source -Encoding UTF8 | ForEach-Object {
        $line = $_
        foreach ($key in $Values.Keys) {
            if ($line -match "^$key=") { $line = "$key=$($Values[$key])" }
        }
        $line
    }
    Write-EnvFile $Target $lines
}

$envFile = Join-Path $compose ".env"
if (Test-Path $envFile) {
    Write-Host "Ya existe compose\.env: se conservan las claves y puertos actuales."
}
else {
    $dbPassword = New-Secret
    $workerKey = New-Secret
    New-Item -ItemType Directory -Force (Join-Path $compose "env") | Out-Null
    Write-EnvFile $envFile @(
        "POSTGRES_PASSWORD=$dbPassword",
        "PROXY_SHARED_SECRET=$(New-Secret)",
        "SEED_ADMIN_PASSWORD=$(New-Secret 12)",
        "ONDEMAND_API_KEY=$(New-Secret)",
        "FRONTEND_ORIGIN=http://localhost:$FrontendPort",
        "FRONTEND_HOST_PORT=$FrontendPort",
        "BACKEND_HOST_PORT=$BackendPort",
        "POSTGRES_HOST_PORT=$PostgresPort",
        "MINIO_API_PORT=$MinioPort",
        "MINIO_CONSOLE_PORT=$MinioConsolePort",
        "MAILPIT_UI_PORT=$MailUiPort",
        "MAILPIT_SMTP_PORT=$MailSmtpPort"
    )
    Set-Values (Join-Path $examples "backend.env.example") (Join-Path $compose "env\backend.env") @{
        APP_SECRET_KEY       = (New-Secret 32)
        DATABASE_URL         = "postgresql+psycopg://marketplace:$dbPassword@postgres:5432/marketplace"
        CAD_WORKER_API_KEY   = $workerKey
        SEED_ADMIN_EMAIL     = $AdminEmail
        APP_BASE_URL         = "http://localhost:$FrontendPort"
        CORS_ALLOWED_ORIGINS = "http://localhost:$FrontendPort"
    }
    Set-Values (Join-Path $examples "cad-worker.env.example") (Join-Path $compose "env\cad-worker.env") @{
        CAD_WORKER_API_KEY = $workerKey
    }
    Set-Values (Join-Path $examples "frontend.env.example") (Join-Path $compose "env\frontend.env") @{}
}

$files = @("-f", (Join-Path $compose "docker-compose.yml"),
    "-f", (Join-Path $compose "docker-compose.catalog.yml"),
    "-f", (Join-Path $compose "docker-compose.ondemand.yml"))

docker compose -p $Project @files up -d --build
if ($LASTEXITCODE -ne 0) { throw "docker compose fallo. Revisa el mensaje anterior." }

Write-Host "Generando los modelos 3D (tarda varios minutos)..."
$builder = docker compose -p $Project @files ps -a -q catalog-builder
$code = docker wait $builder
if ($code -ne "0") { throw "El generador de catalogo termino con codigo $code. Ver: docker logs $builder" }

$port = (Get-Content $envFile | Where-Object { $_ -like "FRONTEND_HOST_PORT=*" }) -replace "^.*=", ""
$mail = (Get-Content $envFile | Where-Object { $_ -like "MAILPIT_UI_PORT=*" }) -replace "^.*=", ""
Write-Host ""
Write-Host "Listo."
Write-Host "  Web:            http://localhost:$port"
Write-Host "  Correos:        http://localhost:$mail"
Write-Host "  Administrador:  $AdminEmail (clave: SEED_ADMIN_PASSWORD en marketplace-platform\compose\.env)"
