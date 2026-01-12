#!/bin/bash

# Script semplificato per testare il deployment-model
# Versione senza JSON annidato complesso per evitare problemi di escape

PROMPT_ID="117FF88D-E403-4A3F-9177-135175099B44"
BASE_URL="http://localhost:7071/api"
DEPLOYMENT_MODEL="INPS_gpt4o"
CALLER_SERVICE="genartis"

echo "🧪 Test completion con deployment-model: $DEPLOYMENT_MODEL"
echo "📌 Prompt ID: $PROMPT_ID"
echo ""

# Versione semplificata senza context complesso
json_body=$(cat <<EOF
{
  "prompt_id": "${PROMPT_ID}",
  "llm_model_id": "OPENAI",
  "placeholder_values": {
    "question": "Qual è la capitale d'Italia?"
  }
}
EOF
)

echo "📤 Invio richiesta..."
echo ""

response=$(curl -s -w "\n%{http_code}" -X POST "${BASE_URL}/completion" \
  -H "Content-Type: application/json" \
  -H "caller-service: ${CALLER_SERVICE}" \
  -H "deployment-model: ${DEPLOYMENT_MODEL}" \
  -d "$json_body")

http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | sed '$d')

echo "📊 Status Code: $http_code"
echo ""
echo "📥 Risposta:"
echo "$body" | jq '.' 2>/dev/null || echo "$body"
echo ""

