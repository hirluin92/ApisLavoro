"""
Script per trovare prompt validi nel database.
Esegui questo script per vedere quali prompt_id sono disponibili.
"""

import os
import json
import aioodbc
import asyncio
from typing import List, Dict

# Leggi la connection string da local.settings.json
def get_connection_string():
    with open('local.settings.json', 'r', encoding='utf-8') as f:
        settings = json.load(f)
        return settings['Values']['AZURE_SQL_CONNECTION_STRING']

async def find_prompts():
    """Trova i prompt esistenti nel database"""
    conn_str = get_connection_string()
    
    try:
        conn = await aioodbc.connect(dsn=conn_str)
        
        # Query per trovare i prompt con versione corrente
        # Usa solo le colonne che sappiamo esistere
        query = """
        SELECT TOP 20
            p.Id as PromptId,
            p.Name as PromptName,
            pv.Version,
            l.Code as LlmModel,
            pv.IsCurrentVersion,
            COUNT(ps.Id) as SectionCount
        FROM Prompts p
        LEFT JOIN PromptVersions pv ON p.Id = pv.PromptId
        LEFT JOIN PromptSections ps ON pv.Id = ps.PromptVersionId
        LEFT JOIN Llms l ON p.LlmId = l.Id
        WHERE pv.IsCurrentVersion = 1
        GROUP BY p.Id, p.Name, pv.Version, l.Code, pv.IsCurrentVersion
        ORDER BY p.Id
        """
        
        cursor = await conn.cursor()
        await cursor.execute(query)
        rows = await cursor.fetchall()
        
        # Ottieni i nomi delle colonne
        columns = [column[0] for column in cursor.description]
        
        print("=" * 80)
        print("PROMPT TROVATI NEL DATABASE")
        print("=" * 80)
        print()
        
        if not rows:
            print("❌ Nessun prompt trovato nel database.")
            return
        
        prompts = []
        for row in rows:
            prompt_dict = dict(zip(columns, row))
            prompts.append(prompt_dict)
            
            print(f"📌 Prompt ID: {prompt_dict['PromptId']}")
            print(f"   Nome: {prompt_dict['PromptName'] or 'N/A'}")
            print(f"   Versione: {prompt_dict['Version'] or 'N/A'}")
            print(f"   LLM Model: {prompt_dict['LlmModel'] or 'N/A'}")
            print(f"   Versione Corrente: {prompt_dict['IsCurrentVersion']}")
            print(f"   Numero Sezioni: {prompt_dict['SectionCount']}")
            print()
        
        print("=" * 80)
        print("PROMPT ID VALIDI PER I TEST:")
        print("=" * 80)
        print()
        
        # Filtra solo i prompt OPENAI con versione corrente
        openai_prompts = [p for p in prompts if p['LlmModel'] == 'OPENAI' and p['IsCurrentVersion'] == 1]
        
        if openai_prompts:
            print("✅ Prompt OPENAI con versione corrente:")
            for prompt in openai_prompts:
                print(f"   - {prompt['PromptId']} (Nome: {prompt['PromptName'] or 'N/A'})")
        else:
            print("⚠️ Nessun prompt OPENAI con versione corrente trovato.")
            print("   Ecco tutti i prompt disponibili:")
            for prompt in prompts:
                print(f"   - {prompt['PromptId']} (LLM: {prompt['LlmModel'] or 'N/A'}, Versione: {prompt['Version'] or 'N/A'})")
        
        print()
        print("=" * 80)
        print("ESEMPIO DI RICHIESTA:")
        print("=" * 80)
        if openai_prompts:
            example_id = openai_prompts[0]['PromptId']
            print(f"""
Header:
  deployment-model: INPS_gpt4o
  caller-service: genartis
  Content-Type: application/json

Body:
{{
    "prompt_id": "{example_id}",
    "llm_model_id": "OPENAI",
    "placeholder_values": {{}}
}}
""")
        else:
            print("Usa uno degli ID sopra, ma verifica che il LLM Model corrisponda.")
        
        await cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Errore durante la connessione al database: {e}")
        print()
        print("Verifica che:")
        print("1. Il file local.settings.json esista nella directory corrente")
        print("2. La connection string sia corretta")
        print("3. Il database sia accessibile")

if __name__ == "__main__":
    print("🔍 Ricerca prompt nel database...")
    print()
    asyncio.run(find_prompts())

