import azure.functions as func
import logging
import os
import ocr
import prompt
import search
import completion
import health_check

# Configura Azure Monitor solo se il modulo è disponibile e la connection string è presente
try:
    from azure.monitor.opentelemetry import configure_azure_monitor
    azure_monitor_available = True
except ImportError:
    azure_monitor_available = False
    logging.warning("azure.monitor.opentelemetry module not found. Azure Monitor will not be configured.")

applicationinsights_connection_string = os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING")
if azure_monitor_available and applicationinsights_connection_string:
    try:
        configure_azure_monitor()
        logging.info("Azure Monitor configured successfully")
    except Exception as e:
        logging.warning(f"Failed to configure Azure Monitor: {e}. Continuing without monitoring.")
elif not azure_monitor_available:
    logging.warning("Azure Monitor module not available. Install azure-monitor-opentelemetry to enable monitoring.")
elif not applicationinsights_connection_string:
    logging.warning("APPLICATIONINSIGHTS_CONNECTION_STRING not found. Azure Monitor will not be configured.")

# # See https://stackoverflow.com/a/78739419
logging.getLogger().setLevel(logging.INFO)
logging.getLogger("azure.core.pipeline.policies.http_logging_policy").setLevel(logging.WARNING)
if azure_monitor_available:
    logging.getLogger("azure.monitor.opentelemetry.exporter.export").setLevel(logging.WARNING)

app = func.FunctionApp()

app.register_functions(ocr.bp)
app.register_functions(search.bp)
app.register_functions(completion.bp)
app.register_functions(prompt.bp)
app.register_functions(health_check.bp)