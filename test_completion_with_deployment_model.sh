#!/bin/bash

# Script per testare il deployment-model con un prompt valido

PROMPT_ID="117FF88D-E403-4A3F-9177-135175099B44"
BASE_URL="http://localhost:7071/api"
DEPLOYMENT_MODEL="INPS_gpt4o"
CALLER_SERVICE="genartis"

echo "🧪 Test completion con deployment-model: $DEPLOYMENT_MODEL"
echo "📌 Prompt ID: $PROMPT_ID"
echo ""

curl -X POST "${BASE_URL}/completion" \
  -H "Content-Type: application/json" \
  -H "caller-service: ${CALLER_SERVICE}" \
  -H "deployment-model: ${DEPLOYMENT_MODEL}" \
  -d "{
    \"prompt_id\": \"${PROMPT_ID}\",
    \"llm_model_id\": \"OPENAI\",
    \"placeholder_values\": {
      \"question\": \"Qual è la capitale d'Italia?\",
      \"context\": \"[{\\\"reference\\\": 1, \\\"chunk\\\": \\\"Roma è la capitale d'Italia.\\\"}]\"
    }
  }"

echo ""
echo ""







