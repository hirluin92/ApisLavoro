# Test di Integrazione con Database Reale

Questa directory contiene test di integrazione che richiedono una connessione reale al database SQL Server.

## Prerequisiti

1. **Database SQL Server di test**: Deve essere disponibile un database SQL Server accessibile
2. **Variabile d'ambiente**: Configura `TEST_AZURE_SQL_CONNECTION_STRING` con la connection string del database di test
3. **Dati di test**: Il database deve contenere dati di test appropriati

## Configurazione

### 1. Imposta la variabile d'ambiente

**Windows (PowerShell):**
```powershell
$env:TEST_AZURE_SQL_CONNECTION_STRING = "Driver={ODBC Driver 18 for SQL Server};Server=your-server.database.windows.net;Database=test-db;Uid=username;Pwd=password;Encrypt=yes;TrustServerCertificate=no;Connection Timeout=30;"
```

**Windows (CMD):**
```cmd
set TEST_AZURE_SQL_CONNECTION_STRING=Driver={ODBC Driver 18 for SQL Server};Server=your-server.database.windows.net;Database=test-db;Uid=username;Pwd=password;Encrypt=yes;TrustServerCertificate=no;Connection Timeout=30;
```

**Linux/Mac:**
```bash
export TEST_AZURE_SQL_CONNECTION_STRING="Driver={ODBC Driver 18 for SQL Server};Server=your-server.database.windows.net;Database=test-db;Uid=username;Pwd=password;Encrypt=yes;TrustServerCertificate=no;Connection Timeout=30;"
```

### 2. Formato Connection String

La connection string deve seguire il formato ODBC per SQL Server:

```
Driver={ODBC Driver 18 for SQL Server};Server=<server>;Database=<database>;Uid=<username>;Pwd=<password>;Encrypt=yes;TrustServerCertificate=no;Connection Timeout=30;
```

**Per Azure SQL Database:**
- `Server`: `<server-name>.database.windows.net`
- `Database`: Nome del database
- `Uid`: Username
- `Pwd`: Password
- `Encrypt=yes`: Richiesto per Azure
- `TrustServerCertificate=no`: Per sicurezza

**Per SQL Server locale:**
```
Driver={ODBC Driver 18 for SQL Server};Server=localhost;Database=testdb;Uid=sa;Pwd=YourPassword;TrustServerCertificate=yes;
```

## Esecuzione dei Test

### Eseguire solo i test di integrazione:
```bash
pytest tests/integration/ -v -m integration
```

### Eseguire tutti i test tranne quelli di integrazione:
```bash
pytest -v -m "not integration"
```

### Eseguire tutti i test (unitari + integrazione):
```bash
pytest -v
```

### Eseguire un singolo test di integrazione:
```bash
pytest tests/integration/test_prompt_integration.py::test_prompt_with_latest_version_integration -v
```

## Preparazione Dati di Test

Prima di eseguire i test di integrazione, assicurati che il database contenga dati di test appropriati.

### Esempio: Inserire un prompt di test

```sql
-- Assicurati che esista un prompt con questo ID
INSERT INTO Prompts (Id, Name, Description, CreatedAt, UpdatedAt)
VALUES ('14584bb1-4e16-4363-9d72-4d0ba6b577e0', 'Test Prompt', 'Prompt per test di integrazione', GETUTCDATE(), GETUTCDATE());

-- Inserisci una versione del prompt
INSERT INTO PromptVersions (Id, PromptId, Version, LlmModel, CreatedAt)
VALUES (NEWID(), '14584bb1-4e16-4363-9d72-4d0ba6b577e0', '1.0', 'OPENAI', GETUTCDATE());

-- Inserisci messaggi del prompt
INSERT INTO PromptMessages (Id, PromptVersionId, Role, Content, Section, CreatedAt)
VALUES 
    (NEWID(), (SELECT TOP 1 Id FROM PromptVersions WHERE PromptId = '14584bb1-4e16-4363-9d72-4d0ba6b577e0'), 'system', 'You are a helpful assistant', 'SYSTEM', GETUTCDATE()),
    (NEWID(), (SELECT TOP 1 Id FROM PromptVersions WHERE PromptId = '14584bb1-4e16-4363-9d72-4d0ba6b577e0'), 'user', 'Answer: {{question}}', 'USER', GETUTCDATE());
```

**Nota**: Adatta gli script SQL alla struttura effettiva del tuo database.

## Best Practices

1. **Database separato**: Usa un database dedicato per i test, non quello di produzione
2. **Pulizia dati**: Considera di pulire o ripristinare i dati di test dopo ogni esecuzione
3. **Isolamento**: Ogni test dovrebbe essere indipendente e non dipendere dall'ordine di esecuzione
4. **Rollback**: Usa transazioni quando possibile per isolare i test
5. **Timeout**: Configura timeout appropriati per evitare che i test si blocchino

## Troubleshooting

### Errore: "TEST_AZURE_SQL_CONNECTION_STRING non configurata"
- Verifica che la variabile d'ambiente sia impostata correttamente
- Riavvia il terminale/IDE dopo aver impostato la variabile

### Errore: "InterfaceError: IM002" o "Driver not found"
- Installa l'ODBC Driver per SQL Server
- Verifica che il driver sia corretto nella connection string
- Per Windows: `ODBC Driver 18 for SQL Server` o `ODBC Driver 17 for SQL Server`

### Errore: "Login failed" o "Cannot open database"
- Verifica username e password
- Verifica che il database esista
- Verifica le regole del firewall per Azure SQL Database
- Verifica che l'utente abbia i permessi necessari

### Test vengono saltati automaticamente
- Questo è normale se `TEST_AZURE_SQL_CONNECTION_STRING` non è configurata
- I test di integrazione vengono saltati per default per evitare errori quando il database non è disponibile

## CI/CD

Per eseguire i test di integrazione in CI/CD:

1. Configura la connection string come variabile segreta nel sistema CI/CD
2. Esegui i test di integrazione solo in ambienti appropriati (non in ogni commit)
3. Considera l'uso di database containerizzati (Docker) per i test CI/CD

### Esempio per GitHub Actions:
```yaml
- name: Run integration tests
  env:
    TEST_AZURE_SQL_CONNECTION_STRING: ${{ secrets.TEST_DB_CONNECTION_STRING }}
  run: pytest tests/integration/ -v -m integration
```

