# API Requests per SoapUI Testing

Questo file contiene esempi di curl commands che puoi usare per testare le API in SoapUI.

## Base URL
Sostituisci `{BASE_URL}` con l'URL del tuo ambiente di test (es. `https://apimtest.inps.it/AZ00040-genaitest-funapp-apis`)

## Headers comuni
- `caller-service`: Nome del servizio chiamante (obbligatorio per tutti gli endpoint tranne health)
- `Ocp-Apim-Subscription-Key`: Chiave di sottoscrizione APIM (se richiesta)
- `Content-Type`: `application/json`

---

## 1. Health Check (GET)

```bash
curl -X GET "{BASE_URL}/health" \
  -H "Accept: application/json"
```

**SoapUI**: 
- Method: GET
- Resource: `/health`
- Headers: Nessuno richiesto

---

## 2. Completion (POST)

**ℹ️ NOTA su `prompt_id`**: 
- Se `READ_FROM_STORAGE=true` (configurazione Azure), l'endpoint tenta prima SQL (richiede UUID) e poi fallback su Storage (accetta nomi file con `.txt`).
- Se `READ_FROM_STORAGE=false`, accetta solo UUID (solo SQL).
- **Raccomandato**: Usa sempre UUID quando possibile.

```bash
curl -X POST "{BASE_URL}/completion" \
  -H "Content-Type: application/json" \
  -H "caller-service: MS00988-GPT41-mini" \
  -H "Ocp-Apim-Subscription-Key: YOUR_KEY" \
  -d '{
    "prompt_id": "bb04200b-9a8b-4e8a-bcd5-57f6b32f655c",
    "placeholder_values": {
      "context": "il tavolo è verde e da 4 posti",
      "question": "In quante persone possiamo mangiare al tavolo?"
    },
    "llm_model_id": "OPENAI",
    "version": "0.1"
  }'
```

**SoapUI**:
- Method: POST
- Resource: `/completion`
- Headers:
  - `caller-service`: `MS00988-GPT41-mini`
  - `Content-Type`: `application/json`
  - `Ocp-Apim-Subscription-Key`: `YOUR_KEY` (se richiesta)
- Body (JSON):
```json
{
  "prompt_id": "bb04200b-9a8b-4e8a-bcd5-57f6b32f655c",
  "placeholder_values": {
    "context": "il tavolo è verde e da 4 posti",
    "question": "In quante persone possiamo mangiare al tavolo?"
  },
  "llm_model_id": "OPENAI",
  "version": "0.1"
}
```

---

## 3. Search (POST)

```bash
curl -X POST "{BASE_URL}/search" \
  -H "Content-Type: application/json" \
  -H "caller-service: YOUR_SERVICE" \
  -H "Ocp-Apim-Subscription-Key: YOUR_KEY" \
  -d '{
    "query_type": "simple",
    "query_text": "esempio di ricerca",
    "select_fields": "*",
    "filter": "",
    "top": 5,
    "index": "your-index-name",
    "provider_id": "AZURE_SEARCH",
    "extended_properties": {}
  }'
```

**SoapUI**:
- Method: POST
- Resource: `/search`
- Headers:
  - `caller-service`: `YOUR_SERVICE`
  - `Content-Type`: `application/json`
- Body (JSON):
```json
{
  "query_type": "simple",
  "query_text": "esempio di ricerca",
  "select_fields": "*",
  "filter": "",
  "top": 5,
  "index": "your-index-name",
  "provider_id": "AZURE_SEARCH",
  "extended_properties": {}
}
```

---

## 4. OCR (POST)

```bash
curl -X POST "{BASE_URL}/ocr" \
  -H "Content-Type: application/json" \
  -H "caller-service: YOUR_SERVICE" \
  -H "Ocp-Apim-Subscription-Key: YOUR_KEY" \
  -d '{
    "provider_id": "DOCUMENT_INTELLIGENCE",
    "optional": {
      "document_url": "https://example.com/document.pdf"
    }
  }'
```

**SoapUI**:
- Method: POST
- Resource: `/ocr`
- Headers:
  - `caller-service`: `YOUR_SERVICE`
  - `Content-Type`: `application/json`
- Body (JSON): Vedi esempio sopra

---

## 5. Prompts - Get Latest Version (POST)

**⚠️ IMPORTANTE**: Il parametro `prompt_id` (o `id` nel body) deve essere un **UUID valido** (es: `bb04200b-9a8b-4e8a-bcd5-57f6b32f655c`). 
**NON** è possibile usare nomi file, label o altri identificatori. Se viene passato un valore non UUID, l'API restituirà un errore 400 con messaggio `"'<valore>' is not a valid prompt ID."`

**Nota differenza con `/completion`**: Gli endpoint `/prompts/*` usano **solo SQL** e validano UUID obbligatoriamente. A differenza di `/completion`, questi endpoint **NON** hanno fallback su Storage, quindi non accettano nomi file.

```bash
curl -X POST "{BASE_URL}/prompts/bb04200b-9a8b-4e8a-bcd5-57f6b32f655c" \
  -H "Content-Type: application/json" \
  -H "caller-service: YOUR_SERVICE" \
  -H "Ocp-Apim-Subscription-Key: YOUR_KEY" \
  -d '{
    "context": {
      "key": "value"
    }
  }' \
  -G -d "resolveJinja=false"
```

**SoapUI**:
- Method: POST
- Resource: `/prompts/{prompt_id}`
- Path Parameter: `prompt_id` = `bb04200b-9a8b-4e8a-bcd5-57f6b32f655c`
- Query Parameters: `resolveJinja=false` (opzionale, default: true)
- Headers:
  - `caller-service`: `YOUR_SERVICE`
  - `Content-Type`: `application/json`
- Body (JSON) - **Singolo oggetto, non lista**:
```json
{
  "context": {
    "key": "value"
  }
}
```
**Nota**: Il body può essere vuoto `{}` o contenere solo `context` opzionale. Il `prompt_id` è nel path.

---

## 6. Prompts - Get Specific Version (POST)

```bash
curl -X POST "{BASE_URL}/prompts/bb04200b-9a8b-4e8a-bcd5-57f6b32f655c/0.1" \
  -H "Content-Type: application/json" \
  -H "caller-service: YOUR_SERVICE" \
  -H "Ocp-Apim-Subscription-Key: YOUR_KEY" \
  -d '{
    "context": {
      "key": "value"
    }
  }' \
  -G -d "resolveJinja=true"
```

**SoapUI**:
- Method: POST
- Resource: `/prompts/{prompt_id}/{prompt_version}`
- Path Parameters:
  - `prompt_id` = `bb04200b-9a8b-4e8a-bcd5-57f6b32f655c`
  - `prompt_version` = `0.1`
- Query Parameters: `resolveJinja=true` (opzionale)
- Headers:
  - `caller-service`: `YOUR_SERVICE`
  - `Content-Type`: `application/json`
- Body (JSON) - **Singolo oggetto, non lista**:
```json
{
  "context": {
    "key": "value"
  }
}
```
**Nota**: 
- Il body può essere vuoto `{}` o contenere solo `context` opzionale. `prompt_id` e `version` sono nel path.
- **IMPORTANTE**: L'endpoint `/prompts` risolve solo placeholder **Jinja2** (sintassi `{{ variable }}`), NON placeholder LangChain (`{variable}`). 
- Per risolvere placeholder LangChain, usa l'endpoint `/completion` con `placeholder_values`.

---

## 7. Prompts - Batch (POST) - **ACCETTA LISTA**

```bash
curl -X POST "{BASE_URL}/prompts" \
  -H "Content-Type: application/json" \
  -H "caller-service: YOUR_SERVICE" \
  -H "Ocp-Apim-Subscription-Key: YOUR_KEY" \
  -d '[
    {
      "id": "bb04200b-9a8b-4e8a-bcd5-57f6b32f655c",
      "version": "0.1",
      "label": "completion",
      "context": {
        "key": "value"
      }
    },
    {
      "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "version": "1.0",
      "label": "another-label"
    }
  ]' \
  -G -d "resolveJinja=true"
```

**SoapUI**:
- Method: POST
- Resource: `/prompts`
- Query Parameters: `resolveJinja=true` (opzionale)
- Headers:
  - `caller-service`: `YOUR_SERVICE`
  - `Content-Type`: `application/json`
- Body (JSON Array) - **QUESTO è l'unico endpoint che accetta una LISTA**:
```json
[
  {
    "id": "bb04200b-9a8b-4e8a-bcd5-57f6b32f655c",
    "version": "0.1",
    "label": "completion",
    "context": {
      "key": "value"
    }
  },
  {
    "id": "another-prompt-id",
    "version": "1.0",
    "label": "another-label"
  }
]
```

---

## 8. Template Resolve (POST)

```bash
curl -X POST "{BASE_URL}/template/resolve" \
  -H "Content-Type: application/json" \
  -H "caller-service: YOUR_SERVICE" \
  -H "Ocp-Apim-Subscription-Key: YOUR_KEY" \
  -d '{
    "template": "Hello {{name}}, welcome to {{place}}",
    "context": {
      "name": "Mario",
      "place": "Rome"
    }
  }'
```

**SoapUI**:
- Method: POST
- Resource: `/template/resolve`
- Headers:
  - `caller-service`: `YOUR_SERVICE`
  - `Content-Type`: `application/json`
- Body (JSON): Vedi esempio sopra

---

## Note per SoapUI

1. **Import cURL**: In SoapUI, vai su File → Import Project → Import cURL, poi incolla uno dei comandi curl sopra (sostituendo `{BASE_URL}` prima)

2. **Creazione Manuale**:
   - Crea un nuovo REST Project
   - Aggiungi Resource per ogni endpoint
   - Imposta Method, Headers e Body come indicato sopra

3. **Variabili**: Puoi creare variabili in SoapUI per `{BASE_URL}`, `{YOUR_SERVICE}`, `{YOUR_KEY}` per riutilizzarle

4. **Test Cases**: Crea Test Cases per verificare:
   - Status code (200, 400, 422, 500)
   - Response body structure
   - Error messages



