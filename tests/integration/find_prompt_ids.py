"""
Script per trovare gli ID dei prompt presenti nel database.
Esegui questo script per ottenere ID validi da usare nei test di integrazione.
"""
import os
import asyncio
import sys
from pathlib import Path

# Aggiungi il path del progetto
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from aioodbc import create_pool

# Connection string - usa quella dalla variabile d'ambiente o quella hardcoded
CONNECTION_STRING = os.getenv(
    "TEST_AZURE_SQL_CONNECTION_STRING",
    "Driver={ODBC Driver 17 for SQL Server};Server=tcp:az00040-genaidev-appservice01-server.database.windows.net,1433;Database=az00040-genaidev-appservice01-database;Uid=az00040-genaidev-appservice01-server-admin;Pwd=dXv$ADKQ8A$XdvfO;Encrypt=yes;TrustServerCertificate=no;Connection Timeout=30;"
)


async def find_prompt_ids():
    """Trova gli ID dei prompt presenti nel database"""
    print("🔍 Cercando prompt nel database...")
    print()
    
    try:
        async with create_pool(dsn=CONNECTION_STRING, minsize=1) as pool:
            async with pool.acquire() as conn:
                async with conn.cursor() as cursor:
                    # Query per ottenere gli ID dei prompt
                    # La struttura è: Prompts JOIN PromptVersions
                    query = """
                        SELECT TOP 10 
                            Prompts.Id, 
                            PromptVersions.Version,
                            PromptVersions.IsCurrentVersion
                        FROM Prompts 
                        JOIN PromptVersions ON Prompts.Id = PromptVersions.PromptId
                        ORDER BY PromptVersions.IsCurrentVersion DESC, Prompts.Id
                    """
                    
                    await cursor.execute(query)
                    results = await cursor.fetchall()
                    
                    if not results:
                        print("❌ Nessun prompt trovato nel database")
                        return
                    
                    print(f"✅ Trovati {len(results)} prompt (mostrati i primi 10):")
                    print()
                    print("ID\t\t\t\t\tVersion\t\tCurrent")
                    print("-" * 80)
                    
                    prompt_ids = []
                    for row in results:
                        prompt_id = row[0]
                        version = row[1] if len(row) > 1 else "N/A"
                        is_current = row[2] if len(row) > 2 else False
                        current_marker = " (CURRENT)" if is_current else ""
                        prompt_ids.append((prompt_id, version, is_current))
                        print(f"{prompt_id}\t{version}{current_marker}")
                    
                    print()
                    print("=" * 80)
                    print("ID da usare nei test:")
                    print("=" * 80)
                    if prompt_ids:
                        print(f'test_prompt_id = "{prompt_ids[0][0]}"')
                        if len(prompt_ids) > 1:
                            print(f'test_prompt_id_2 = "{prompt_ids[1][0]}"')
                        if len(prompt_ids) > 0 and prompt_ids[0][1]:
                            print(f'test_version = "{prompt_ids[0][1]}"')
                    
                    return prompt_ids
                    
    except Exception as e:
        print(f"❌ ERRORE: {type(e).__name__}: {e}")
        return None


if __name__ == "__main__":
    print("=" * 80)
    print("Trova ID Prompt nel Database")
    print("=" * 80)
    print()
    
    asyncio.run(find_prompt_ids())

