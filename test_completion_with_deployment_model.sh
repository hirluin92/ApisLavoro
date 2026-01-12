#!/bin/bash

# Script per testare il deployment-model con un prompt valido
# 
# Questo script testa la nuova funzionalità di Dynamic Model Selection:
# - Priorità: Header deployment-model > secretmap.json > environment variables
# - Verifica che il sistema legga model e api_version dal secretmap.json
#
# Uso:
#   ./test_completion_with_deployment_model.sh
#   oppure
#   bash test_completion_with_deployment_model.sh

PROMPT_ID="117FF88D-E403-4A3F-9177-135175099B44"
BASE_URL="http://localhost:7071/api"
DEPLOYMENT_MODEL="INPS_gpt4o"
CALLER_SERVICE="genartis"

echo "🧪 Test completion con deployment-model: $DEPLOYMENT_MODEL"
echo "📌 Prompt ID: $PROMPT_ID"
echo "🔑 Caller Service: $CALLER_SERVICE"
echo ""
echo "💡 Questo test verifica:"
echo "   1. Header 'deployment-model' (priorità massima)"
echo "   2. Lettura da secretmap.json (se configurato su Azure)"
echo "   3. Fallback a environment variables"
echo ""
echo "📤 Invio richiesta..."
echo ""

# Prepara il body JSON in una variabile per evitare problemi di escape
json_body=$(cat <<EOF
{
  "prompt_id": "${PROMPT_ID}",
  "llm_model_id": "OPENAI",
  "placeholder_values": {
    "question": "Qual è la capitale d'Italia?",
    "context": "[{\"reference\": 1, \"chunk\": \"Roma è la capitale d'Italia.\"}]"
  }
}
EOF
)

# Esegui la richiesta
response=$(curl -s -w "\n%{http_code}" -X POST "${BASE_URL}/completion" \
  -H "Content-Type: application/json" \
  -H "caller-service: ${CALLER_SERVICE}" \
  -H "deployment-model: ${DEPLOYMENT_MODEL}" \
  -d "$json_body")

# Estrai status code e body
http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | sed '$d')

echo "📊 Status Code: $http_code"
echo ""
echo "📥 Risposta:"
echo "$body" | jq '.' 2>/dev/null || echo "$body"
echo ""
echo ""
echo "💡 Controlla i log di 'func start' per vedere:"
echo "   - 📌 Deployment model from header: $DEPLOYMENT_MODEL"
echo "   - 📦 Model from secretmap.json (se configurato)"
echo "   - 🤖 Using deployment model: ... (from header/secretmap.json/environment variable)"
echo ""







