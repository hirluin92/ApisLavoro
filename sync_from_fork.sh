#!/bin/bash
# Script per sincronizzare il progetto locale con il fork mantenendo le configurazioni locali

echo "=== Sincronizzazione progetto da fork ==="
echo ""
echo "Questo script ti aiuterà a sincronizzare il progetto mantenendo le configurazioni locali."
echo ""

# Colori per output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Verifica che siamo in un repository git
if [ ! -d .git ]; then
    echo "Errore: Questo non è un repository git!"
    exit 1
fi

# Backup del file local.settings.json
if [ -f local.settings.json ]; then
    echo -e "${YELLOW}Creando backup di local.settings.json...${NC}"
    cp local.settings.json local.settings.json.backup
    echo -e "${GREEN}Backup creato: local.settings.json.backup${NC}"
fi

echo ""
echo "Prossimi passi manuali:"
echo "1. Aggiungi il fork come remote (se non già presente):"
echo "   git remote add fork <URL_DEL_FORK>"
echo ""
echo "2. Fetch dal fork:"
echo "   git fetch fork"
echo ""
echo "3. Merge selettivo (sostituisci 'branch-name' con il branch del fork):"
echo "   git merge fork/branch-name --no-commit"
echo ""
echo "4. Se ci sono conflitti, risolvili mantenendo le tue configurazioni locali"
echo ""
echo "5. Ripristina local.settings.json se necessario:"
echo "   git checkout --ours local.settings.json"
echo ""
echo "6. Completa il merge:"
echo "   git commit"
echo ""



