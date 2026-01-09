from dataclasses import asdict, is_dataclass
import json
from logging import getLogger
import azure.functions as func
from azure.monitor.events.extension import track_event as track_custom_event

from opentelemetry.context import attach, detach
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator
from pydantic import BaseModel

class LoggerBuilder:
    def __init__(self, name: str, context: func.Context):
        self.name = name
        self.context = context

    def __enter__(self):
        functions_current_context = {
            "traceparent": self.context.trace_context.Traceparent,
            "tracestate": self.context.trace_context.Tracestate
        }
        parent_context = TraceContextTextMapPropagator().extract(
            carrier=functions_current_context
        )
        self.token = attach(parent_context)
        return Logger(self.name, self.context.invocation_id, self.context.trace_context.Traceparent.split('-')[1])

    def __exit__(self, *args):
        detach(self.token)
    
 
class Logger:
    def __init__(self, name: str, invocation_id: str, operation_id: str):
        self.logger = getLogger(name)
        self.invocation_id = invocation_id
        self.operation_id = operation_id

    def info(self, message):
        self.logger.info(message, extra={"InvocationId": self.invocation_id})

    def warning(self, message):
        self.logger.warning(message, extra={"InvocationId": self.invocation_id})

    def error(self, message):
        self.logger.error(message, extra={"InvocationId": self.invocation_id})

    def exception(self, message):
        self.logger.exception(message, extra={"InvocationId": self.invocation_id})

    def track_event(self, event_name: str, properties: dict):
        properties.update({"InvocationId": self.invocation_id})
        for k,v in properties.items():
            if isinstance(v, BaseModel):
                properties[k] = v.model_dump_json()
            elif is_dataclass(v):
                properties[k] = json.dumps(asdict(v), ensure_ascii=False)
            elif v is None:
                properties[k] = ''
            elif type(v) not in [bytes, str, int, float]:
                try:
                    properties[k] = json.dumps(v, ensure_ascii=False)
                except:
                    properties[k] = str(v)
        track_custom_event(event_name, properties)

    def get_operation_id(self):
        return self.operation_id
    
    def get_invocation_id(self):
        return self.invocation_id