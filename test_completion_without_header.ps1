# Script PowerShell per testare SENZA header deployment-model
# 
# Questo test verifica la priorità: secretmap.json > environment variables

$PROMPT_ID = "117FF88D-E403-4A3F-9177-135175099B44"
$BASE_URL = "http://localhost:7071/api"
$CALLER_SERVICE = "genartis"

Write-Host "🧪 Test completion SENZA header deployment-model" -ForegroundColor Cyan
Write-Host "📌 Prompt ID: $PROMPT_ID" -ForegroundColor Yellow
Write-Host "🔑 Caller Service: $CALLER_SERVICE" -ForegroundColor Yellow
Write-Host ""
Write-Host "💡 Questo test verifica:" -ForegroundColor Cyan
Write-Host "   1. Lettura da secretmap.json (priorità 1, se configurato)" -ForegroundColor Gray
Write-Host "   2. Fallback a environment variables (priorità 2)" -ForegroundColor Gray
Write-Host ""

$body = @{
    prompt_id = $PROMPT_ID
    llm_model_id = "OPENAI"
    placeholder_values = @{
        question = "Qual è la capitale d'Italia?"
        context = '[{"reference": 1, "chunk": "Roma è la capitale d'Italia."}]'
    }
} | ConvertTo-Json -Depth 10

$headers = @{
    "Content-Type" = "application/json"
    "caller-service" = $CALLER_SERVICE
    # NOTA: NON includiamo "deployment-model" per testare JSON > Env
}

try {
    Write-Host "📤 Invio richiesta a: $BASE_URL/completion" -ForegroundColor Green
    $response = Invoke-RestMethod -Uri "$BASE_URL/completion" `
        -Method POST `
        -Headers $headers `
        -Body $body `
        -ErrorAction Stop
    
    Write-Host ""
    Write-Host "✅ Risposta ricevuta:" -ForegroundColor Green
    $response | ConvertTo-Json -Depth 10
} catch {
    Write-Host ""
    Write-Host "❌ Errore durante la richiesta:" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    
    if ($_.ErrorDetails.Message) {
        Write-Host "Dettagli:" -ForegroundColor Yellow
        Write-Host $_.ErrorDetails.Message -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "💡 Controlla i log di 'func start' per vedere:" -ForegroundColor Cyan
Write-Host "   - 📦 Model from secretmap.json: ... (se configurato)" -ForegroundColor Gray
Write-Host "   - 🤖 Using deployment model: ... (from secretmap.json o environment variable)" -ForegroundColor Gray

