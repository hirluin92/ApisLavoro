#!/bin/bash

# Script per testare SENZA header deployment-model
# 
# Questo test verifica la priorità: secretmap.json > environment variables
# (senza header, che avrebbe priorità massima)

PROMPT_ID="117FF88D-E403-4A3F-9177-135175099B44"
BASE_URL="http://localhost:7071/api"
CALLER_SERVICE="genartis"

echo "🧪 Test completion SENZA header deployment-model"
echo "📌 Prompt ID: $PROMPT_ID"
echo "🔑 Caller Service: $CALLER_SERVICE"
echo ""
echo "💡 Questo test verifica:"
echo "   1. Lettura da secretmap.json (priorità 1, se configurato)"
echo "   2. Fallback a environment variables (priorità 2)"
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

response=$(curl -s -w "\n%{http_code}" -X POST "${BASE_URL}/completion" \
  -H "Content-Type: application/json" \
  -H "caller-service: ${CALLER_SERVICE}" \
  -d "$json_body")

http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | sed '$d')

echo "📊 Status Code: $http_code"
echo ""
echo "📥 Risposta:"
echo "$body" | jq '.' 2>/dev/null || echo "$body"
echo ""
echo ""
echo "💡 Controlla i log di 'func start' per vedere:"
echo "   - 📦 Model from secretmap.json: ... (se configurato)"
echo "   - 🤖 Using deployment model: ... (from secretmap.json o environment variable)"
echo ""

