from functools import cache
import json
from typing import Tuple, Any, Optional, Dict
from langchain_openai import AzureChatOpenAI
from logics.completion_service_base import CompletionServiceBase
from models.apis.completion_request import CompletionRequest
from models.apis.completion_response import CompletionResponse
from models.configurations.openai import OpenAISettings
from models.configurations.prompt_retrieval import PromptRetrievalSettings
from models.configurations.storage import BlobStorageSettings
from services.logging import Logger
from langchain_core.prompts import ChatPromptTemplate
from services.prompt_service import a_get_prompt_by_id
from services.storage import a_read_blob_content  # Per retrocompatibilità metodo legacy
import costants.event_type as event_types
#from langchain_core.output_parsers import JsonOutputParser
 
@cache
def get_completion_client(endpoint: str,
                          deployment_model: str,
                          api_version: str,
                          key: str,
                          temperature: float,
                          tokens: int):
    llm_client = AzureChatOpenAI(azure_endpoint=endpoint,
                                 azure_deployment=deployment_model,
                                 api_version=api_version,
                                 api_key=key,
                                 temperature=temperature, 
                                 max_tokens=tokens)
    return llm_client


class CompletionServiceOpenAI(CompletionServiceBase):
    @staticmethod
    def model_id():
            return "OPENAI"
    
    async def a_get_prompt(self, container: str, id: str) -> str:
        content = await a_read_blob_content(container, id + ".txt")
        return content
    
    async def _retrieve_prompt_with_migration(
        self,
        prompt_id: str,
        version: Optional[str],
        placeholder_values: dict,
        logger: Logger
    ) -> Tuple[Any, str, bool]:
        """
        Recupera prompt con strategia migrazione: SQL PRIMA, Storage fallback.
        
        Logica:
        - STEP 1: Prova SQL (metodo NUOVO, preferito)
        - STEP 2: Se SQL fallisce E READ_FROM_STORAGE=true, fallback a Storage (metodo VECCHIO)
        - STEP 3: Se anche Storage fallisce, errore
        
        READ_FROM_STORAGE:
        - true: Abilita fallback a Storage se SQL fallisce
        - false: SOLO SQL, no fallback (errore se SQL fallisce)
        
        Returns:
            Tuple (prompt_data, metodo_usato, placeholder_risolti)
            - prompt_data: Dati prompt
            - metodo_usato: "sql" | "storage_fallback"
            - placeholder_risolti: True se già risolti (SQL), False se da risolvere (Storage)
        """
        # Leggi direttamente da os.getenv per essere sicuri
        import os
        raw_value = os.getenv("READ_FROM_STORAGE", "false")
        # Converti esplicitamente
        read_from_storage = raw_value.lower() in ('true', '1', 'yes', 'on') if isinstance(raw_value, str) else bool(raw_value)
        
        logger.info(f"🔍 DEBUG: READ_FROM_STORAGE raw={raw_value}, converted={read_from_storage}")
        logger.info(f"Prompt retrieval: prompt_id={prompt_id}, READ_FROM_STORAGE={read_from_storage}")
        
        # ═══════════════════════════════════════════════════════════
        # STEP 1: Prova SQL PRIMA (metodo NUOVO, preferito)
        # ═══════════════════════════════════════════════════════════
        logger.info("🚀 Attempting SQL retrieval (PRIMARY method)...")
        try:
            prompt_data = await self._retrieve_from_sql(
                prompt_id, version, placeholder_values, logger
            )
            logger.info("✅ SQL retrieval SUCCESSFUL")
            return prompt_data, "sql", True  # Placeholder GIÀ risolti da Jinja2
            
        except Exception as sql_error:
            logger.warning(f"⚠️ SQL retrieval FAILED: {sql_error}")
            
            # ═══════════════════════════════════════════════════════════
            # STEP 2: Fallback a Storage (solo se abilitato)
            # ═══════════════════════════════════════════════════════════
            if read_from_storage:
                logger.info("🔄 SQL failed, attempting Storage fallback (READ_FROM_STORAGE=true)...")
                try:
                    prompt_data = await self._retrieve_from_storage(prompt_id, logger)
                    logger.warning("✅ Storage fallback SUCCESSFUL")
                    return prompt_data, "storage_fallback", False  # Placeholder NON risolti (da risolvere con LangChain)
                    
                except Exception as storage_error:
                    logger.error(f"❌ Storage fallback FAILED: {storage_error}")
                    raise ValueError(
                        f"Both SQL and Storage retrieval failed for prompt_id='{prompt_id}'. "
                        f"SQL error: {sql_error}. Storage error: {storage_error}"
                    )
            else:
                # ═══════════════════════════════════════════════════════════
                # STEP 3: Errore (no fallback disponibile)
                # ═══════════════════════════════════════════════════════════
                logger.error(f"❌ SQL retrieval FAILED and READ_FROM_STORAGE=false (no fallback)")
                raise ValueError(
                    f"SQL retrieval failed for prompt_id='{prompt_id}'. "
                    f"Error: {sql_error}. "
                    f"Hint: Set READ_FROM_STORAGE=true to enable Storage fallback during migration."
                )
    
    async def _retrieve_from_storage(
        self,
        prompt_id: str,
        logger: Logger
    ) -> Any:
        """
        Recupero da Blob Storage (metodo VECCHIO).
        """
        storage_settings = BlobStorageSettings()
        
        # Aggiungi .txt se manca
        file_name = prompt_id if prompt_id.endswith('.txt') else f"{prompt_id}.txt"
        
        logger.info(f"Reading from Storage: container={storage_settings.prompt_container}, file={file_name}")
        
        # Leggi file
        prompt_template = await a_read_blob_content(
            storage_settings.prompt_container,
            file_name
        )
        
        # Verifica che il file esista
        if prompt_template is None:
            raise ValueError(f"Prompt file '{file_name}' not found in Storage container '{storage_settings.prompt_container}'")
        
        # Parsing manuale formato [SYSTEM][USER][ASSISTANT]
        prompt_sections = self.extract_sections(prompt_template)
        
        # Converti in formato SQL
        return self._convert_storage_to_sql_format(prompt_sections)
    
    async def _retrieve_from_sql(
        self,
        prompt_id: str,
        version: Optional[str],
        placeholder_values: dict,
        logger: Logger
    ) -> Any:
        """
        Recupero da SQL Database (metodo NUOVO).
        """
        # Logger non espone debug: usiamo info per tracciare il recupero SQL
        logger.info(f"Reading from SQL: prompt_id={prompt_id}, version={version}")
        
        prompt_data = await a_get_prompt_by_id(
            prompt_id=prompt_id,
            logger=logger,
            prompt_version=version,
            context=placeholder_values,
            resolve_jinja=True
        )
        
        return prompt_data
    
    def _convert_storage_to_sql_format(self, prompt_sections: list) -> Any:
        """
        Converte formato Storage in formato SQL per compatibilità.
        """
        from models.apis.prompt_response import PromptEditorResponseBody, PromptMessage
        
        # Converti sezioni in messaggi
        messages = [
            PromptMessage(
                role=section['type'],
                content=section['content']
            )
            for section in prompt_sections
        ]
        
        # Parametri LLM di default
        openai_settings = OpenAISettings()
        
        # Crea oggetto compatibile
        return PromptEditorResponseBody(
            id="storage-source",
            label="storage",
            version="1.0.0",
            llm_model="OPENAI",
            prompt=messages,
            parameters=[],
            model_parameters={
                "temperature": openai_settings.completion_temperature,
                "max_length": openai_settings.completion_tokens
            },
            validation_messages=[]
        )
    
    async def a_execute(self, request: CompletionRequest, logger: Logger, secret: str, config: Optional[Dict[str, Optional[str]]] = None) -> CompletionResponse:
        
        # Lettura parametri di configurazione
        openai_settings = OpenAISettings()
        
        # Recupero con migrazione soft
        prompt_data, method_used, placeholders_resolved = await self._retrieve_prompt_with_migration(
            prompt_id=request.prompt_id,
            version=request.version,
            placeholder_values=request.placeholder_values,
            logger=logger
        )
        
        logger.info(f"📊 Prompt retrieved: method={method_used}, placeholders_resolved={placeholders_resolved}")
        
        # Costruisci prompt per LangChain (già risolto da Jinja2)
        prompt = ChatPromptTemplate.from_messages([
            (msg.role.lower(), msg.content) 
            for msg in prompt_data.prompt
        ])
        
        # Usa parametri dal prompt se disponibili, altrimenti usa settings
        if isinstance(prompt_data.model_parameters, dict):
            temperature = prompt_data.model_parameters.get('temperature', openai_settings.completion_temperature)
            max_tokens = prompt_data.model_parameters.get('max_length', openai_settings.completion_tokens)
        else:
            temperature = getattr(prompt_data.model_parameters, 'temperature', openai_settings.completion_temperature)
            max_tokens = getattr(prompt_data.model_parameters, 'max_length', openai_settings.completion_tokens)
        
        # Determina deployment_model con priorità: header > secretmap.json > env variable
        deployment_model = openai_settings.deployment_model
        model_source = "environment variable"
        
        # Priorità 2: secretmap.json (se config presente e ha model)
        if config and config.get("model"):
            deployment_model = config["model"]
            model_source = "secretmap.json"
        
        # Priorità 1: header (sovrascrive tutto)
        if request.deployment_model:
            deployment_model = request.deployment_model
            model_source = "header"
        
        logger.info(f"🤖 Using deployment model: {deployment_model} (from {model_source})")
        
        # Determina api_version con priorità: secretmap.json > env variable
        api_version = openai_settings.api_version
        if config and config.get("api_version"):
            api_version = config["api_version"]
            logger.info(f"📌 Using API version: {api_version} (from secretmap.json)")
        
        # Log dettagliato per debug 404
        logger.info(f"🔍 DEBUG - Endpoint: {openai_settings.completion_endpoint}")
        logger.info(f"🔍 DEBUG - Deployment: {deployment_model}")
        logger.info(f"🔍 DEBUG - API Version: {api_version}")
        logger.info(f"🔍 DEBUG - Full URL will be: {openai_settings.completion_endpoint}/openai/deployments/{deployment_model}/chat/completions?api-version={api_version}")
        
        llm = get_completion_client(
            openai_settings.completion_endpoint,
            deployment_model,
            api_version,
            secret,
            temperature,
            max_tokens
        )
        
        chain = prompt | llm.with_retry() #| JsonOutputParser()
        
        result = None
        try:
            # LangChain risolve sempre i placeholder che trova nel template.
            # Jinja2 risolve solo placeholder Jinja2 ({{variable}}), non LangChain ({variable}).
            # Quindi passiamo sempre placeholder_values a LangChain.
            logger.info(f"🔧 Invoking LangChain with placeholder_values: {list(request.placeholder_values.keys()) if request.placeholder_values else 'empty'}")
            invoke_params = request.placeholder_values or {}
            
            result = await chain.ainvoke(invoke_params)
        except Exception as ex:
            logger.exception(ex)
            raise Exception(f"OpenAI generic error: {str(ex)}")
        

        if "```json" in result.content[:7]:
            result.content = result.content[7:-3]
        
        response = CompletionResponse()
        
        try:
            json_data = json.loads(result.content)
            
            logger.track_event(event_types.llm_answer_generation_response_event,
                            {"answer": result.json()})
            
            response.answer = json_data
        except json.JSONDecodeError:
            response.answer = {"text": json.dumps(result.content)}
        
        # Aggiungi informazioni sul model/version utilizzati
        api_version_source = "environment variable"
        if config and config.get("api_version"):
            api_version_source = "secretmap.json"
        
        response.model_info = {
            "deployment_model": deployment_model,
            "model_source": model_source,
            "api_version": api_version,
            "api_version_source": api_version_source,
            "endpoint": openai_settings.completion_endpoint
        }
        
        return response
        