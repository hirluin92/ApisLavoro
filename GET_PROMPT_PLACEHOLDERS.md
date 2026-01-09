# Come Ottenere i Placeholder di un Prompt

## Endpoint

```
POST /api/prompts/{prompt_id}?resolveJinja=false
```

## cURL per vedere i placeholder

### Esempio con prompt ID trovato:

```bash
curl -X POST "http://localhost:7071/api/prompts/117FF88D-E403-4A3F-9177-135175099B44?resolveJinja=false" \
  -H "Content-Type: application/json" \
  -H "caller-service: genartis" \
  -d '{
    "context": {}
  }'
```

### Altri prompt ID validi:

```bash
# RAG_completion
curl -X POST "http://localhost:7071/api/prompts/CB05E8CA-50BB-418C-BB11-73507F7DEA92?resolveJinja=false" \
  -H "Content-Type: application/json" \
  -H "caller-service: genartis" \
  -d '{"context": {}}'

# RAG_completion_produzione
curl -X POST "http://localhost:7071/api/prompts/C286289C-11D2-45C7-A3AD-8701B41202E3?resolveJinja=false" \
  -H "Content-Type: application/json" \
  -H "caller-service: genartis" \
  -d '{"context": {}}'

# RAG_completion_test_lang
curl -X POST "http://localhost:7071/api/prompts/5946CC53-405C-4E2F-A702-A437661A4D34?resolveJinja=false" \
  -H "Content-Type: application/json" \
  -H "caller-service: genartis" \
  -d '{"context": {}}'
```

## Risposta

La risposta contiene un array con un oggetto prompt che include:

```json
[
  {
    "id": "117FF88D-E403-4A3F-9177-135175099B44",
    "label": "...",
    "version": "1.0",
    "llm_model": "OPENAI",
    "prompt": [...],
    "parameters": ["placeholder1", "placeholder2", ...],  // ← QUI SONO I PLACEHOLDER!
    "model_parameters": {...},
    "validation_messages": []
  }
]
```

## Estrai solo i placeholder (con jq)

Se hai `jq` installato:

```bash
curl -X POST "http://localhost:7071/api/prompts/117FF88D-E403-4A3F-9177-135175099B44?resolveJinja=false" \
  -H "Content-Type: application/json" \
  -H "caller-service: genartis" \
  -d '{"context": {}}' | jq '.[0].parameters'
```

## Note

- `resolveJinja=false` è importante per vedere i placeholder non risolti
- Il body deve contenere `{"context": {}}` anche se vuoto
- L'header `caller-service` è obbligatorio







