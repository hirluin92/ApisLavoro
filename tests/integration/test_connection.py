"""
Script di test per verificare la connessione al database Azure SQL.

Uso:
    python tests/integration/test_connection.py

Oppure imposta TEST_AZURE_SQL_CONNECTION_STRING e esegui:
    pytest tests/integration/test_connection.py -v
"""
import os
import asyncio
import sys
from pathlib import Path

# Aggiungi il path del progetto
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from aioodbc import create_pool


async def test_connection():
    """Testa la connessione al database usando TEST_AZURE_SQL_CONNECTION_STRING"""
    connection_string = os.getenv("TEST_AZURE_SQL_CONNECTION_STRING")
    
    if not connection_string:
        print("❌ ERRORE: TEST_AZURE_SQL_CONNECTION_STRING non configurata")
        print("\nConfigura la variabile d'ambiente con:")
        print("PowerShell:")
        print('  $env:TEST_AZURE_SQL_CONNECTION_STRING = "Driver={ODBC Driver 17 for SQL Server};Server=tcp:az00040-genaidev-appservice01-server.database.windows.net,1433;Database=az00040-genaidev-appservice01-database;Uid=az00040-genaidev-appservice01-server-admin;Pwd=LA_TUA_PASSWORD;Encrypt=yes;TrustServerCertificate=no;Connection Timeout=30;"')
        print("\nVedi tests/integration/CONFIGURAZIONE_AZURE.md per dettagli")
        return False
    
    print(f"🔌 Tentativo di connessione al database...")
    print(f"   Server: {_extract_server_from_connection_string(connection_string)}")
    print(f"   Database: {_extract_database_from_connection_string(connection_string)}")
    
    try:
        async with create_pool(dsn=connection_string, minsize=1) as pool:
            print("✅ Pool di connessioni creato con successo")
            
            async with pool.acquire() as conn:
                print("✅ Connessione acquisita")
                
                async with conn.cursor() as cursor:
                    # Test query semplice
                    await cursor.execute("SELECT @@VERSION AS SQLVersion, DB_NAME() AS DatabaseName")
                    result = await cursor.fetchone()
                    
                    if result:
                        print(f"✅ Query eseguita con successo!")
                        print(f"   Versione SQL Server: {result[0][:50]}...")
                        print(f"   Database corrente: {result[1]}")
                    
                    # Test query per verificare se ci sono prompt
                    await cursor.execute("SELECT COUNT(*) FROM Prompts")
                    prompt_count = await cursor.fetchone()
                    if prompt_count:
                        print(f"✅ Trovati {prompt_count[0]} prompt nel database")
                    
                    return True
                    
    except Exception as e:
        print(f"❌ ERRORE di connessione: {type(e).__name__}: {e}")
        print("\nPossibili cause:")
        print("1. Driver ODBC non installato - Installa 'ODBC Driver 18 for SQL Server'")
        print("2. Firewall di Azure SQL - Aggiungi il tuo IP nelle regole del firewall")
        print("3. Credenziali errate - Verifica username e password")
        print("4. Server name errato - Deve essere: server.database.windows.net")
        print("\nVedi tests/integration/CONFIGURAZIONE_AZURE.md per dettagli")
        return False


def _extract_server_from_connection_string(conn_str: str) -> str:
    """Estrae il nome del server dalla connection string"""
    for part in conn_str.split(';'):
        if part.strip().startswith('Server='):
            return part.split('=')[1].strip()
    return "N/A"


def _extract_database_from_connection_string(conn_str: str) -> str:
    """Estrae il nome del database dalla connection string"""
    for part in conn_str.split(';'):
        if part.strip().startswith('Database='):
            return part.split('=')[1].strip()
    return "N/A"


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
        print("   Puoi ora eseguire i test di integrazione con:")
        print("   pytest tests/integration/ -v -m integration")
    else:
        print("❌ Test fallito - Verifica la configurazione")
    print("=" * 60)
    
    sys.exit(0 if success else 1)

