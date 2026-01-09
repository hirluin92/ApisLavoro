# API Reference - FunApp-APIS

**Versione:** 1.0  
**Base URL:** `https://your-function-app.azurewebsites.net/api` (produzione)  
**Base URL Locale:** `http://localhost:7071/api` (sviluppo)

---

## 📋 Indice

1. [Riepilogo Endpoint](#riepilogo-endpoint)
2. [Autenticazione e Headers](#autenticazione-e-headers)
3. [Endpoint: `/completion`](#1-endpoint-completion)
4. [Endpoint: `/search`](#2-endpoint-search)
5. [Endpoint: `/ocr`](#3-endpoint-ocr)
6. [Endpoint: `/prompts`](#4-endpoint-prompts)
7. [Endpoint: `/template/resolve`](#5-endpoint-templateresolve)
8. [Endpoint: `/health`](#6-endpoint-health)
9. [Gestione Errori](#gestione-errori)
10. [Provider Supportati](#provider-supportati)

---

## Riepilogo Endpoint

| Endpoint | Metodo | Funzione | Autenticazione | Descrizione |
|----------|--------|----------|----------------|-------------|
| `/api/completion` | POST | `a_completion` | `caller-service` | Completamento LLM con prompt da SQL |
| `/api/search` | POST | `a_search` | `caller-service` | Ricerca semantica Azure AI Search |
| `/api/ocr` | POST | `a_ocr` | `caller-service` | Estrazione testo da documenti |
| `/api/prompts/{prompt_id}` | POST | `a_prompt_with_latest_version` | Nessuna | Recupera prompt (versione latest) |
| `/api/prompts/{prompt_id}/{version}` | POST | `a_prompt_with_version` | Nessuna | Recupera prompt (versione specifica) |
| `/api/prompts` | POST | `a_prompts` | Nessuna | Recupera multipli prompt |
| `/api/template/resolve` | POST | `a_resolve_template` | Nessuna | Risolve template Jinja2 standalone |
| `/api/health` | GET | `health_check` | Nessuna | Health check applicazione |

---

## Autenticazione e Headers

### Header Obbligatori

Tutti gli endpoint (tranne `/health`) richiedono:

| Header | Tipo | Descrizione | Esempio |
|--------|------|-------------|---------|
| `caller-service` | String | Identificatore del servizio chiamante | `genartis`, `rag-service` |

**Uso:**
- Identifica il consumer per logging e telemetria
- Usato per recuperare credenziali da Azure KeyVault
- Tracciato in Application Insights

### Autenticazione

- **Livello:** `ANONYMOUS` (tutti gli endpoint)
- **Sicurezza:** Basata su identificazione `caller-service` + KeyVault per secret

---

## 1. Endpoint: `/completion`

### 📍 Informazioni Base

- **URL:** `POST /api/completion`
- **Funzione:** `a_completion`
- **Autenticazione:** `ANONYMOUS` (con header `caller-service`)
- **Content-Type:** `application/json`
- **Descrizione:** Esegue completamento testuale usando LLM (OpenAI o MistralAI) con prompt recuperati da SQL

---

### 📥 Request

#### Headers

```http
Content-Type: application/json
caller-service: genartis
```

#### Body

```json
{
  "prompt_id": "123e4567-e89b-12d3-a456-426614174000",
  "version": "1.0.0",                    // Opzionale: versione specifica (default: latest)
  "llm_model_id": "OPENAI",              // "OPENAI" o "MISTRALAI"
  "placeholder_values": {                // Context per risoluzione Jinja2
    "name": "Mario",
    "question": "Come funziona?"
  },
  "optional": {}                          // Opzionale: proprietà aggiuntive
}
```

#### Parametri Request

| Campo | Tipo | Obbligatorio | Descrizione |
|-------|------|--------------|-------------|
| `prompt_id` | `string` (UUID) | ✅ Sì | ID del prompt da recuperare dal database SQL |
| `version` | `string` | ❌ No | Versione specifica del prompt (default: versione corrente) |
| `llm_model_id` | `string` | ✅ Sì | Provider LLM: `"OPENAI"` o `"MISTRALAI"` |
| `placeholder_values` | `object` | ❌ No | Dizionario per risoluzione placeholder Jinja2 nel prompt |
| `optional` | `object` | ❌ No | Proprietà aggiuntive per estensioni future |

---

### 📤 Response

#### Successo (200 OK)

```json
{
  "answer": {
    "response": "Ciao Mario, posso aiutarti con la tua domanda..."
  }
}
```

**Struttura:**
- `answer.response`: Risposta JSON o testo dal LLM
- Se la risposta LLM è JSON valido, viene parsato automaticamente
- Se non è JSON, viene wrappato in `{"text": "..."}`

#### Errori

| Status | Errore | Causa |
|--------|--------|-------|
| 400 | Missing 'caller-service' header | Header mancante |
| 422 | Validation error | Request body non valido |
| 400 | Prompt not found | Prompt ID non esiste nel database |
| 500 | Internal server error | Errore LLM o sistema |

---

### ⚙️ Funzionamento Interno

1. **Validazione:**
   - Verifica header `caller-service`
   - Validazione JSON con Pydantic (`CompletionRequest`)

2. **Recupero Credenziali:**
   - Chiama `a_get_secret_key(caller_service)` per recuperare API key da KeyVault
   - Secret recuperato: `{caller-service}` (es. `genartis` → secret `genartis`)

3. **Recupero Prompt da SQL:**
   - Chiama `a_get_prompt_by_id()` con:
     - `prompt_id` dalla request
     - `version` (se specificata)
     - `context` = `placeholder_values`
     - `resolve_jinja = True` (risolve template Jinja2)

4. **Costruzione Prompt LangChain:**
   - Converte `PromptEditorResponseBody.prompt` (lista `PromptMessage`) in `ChatPromptTemplate`
   - Prompt già risolto da Jinja2 (placeholder sostituiti)

5. **Parametri LLM:**
   - Estrae `temperature` e `max_tokens` da `prompt_data.model_parameters`
   - Fallback su settings se non disponibili nel prompt

6. **Invocazione LLM:**
   - Crea client LLM (OpenAI o MistralAI) con parametri
   - Chiama `chain.ainvoke({})` (dict vuoto, placeholder già risolti)

7. **Risposta:**
   - Parsing JSON dalla risposta LLM
   - Logging eventi su Application Insights
   - Ritorno `CompletionResponse`

---

### 🔄 Provider Supportati

| Provider | `llm_model_id` | Descrizione |
|----------|----------------|-------------|
| OpenAI | `"OPENAI"` | Azure OpenAI Service |
| MistralAI | `"MISTRALAI"` | Mistral AI Service |

**Factory Pattern:**
- `CompletionServiceFactory.get_instance(llm_model_id)` seleziona il provider
- Default: OpenAI se provider non riconosciuto

---

## 2. Endpoint: `/search`

### 📍 Informazioni Base

- **URL:** `POST /api/search`
- **Funzione:** `a_search`
- **Autenticazione:** `ANONYMOUS` (con header `caller-service`)
- **Content-Type:** `application/json`
- **Descrizione:** Esegue ricerca semantica su Azure AI Search con o senza embedding

---

### 📥 Request

#### Headers

```http
Content-Type: application/json
caller-service: genartis
```

#### Body

```json
{
  "query_type": "semantic",              // "semantic" o "fulltext"
  "query_text": "domande su prodotti",
  "select_fields": "chunk_id,chunk_text,blob_name,tags",
  "filter": "tags eq 'supporto'",
  "top": 5,
  "index": "my-search-index",
  "provider_id": "AZURE_NO_EMBEDDING",
  "extended_properties": {}              // Opzionale: proprietà estese
}
```

#### Parametri Request

| Campo | Tipo | Obbligatorio | Descrizione |
|-------|------|--------------|-------------|
| `query_type` | `string` | ✅ Sì | Tipo query: `"semantic"` o `"fulltext"` |
| `query_text` | `string` | ✅ Sì | Testo da cercare |
| `select_fields` | `string` | ✅ Sì | Campi da ritornare (comma-separated) |
| `filter` | `string` | ✅ Sì | Filtro OData (può essere vuoto `""`) |
| `top` | `integer` | ✅ Sì | Numero massimo di risultati |
| `index` | `string` | ✅ Sì | Nome dell'indice Azure AI Search |
| `provider_id` | `string` | ✅ Sì | Provider: `"AZURE_NO_EMBEDDING"` |
| `extended_properties` | `object` | ❌ No | Proprietà aggiuntive |

---

### 📤 Response

#### Successo (200 OK)

```json
{
  "value": [
    {
      "chunk_id": "doc1-chunk1",
      "chunk_text": "Testo estratto...",
      "blob_name": "documento.pdf",
      "tags": ["supporto", "FAQ"],
      "@search.score": 0.95
    }
  ],
  "@odata.context": "..."
}
```

**Struttura:**
- `value`: Array di risultati
- Ogni risultato contiene i campi specificati in `select_fields`
- `@search.score`: Score di rilevanza (0-1)

#### Errori

| Status | Errore | Causa |
|--------|--------|-------|
| 400 | Missing 'caller-service' header | Header mancante |
| 422 | Validation error | Request body non valido |
| 500 | Internal server error | Errore Azure AI Search |

---

### ⚙️ Funzionamento Interno

1. **Validazione:**
   - Verifica header `caller-service`
   - Validazione JSON con Pydantic (`SearchRequest`)

2. **Recupero Credenziali:**
   - Chiama `a_get_secret_key(caller_service + "-Embedding")`
   - Secret per embedding service (se necessario)

3. **Selezione Provider:**
   - `SearchServiceFactory.get_instance(provider_id)`
   - Attualmente supportato: `AZURE_NO_EMBEDDING`

4. **Esecuzione Ricerca:**
   - Costruisce query OData per Azure AI Search
   - Applica filtri, select, top
   - Esegue query semantica o fulltext

5. **Risposta:**
   - Ritorna risultati formattati
   - Logging eventi su Application Insights

---

### 🔄 Provider Supportati

| Provider | `provider_id` | Descrizione |
|----------|---------------|-------------|
| Azure AI Search (No Embedding) | `"AZURE_NO_EMBEDDING"` | Ricerca diretta su Azure AI Search |

---

## 3. Endpoint: `/ocr`

### 📍 Informazioni Base

- **URL:** `POST /api/ocr`
- **Funzione:** `a_ocr`
- **Autenticazione:** `ANONYMOUS` (con header `caller-service`)
- **Content-Type:** `multipart/form-data`
- **Descrizione:** Estrae testo da documenti usando Azure Document Intelligence

---

### 📥 Request

#### Headers

```http
Content-Type: multipart/form-data
caller-service: genartis
```

#### Body (Form Data)

| Campo | Tipo | Obbligatorio | Descrizione |
|-------|------|--------------|-------------|
| `file` | File | ✅ Sì | File da processare (PDF, immagini, etc.) |
| `data` | JSON String | ✅ Sì | JSON con configurazione OCR |

**Esempio `data` (JSON string):**
```json
{
  "provider_id": "DOCUMENT_INTELLIGENCE",
  "optional": {
    "output_format": "text"  // "text" o "markdown"
  }
}
```

#### Parametri Request (nel JSON `data`)

| Campo | Tipo | Obbligatorio | Descrizione |
|-------|------|--------------|-------------|
| `provider_id` | `string` | ✅ Sì | Provider: `"DOCUMENT_INTELLIGENCE"` |
| `optional` | `object` | ❌ No | Opzioni aggiuntive |
| `optional.output_format` | `string` | ❌ No | Formato output: `"text"` (default) o `"markdown"` |

---

### 📤 Response

#### Successo (200 OK)

```json
{
  "fulltext": "Testo estratto dal documento...",
  "provider_output": {
    // Output completo di Document Intelligence
  }
}
```

**Struttura:**
- `fulltext`: Testo estratto in formato semplice
- `provider_output`: Output completo del provider (struttura complessa)

#### Errori

| Status | Errore | Causa |
|--------|--------|-------|
| 400 | Missing 'caller-service' header | Header mancante |
| 422 | No file found in the request | File mancante nel form |
| 422 | No JSON data found in the request | Campo `data` mancante |
| 422 | Validation error | JSON `data` non valido |
| 500 | Internal server error | Errore Document Intelligence |

---

### ⚙️ Funzionamento Interno

1. **Validazione:**
   - Verifica header `caller-service`
   - Verifica presenza file nel form (`req.files`)
   - Verifica presenza campo `data` nel form

2. **Parsing:**
   - Legge file come bytes
   - Deserializza JSON da `req.form.get('data')`
   - Valida con Pydantic (`OCRRequest`)

3. **Selezione Provider:**
   - `OCRServiceFactory.get_instance(provider_id)`
   - Attualmente supportato: `DOCUMENT_INTELLIGENCE`

4. **Esecuzione OCR:**
   - Chiama Azure Document Intelligence
   - Estrae testo dal documento
   - Formatta output (text o markdown)

5. **Risposta:**
   - Ritorna testo estratto + output completo provider
   - Logging eventi su Application Insights

---

### 🔄 Provider Supportati

| Provider | `provider_id` | Descrizione |
|----------|---------------|-------------|
| Azure Document Intelligence | `"DOCUMENT_INTELLIGENCE"` | OCR avanzato con layout analysis |

---

## 4. Endpoint: `/prompts`

### 📍 Informazioni Base

- **Autenticazione:** `ANONYMOUS`
- **Content-Type:** `application/json`
- **Descrizione:** Recupera prompt dal database SQL con supporto Jinja2

**Endpoint Disponibili:**
1. `POST /api/prompts/{prompt_id}` → Funzione: `a_prompt_with_latest_version`
2. `POST /api/prompts/{prompt_id}/{prompt_version}` → Funzione: `a_prompt_with_version`
3. `POST /api/prompts` → Funzione: `a_prompts` (multipli prompt)

---

### 4.1 Recupero Prompt Singolo (Latest Version)

**URL:** `POST /api/prompts/{prompt_id}`  
**Funzione:** `a_prompt_with_latest_version`

#### Request

```http
POST /api/prompts/123e4567-e89b-12d3-a456-426614174000?resolveJinja=true
Content-Type: application/json

{
  "context": {
    "name": "Mario",
    "question": "Come funziona?"
  }
}
```

#### Query Parameters

| Parametro | Tipo | Default | Descrizione |
|-----------|------|---------|-------------|
| `resolveJinja` | `string` | `"true"` | Se `"true"`, risolve template Jinja2 |

#### Response

```json
[
  {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "label": "completion",
    "version": "1.0.0",
    "llm_model": "OPENAI",
    "prompt": [
      {
        "role": "system",
        "content": "Sei un assistente utile."
      },
      {
        "role": "user",
        "content": "Ciao Mario, rispondi: Come funziona?"
      }
    ],
    "parameters": ["name", "question"],
    "model_parameters": {
      "temperature": 0.7,
      "max_length": 2000,
      "top_p": 0.9,
      "stop_sequence": ""
    },
    "validation_messages": []
  }
]
```

---

### 4.2 Recupero Prompt con Versione Specifica

**URL:** `POST /api/prompts/{prompt_id}/{prompt_version}`  
**Funzione:** `a_prompt_with_version`

#### Request

```http
POST /api/prompts/123e4567-e89b-12d3-a456-426614174000/1.0.0?resolveJinja=true
Content-Type: application/json

{
  "context": {
    "name": "Mario"
  }
}
```

#### Response

Stessa struttura di 4.1, ma con versione specifica.

---

### 4.3 Recupero Multipli Prompt

**URL:** `POST /api/prompts`  
**Funzione:** `a_prompts`

#### Request

```json
[
  {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "version": "1.0.0",
    "label": "completion",
    "context": {
      "name": "Mario"
    }
  },
  {
    "id": "987e6543-e21b-43d2-b654-321987654321",
    "version": null,
    "label": "enrichment",
    "context": {
      "query": "domande su prodotti"
    }
  }
]
```

#### Response

```json
[
  {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "label": "completion",
    "version": "1.0.0",
    "llm_model": "OPENAI",
    "prompt": [...],
    "parameters": [...],
    "model_parameters": {...},
    "validation_messages": []
  },
  {
    "id": "987e6543-e21b-43d2-b654-321987654321",
    "label": "enrichment",
    "version": "2.0.0",
    "llm_model": "OPENAI",
    "prompt": [...],
    "parameters": [...],
    "model_parameters": {...},
    "validation_messages": []
  }
]
```

**Validazioni:**
- Labels devono essere unici se specificati
- Se un prompt ha label, tutti devono averlo

---

### ⚙️ Funzionamento Interno

1. **Validazione:**
   - Verifica UUID valido per `prompt_id`
   - Validazione JSON con Pydantic

2. **Recupero da SQL:**
   - Chiama `a_get_prompts_from_sql()` con:
     - Lista di `AggregatePromptRequestItem`
     - `resolveJinja` (true/false)

3. **Cache:**
   - Cache in memoria con TTL configurabile
   - Chiave: `{prompt_id}-{version}`

4. **Risoluzione Jinja2:**
   - Se `resolveJinja=true`, risolve template con `context`
   - Supporta template ereditari (`extends "templates.xxx"`)

5. **Risposta:**
   - Ritorna lista di `PromptEditorResponseBody`
   - Logging eventi su Application Insights

---

## 5. Endpoint: `/template/resolve`

### 📍 Informazioni Base

- **URL:** `POST /api/template/resolve`
- **Funzione:** `a_resolve_template`
- **Autenticazione:** `ANONYMOUS`
- **Content-Type:** `application/json`
- **Descrizione:** Risolve un template Jinja2 standalone (non da database)

---

### 📥 Request

```json
{
  "template": "Ciao {{ name }}, benvenuto!",
  "context": {
    "name": "Mario"
  }
}
```

#### Parametri Request

| Campo | Tipo | Obbligatorio | Descrizione |
|-------|------|--------------|-------------|
| `template` | `string` | ✅ Sì | Template Jinja2 da risolvere |
| `context` | `object` | ❌ No | Variabili per risoluzione template |

---

### 📤 Response

#### Successo (200 OK)

```json
{
  "resolved_template": "Ciao Mario, benvenuto!",
  "parameters": ["name"],
  "validation_messages": []
}
```

**Struttura:**
- `resolved_template`: Template risolto con valori sostituiti
- `parameters`: Lista placeholder trovati nel template
- `validation_messages`: Messaggi di validazione (errori sintassi, etc.)

#### Errori

| Status | Errore | Causa |
|--------|--------|-------|
| 422 | Validation error | Request body non valido |
| 400 | Jinja2 rendering error | Errore nella risoluzione template |

---

### ⚙️ Funzionamento Interno

1. **Validazione:**
   - Validazione JSON con Pydantic (`TemplateResolveRequest`)

2. **Risoluzione Jinja2:**
   - Chiama `a_resolve_template_service()`
   - Risolve placeholder `{{ variable }}` con valori da `context`
   - Supporta template ereditari

3. **Validazione:**
   - Verifica sintassi Jinja2
   - Estrae placeholder rimanenti

4. **Risposta:**
   - Ritorna template risolto + metadati
   - Logging eventi su Application Insights

---

## 6. Endpoint: `/health`

### 📍 Informazioni Base

- **URL:** `GET /api/health`
- **Funzione:** `health_check`
- **Autenticazione:** Nessuna
- **Descrizione:** Health check endpoint per verificare stato applicazione

---

### 📥 Request

```http
GET /api/health
```

Nessun header o body richiesto.

---

### 📤 Response

#### Successo (200 OK)

```json
{
  "status": "healthy",
  "version": "v1.0.0"
}
```

**Struttura:**
- `status`: Sempre `"healthy"` se endpoint risponde
- `version`: Versione applicazione

---

### ⚙️ Funzionamento Interno

- Endpoint semplice senza logica complessa
- Ritorna sempre 200 OK se Function App è attiva
- Usato per monitoring e load balancer

---

## Gestione Errori

### Formato Errori

Tutti gli errori (tranne `/health`) seguono il formato **RFC 7807 (Problem Details)**:

```json
{
  "type": "https://tools.ietf.org/html/rfc7231#section-6.5.1",
  "title": "Bad Request",
  "status": 400,
  "detail": "Missing 'caller-service' header",
  "instance": null,
  "traceId": null
}
```

### Codici di Stato HTTP

| Status | Significato | Quando |
|--------|-------------|--------|
| 200 | Success | Operazione completata con successo |
| 400 | Bad Request | Request malformata o parametri mancanti |
| 422 | Unprocessable Entity | Validazione fallita (Pydantic) |
| 500 | Internal Server Error | Errore server interno |

---

## Provider Supportati

### Completion Service

| Provider | `llm_model_id` | Configurazione |
|----------|----------------|----------------|
| OpenAI | `"OPENAI"` | `AZURE_OPENAI_*` settings |
| MistralAI | `"MISTRALAI"` | `AZURE_MISTRALAI_*` settings |

### Search Service

| Provider | `provider_id` | Configurazione |
|----------|---------------|----------------|
| Azure AI Search (No Embedding) | `"AZURE_NO_EMBEDDING"` | `AZURE_SEARCH_*` settings |

### OCR Service

| Provider | `provider_id` | Configurazione |
|----------|---------------|----------------|
| Azure Document Intelligence | `"DOCUMENT_INTELLIGENCE"` | Azure Document Intelligence endpoint/key |

---

## Esempi di Utilizzo

### Esempio 1: Completion con OpenAI

```bash
curl -X POST http://localhost:7071/api/completion \
  -H "Content-Type: application/json" \
  -H "caller-service: genartis" \
  -d '{
    "prompt_id": "123e4567-e89b-12d3-a456-426614174000",
    "llm_model_id": "OPENAI",
    "placeholder_values": {
      "name": "Mario",
      "question": "Come funziona?"
    }
  }'
```

### Esempio 2: Search Semantica

```bash
curl -X POST http://localhost:7071/api/search \
  -H "Content-Type: application/json" \
  -H "caller-service: genartis" \
  -d '{
    "query_type": "semantic",
    "query_text": "domande su prodotti",
    "select_fields": "chunk_id,chunk_text,blob_name",
    "filter": "",
    "top": 5,
    "index": "my-index",
    "provider_id": "AZURE_NO_EMBEDDING",
    "extended_properties": {}
  }'
```

### Esempio 3: OCR Documento

```bash
curl -X POST http://localhost:7071/api/ocr \
  -H "caller-service: genartis" \
  -F "file=@documento.pdf" \
  -F 'data={"provider_id":"DOCUMENT_INTELLIGENCE","optional":{"output_format":"text"}}'
```

### Esempio 4: Recupero Prompt

```bash
curl -X POST "http://localhost:7071/api/prompts/123e4567-e89b-12d3-a456-426614174000?resolveJinja=true" \
  -H "Content-Type: application/json" \
  -d '{
    "context": {
      "name": "Mario"
    }
  }'
```

---

## Note Importanti

### Cache Prompt

- I prompt sono cachati in memoria con TTL configurabile (default: 1200s)
- Per forzare refresh: riavvia Function App o aspetta TTL

### Jinja2 Template

- Sintassi: `{{ variable }}` (non `{variable}`)
- Supporta template ereditari: `{% extends "templates.xxx" %}`
- Placeholder semplici `{name}` non supportati (solo Jinja2)

### Secret Management

- Secret recuperati da Azure KeyVault tramite `caller-service`
- Mapping secret in Azure Blob Storage (file JSON)
- Cache secret: 600 secondi

### Logging e Telemetria

- Tutti gli endpoint loggano eventi su Application Insights
- Tracciamento: request/response, errori, performance
- Header `caller-service` tracciato per analytics

---

**Documento redatto da:** Team di Sviluppo GenAiAsPlatform  
**Data ultima revisione:** 2024  
**Versione:** 1.0








