# Istruzioni per Sincronizzare il Progetto dal Fork

## Situazione
- **Progetto locale**: Configurato per funzionare in locale (NON è un repository Git)
- **Fork DevOps**: Più aggiornato nelle funzionalità, configurato per DevOps

## ⚠️ IMPORTANTE: Questo progetto NON è un repository Git

Poiché il progetto locale non è un repository Git, useremo un approccio manuale o inizializzeremo Git.

## Strategia di Sincronizzazione

### Metodo 1: Inizializza Git e Usa Merge (Consigliato se vuoi tracciare le modifiche)

1. **Inizializza Git nel progetto locale**
   ```bash
   git init
   git add .
   git commit -m "Stato iniziale progetto locale"
   ```

2. **Aggiungi il fork come remote**
   ```bash
   git remote add fork <URL_DEL_FORK>
   ```

3. **Fetch dal fork**
   ```bash
   git fetch fork
   ```

4. **Merge selettivo**
   ```bash
   # Sostituisci 'develop' o 'main' con il branch del fork
   git merge fork/develop --no-commit --no-ff
   ```

5. **Proteggi i file di configurazione locale**
   ```bash
   # Ripristina local.settings.json dalla tua versione
   git checkout --ours local.settings.json
   ```

6. **Completa il merge**
   ```bash
   git add .
   git commit -m "Merge da fork: aggiornamento funzionalità mantenendo config locale"
   ```

### Metodo 2: Sincronizzazione Manuale (Senza Git)

1. **Crea un backup del progetto locale**
   ```bash
   # Crea una cartella di backup
   mkdir ../backup-progetto-locale
   xcopy /E /I /Y . ..\backup-progetto-locale\
   ```

2. **Clona o scarica il fork in una cartella temporanea**
   ```bash
   # Opzione A: Se hai accesso Git al fork
   cd ..
   git clone <URL_DEL_FORK> fork-temporaneo
   
   # Opzione B: Scarica come ZIP e estrailo
   ```

3. **Copia i file dal fork** (escludendo configurazioni):
   - File Python (`.py`) - **sovrascrivi quelli esistenti**
   - File di test - **sovrascrivi quelli esistenti**
   - File di documentazione - **sovrascrivi quelli esistenti**
   - `requirements.txt` - **confronta e aggiorna manualmente**
   - `host.json` - **confronta e aggiorna manualmente se necessario**

4. **NON copiare questi file** (mantieni le tue versioni):
   - ✅ `local.settings.json` - **MANTIENI LA TUA VERSIONE**
   - ✅ Altri file di configurazione locale se presenti

5. **Confronta e aggiorna manualmente**:
   - `requirements.txt` - verifica nuove dipendenze
   - `host.json` - verifica se ci sono nuove configurazioni da aggiungere
   - File di configurazione che potrebbero essere cambiati

## File da Proteggere (NON Sovrascrivere)

⚠️ **IMPORTANTE**: Questi file devono essere preservati durante la sincronizzazione:

- ✅ `local.settings.json` - **MANTIENI SEMPRE LA TUA VERSIONE**
- ✅ Eventuali altri file di configurazione locale
- ✅ File di backup o temporanei che hai creato

## Lista di Controllo per Sincronizzazione Manuale

Prima di copiare i file, crea questa lista:

### File da SOVRASCRIVERE (copia dal fork):
- [ ] Tutti i file `.py` nella root e nelle sottocartelle
- [ ] File di test in `tests/`
- [ ] File di documentazione (`.md`)
- [ ] `function_app.py`
- [ ] `host.json` (ma confronta prima!)

### File da CONFRONTARE (non sovrascrivere direttamente):
- [ ] `requirements.txt` - confronta e unisci le dipendenze
- [ ] `host.json` - verifica nuove configurazioni
- [ ] `.gitignore` - verifica nuove regole
- [ ] `pytest.ini` - verifica nuove configurazioni

### File da MANTENERE (NON toccare):
- [x] `local.settings.json` - **MAI sovrascrivere**
- [x] File di backup

## Verifica Post-Merge

Dopo il merge, verifica che:

1. ✅ Il progetto funzioni in locale
   ```bash
   func start
   ```

2. ✅ I test passino
   ```bash
   pytest
   ```

3. ✅ Le dipendenze siano aggiornate
   ```bash
   pip install -r requirements.txt
   ```

## Rollback

Se qualcosa va storto:

### Se hai inizializzato Git:
```bash
# Annulla il merge
git merge --abort

# Oppure torna al commit precedente
git reset --hard HEAD~1
```

### Se hai fatto sincronizzazione manuale:
```bash
# Ripristina dal backup
cd ..
rmdir /S /Q GenAiAsPlatform_AZ00040_funapp-apis
xcopy /E /I /Y backup-progetto-locale GenAiAsPlatform_AZ00040_funapp-apis
cd GenAiAsPlatform_AZ00040_funapp-apis
```

## Note Importanti

- ⚠️ **NON committare mai `local.settings.json`** - è già nel `.gitignore`
- ⚠️ **Verifica sempre le dipendenze** in `requirements.txt` dopo il merge
- ⚠️ **Testa sempre in locale** prima di considerare il merge completato

