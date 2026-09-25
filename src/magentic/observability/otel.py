from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
def configure():
 trace.set_tracer_provider(TracerProvider());return trace.get_tracer("magentic")
