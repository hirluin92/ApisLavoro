# Script PowerShell per testare il deployment-model con un prompt valido

$PROMPT_ID = "117FF88D-E403-4A3F-9177-135175099B44"
$BASE_URL = "http://localhost:7071/api"
$DEPLOYMENT_MODEL = "INPS_gpt4o"
$CALLER_SERVICE = "genartis"

Write-Host "🧪 Test completion con deployment-model: $DEPLOYMENT_MODEL" -ForegroundColor Cyan
Write-Host "📌 Prompt ID: $PROMPT_ID" -ForegroundColor Yellow
Write-Host ""

# Prepara il body della richiesta
$contextJson = '[{"reference": 1, "chunk": "Roma è la capitale d'\''Italia."}]'
$body = @{
    prompt_id = $PROMPT_ID
    llm_model_id = "OPENAI"
    placeholder_values = @{
        question = "Qual è la capitale d'Italia?"
        context = $contextJson
    }
} | ConvertTo-Json -Depth 10

# Headers
$headers = @{
    "Content-Type" = "application/json"
    "caller-service" = $CALLER_SERVICE
    "deployment-model" = $DEPLOYMENT_MODEL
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
Write-Host "💡 Suggerimento: Controlla i log di 'func start' per vedere:" -ForegroundColor Cyan
Write-Host "   - 📌 Deployment model from header" -ForegroundColor Gray
Write-Host "   - 📦 Model from secretmap.json (se configurato)" -ForegroundColor Gray
Write-Host "   - 🤖 Using deployment model: ... (from header/secretmap.json/environment variable)" -ForegroundColor Gray

