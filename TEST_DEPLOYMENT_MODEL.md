# Guida Rapida - Test Deployment Model

## ⚠️ Errore Comune

Se ricevi questo errore:
```json
{
    "status": 500,
    "title": "Internal server error",
    "detail": "SQL retrieval failed for prompt_id='your-prompt-id'..."
}
```

**Non è un problema del deployment-model!** Il deployment-model viene letto correttamente, ma il `prompt_id` non esiste nel database.

## ✅ Soluzioni

### Opzione 1: Usa un Prompt ID Valido

Il `prompt_id` deve essere un **UUID valido** che esiste nel database. Per trovare un prompt_id valido:

1. **Interroga il database:**
```sql
SELECT TOP 5 Id, Label FROM Prompts
```

2. **O usa l'endpoint per listare i prompt:**
```bash
curl -X GET http://localhost:7071/api/prompts \
  -H "caller-service: your-service"
```

3. **Poi usa quel prompt_id nella richiesta:**
```bash
curl -X POST http://localhost:7071/api/completion \
  -H "Content-Type: application/json" \
  -H "caller-service: genartis" \
  -H "deployment-model: GPT4.1-mini" \
  -d '{
    "prompt_id": "DECE6EC0-ED7A-40FC-9AAB-0E28A9E3C517",  # ← UUID valido
    "llm_model_id": "OPENAI",
    "placeholder_values": {}
  }'
```

### Opzione 2: Abilita Storage Fallback (per test)

Se vuoi testare senza un prompt nel database, abilita il fallback a Storage:

1. **Modifica `local.settings.json`:**
```json
{
  "Values": {
    "READ_FROM_STORAGE": "true",
    ...
  }
}
```

2. **Crea un file prompt nel Blob Storage:**
   - Container: `prompt-files` (o quello configurato in `STORAGE_PROMPT_CONTAINER`)
   - Nome file: `test-prompt.txt`
   - Contenuto:
   ```
   [System]
   Sei un assistente utile.
   
   [User]
   Rispondi alla domanda: {{question}}
   ```

3. **Poi testa con:**
```bash
curl -X POST http://localhost:7071/api/completion \
  -H "Content-Type: application/json" \
  -H "caller-service: genartis" \
  -H "deployment-model: GPT4.1-mini" \
  -d '{
    "prompt_id": "test-prompt",
    "llm_model_id": "OPENAI",
    "placeholder_values": {
      "question": "Ciao"
    }
  }'
```

## 🔍 Verifica che il Deployment Model Funziona

Anche se la richiesta fallisce per il prompt, puoi verificare nei log che il deployment-model viene letto:

### Cerca nei log:

1. **Header letto:**
```
📌 Deployment model from header: GPT4.1-mini
```

2. **Modello utilizzato:**
```
🤖 Using deployment model: GPT4.1-mini (from header)
```

Se vedi questi messaggi, **il deployment-model funziona correttamente!** L'errore è solo sul prompt_id.

## 📝 Test Completo (con prompt valido)

```bash
# 1. Trova un prompt_id valido
PROMPT_ID="DECE6EC0-ED7A-40FC-9AAB-0E28A9E3C517"  # Sostituisci con uno valido

# 2. Test con deployment-model
curl -X POST http://localhost:7071/api/completion \
  -H "Content-Type: application/json" \
  -H "caller-service: genartis" \
  -H "deployment-model: GPT4.1-mini" \
  -d "{
    \"prompt_id\": \"$PROMPT_ID\",
    \"llm_model_id\": \"OPENAI\",
    \"placeholder_values\": {}
  }"

# 3. Verifica nei log che viene usato GPT4.1-mini
```

## 🎯 Checklist

- [ ] Usato un `prompt_id` valido (UUID che esiste nel database)
- [ ] Header `deployment-model` o `model-version` presente nella richiesta
- [ ] Nei log compare: `📌 Deployment model from header: ...`
- [ ] Nei log compare: `🤖 Using deployment model: ... (from header)`
- [ ] La richiesta completa con successo (status 200)







