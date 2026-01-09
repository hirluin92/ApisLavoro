#!/bin/bash

# Script per ottenere i placeholder di un prompt
# Uso: ./get_prompt_placeholders.sh <prompt_id>

PROMPT_ID=${1:-"117FF88D-E403-4A3F-9177-135175099B44"}
BASE_URL="http://localhost:7071/api"

echo "🔍 Recupero placeholder per prompt: $PROMPT_ID"
echo ""

curl -X POST "${BASE_URL}/prompts/${PROMPT_ID}?resolveJinja=false" \
  -H "Content-Type: application/json" \
  -H "caller-service: genartis" \
  -d '{
    "context": {}
  }' | jq '.[0].parameters' 2>/dev/null || curl -X POST "${BASE_URL}/prompts/${PROMPT_ID}?resolveJinja=false" \
  -H "Content-Type: application/json" \
  -H "caller-service: genartis" \
  -d '{
    "context": {}
  }'

echo ""
echo ""
echo "💡 I placeholder sono nel campo 'parameters' della risposta"







