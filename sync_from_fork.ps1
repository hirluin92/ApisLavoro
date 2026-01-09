# Script PowerShell per sincronizzare il progetto dal fork mantenendo le configurazioni locali
# Uso: .\sync_from_fork.ps1 -ForkPath "C:\path\to\fork" -BackupPath "C:\path\to\backup"

param(
    [Parameter(Mandatory=$true)]
    [string]$ForkPath,
    
    [Parameter(Mandatory=$false)]
    [string]$BackupPath = "..\backup-progetto-locale-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
)

Write-Host "=== Sincronizzazione Progetto da Fork ===" -ForegroundColor Cyan
Write-Host ""

# Verifica che il percorso del fork esista
if (-not (Test-Path $ForkPath)) {
    Write-Host "ERRORE: Il percorso del fork non esiste: $ForkPath" -ForegroundColor Red
    exit 1
}

# Crea backup
Write-Host "1. Creazione backup del progetto locale..." -ForegroundColor Yellow
if (-not (Test-Path $BackupPath)) {
    New-Item -ItemType Directory -Path $BackupPath | Out-Null
}
Copy-Item -Path "." -Destination $BackupPath -Recurse -Exclude @("__pycache__", ".git", "*.pyc", "backup-*")
Write-Host "   ✓ Backup creato in: $BackupPath" -ForegroundColor Green
Write-Host ""

# File da proteggere (NON copiare dal fork)
$protectedFiles = @(
    "local.settings.json",
    "*.backup",
    "backup-*"
)

# File da confrontare prima di copiare
$compareFiles = @(
    "requirements.txt",
    "host.json",
    ".gitignore",
    "pytest.ini"
)

Write-Host "2. File che verranno PROTETTI (non sovrascritti):" -ForegroundColor Yellow
foreach ($file in $protectedFiles) {
    Write-Host "   - $file" -ForegroundColor Cyan
}
Write-Host ""

Write-Host "3. File da CONFRONTARE prima di copiare:" -ForegroundColor Yellow
foreach ($file in $compareFiles) {
    Write-Host "   - $file" -ForegroundColor Cyan
}
Write-Host ""

# Chiedi conferma
$confirmation = Read-Host "Vuoi procedere con la sincronizzazione? (S/N)"
if ($confirmation -ne "S" -and $confirmation -ne "s") {
    Write-Host "Operazione annullata." -ForegroundColor Yellow
    exit 0
}

Write-Host ""
Write-Host "4. Copia file Python e di codice..." -ForegroundColor Yellow

# Copia file .py (escludendo quelli protetti)
Get-ChildItem -Path $ForkPath -Recurse -Include "*.py" | ForEach-Object {
    $relativePath = $_.FullName.Substring($ForkPath.Length + 1)
    $destPath = Join-Path "." $relativePath
    
    # Salta se è un file protetto
    $shouldSkip = $false
    foreach ($protected in $protectedFiles) {
        if ($relativePath -like $protected) {
            $shouldSkip = $true
            break
        }
    }
    
    if (-not $shouldSkip) {
        $destDir = Split-Path $destPath -Parent
        if (-not (Test-Path $destDir)) {
            New-Item -ItemType Directory -Path $destDir -Force | Out-Null
        }
        Copy-Item -Path $_.FullName -Destination $destPath -Force
        Write-Host "   ✓ Copiato: $relativePath" -ForegroundColor Green
    } else {
        Write-Host "   ⊘ Protetto: $relativePath" -ForegroundColor Gray
    }
}

Write-Host ""
Write-Host "5. Copia file di test..." -ForegroundColor Yellow
if (Test-Path (Join-Path $ForkPath "tests")) {
    Copy-Item -Path (Join-Path $ForkPath "tests\*") -Destination "tests\" -Recurse -Force -Exclude $protectedFiles
    Write-Host "   ✓ Test copiati" -ForegroundColor Green
}

Write-Host ""
Write-Host "6. File da confrontare manualmente:" -ForegroundColor Yellow
foreach ($file in $compareFiles) {
    $forkFile = Join-Path $ForkPath $file
    $localFile = Join-Path "." $file
    
    if (Test-Path $forkFile) {
        if (Test-Path $localFile) {
            Write-Host "   ⚠ $file - Confronta manualmente:" -ForegroundColor Yellow
            Write-Host "      Fork: $forkFile" -ForegroundColor Gray
            Write-Host "      Locale: $localFile" -ForegroundColor Gray
        } else {
            Copy-Item -Path $forkFile -Destination $localFile
            Write-Host "   ✓ Copiato: $file" -ForegroundColor Green
        }
    }
}

Write-Host ""
Write-Host "=== Sincronizzazione completata! ===" -ForegroundColor Green
Write-Host ""
Write-Host "Prossimi passi:" -ForegroundColor Cyan
Write-Host "1. Confronta manualmente i file in 'File da confrontare'" -ForegroundColor White
Write-Host "2. Verifica che local.settings.json sia ancora corretto" -ForegroundColor White
Write-Host "3. Installa nuove dipendenze: pip install -r requirements.txt" -ForegroundColor White
Write-Host "4. Testa il progetto: func start" -ForegroundColor White
Write-Host ""
Write-Host "Backup disponibile in: $BackupPath" -ForegroundColor Gray



