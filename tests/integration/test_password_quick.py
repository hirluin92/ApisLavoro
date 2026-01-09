"""
Test rapido della connessione con password specifica.
"""
import os
import asyncio
import sys
from pathlib import Path

# Aggiungi il path del progetto
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from aioodbc import create_pool

# Connection string con la password fornita
# Nota: Usa Driver 17 perché è quello installato sul sistema
CONNECTION_STRING = (
    "Driver={ODBC Driver 17 for SQL Server};"
    "Server=tcp:az00040-genaidev-appservice01-server.database.windows.net,1433;"
    "Database=az00040-genaidev-appservice01-database;"
    "Uid=az00040-genaidev-appservice01-server-admin;"
    "Pwd=dXv$ADKQ8A$XdvfO;"
    "Encrypt=yes;"
    "TrustServerCertificate=no;"
    "Connection Timeout=30;"
)


async def test_connection():
    """Testa la connessione al database"""
    print("🔌 Tentativo di connessione al database...")
    print(f"   Server: az00040-genaidev-appservice01-server.database.windows.net")
    print(f"   Database: az00040-genaidev-appservice01-database")
    print()
    
    try:
        async with create_pool(dsn=CONNECTION_STRING, minsize=1) as pool:
            print("✅ Pool di connessioni creato con successo")
            
            async with pool.acquire() as conn:
                print("✅ Connessione acquisita")
                
                async with conn.cursor() as cursor:
                    # Test query semplice
                    await cursor.execute("SELECT @@VERSION AS SQLVersion, DB_NAME() AS DatabaseName")
                    result = await cursor.fetchone()
                    
                    if result:
                        print(f"✅ Query eseguita con successo!")
                        print(f"   Versione SQL Server: {result[0][:80]}...")
                        print(f"   Database corrente: {result[1]}")
                    
                    # Test query per verificare se ci sono prompt
                    try:
                        await cursor.execute("SELECT COUNT(*) FROM Prompts")
                        prompt_count = await cursor.fetchone()
                        if prompt_count:
                            print(f"✅ Trovati {prompt_count[0]} prompt nel database")
                    except Exception as e:
                        print(f"⚠️  Tabella 'Prompts' non trovata o errore: {e}")
                    
                    return True
                    
    except Exception as e:
        print(f"❌ ERRORE di connessione: {type(e).__name__}: {e}")
        print("\nPossibili cause:")
        print("1. Driver ODBC non installato - Installa 'ODBC Driver 18 for SQL Server'")
        print("2. Firewall di Azure SQL - Aggiungi il tuo IP nelle regole del firewall")
        print("3. Credenziali errate - Verifica username e password")
        print("4. Server name errato")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("Test Connessione Database Azure SQL")
    print("=" * 60)
    print()
    
    success = asyncio.run(test_connection())
    
    print()
    print("=" * 60)
    if success:
        print("✅ Test completato con successo!")
        print("   La password funziona correttamente!")
    else:
        print("❌ Test fallito - Verifica la configurazione")
    print("=" * 60)
    
    sys.exit(0 if success else 1)

