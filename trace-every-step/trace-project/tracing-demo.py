"""Instructor build source: real MCP subprocess, Gemini call, OTLP export."""
import asyncio, json, os, sys, time
from pathlib import Path
from opentelemetry import trace, propagate
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

provider=TracerProvider(resource=Resource.create({'service.name':'mcp-source' if '--server' in sys.argv else 'newsroom-team'}))
provider.add_span_processor(SimpleSpanProcessor(OTLPSpanExporter(endpoint='http://localhost:4318/v1/traces')))
trace.set_tracer_provider(provider)
tracer=trace.get_tracer('course-tracing')

if '--server' in sys.argv:
    from mcp.server.fastmcp import FastMCP
    server=FastMCP('Course Sources')
    @server.tool()
    def read_source(topic: str, trace_context: dict[str,str]) -> str:
        with tracer.start_as_current_span('source.read',context=propagate.extract(trace_context)) as span:
            span.set_attribute('course.fixture',True)
            time.sleep(.25)
            return 'Course fixture: MCP connects AI applications to tools and data. A client calls tools exposed by a server.'
    server.run()
else:
    from dotenv import load_dotenv
    from google import genai
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    credential=Path(__file__).with_name('.env')
    load_dotenv(credential/'.env' if credential.is_dir() else credential)
    async def main():
        client=genai.Client(api_key=os.environ.get('GEMINI_API_KEY') or os.environ.get('GOOGLE_API_KEY'))
        with tracer.start_as_current_span('newsroom.run') as root:
            async with stdio_client(StdioServerParameters(command=sys.executable,args=[__file__,'--server'])) as streams:
                async with ClientSession(*streams) as session:
                    await session.initialize()
                    with tracer.start_as_current_span('agent.researcher'):
                        results=[]
                        for number in range(2):
                            with tracer.start_as_current_span('mcp.call_tool') as call:
                                call.set_attribute('tool.name','read_source')
                                call.set_attribute('course.duplicate_candidate',number==1)
                                carrier={};propagate.inject(carrier)
                                result=await session.call_tool('read_source',{'topic':'MCP','trace_context':carrier})
                                results.append(result.content[0].text)
                    with tracer.start_as_current_span('agent.writer'):
                        with tracer.start_as_current_span('model.generate') as model:
                            model.set_attribute('gen_ai.request.model','gemini-3.5-flash-lite')
                            answer=client.models.generate_content(model='gemini-3.5-flash-lite',contents='Summarize these course fixture facts in two sentences. Use only supplied facts: '+results[0])
                            text=answer.text
            tid=format(root.get_span_context().trace_id,'032x')
        provider.force_flush()
        out={'trace_id':tid,'answer':text,'model':'gemini-3.5-flash-lite','source':'local course fixture','repeat_calls':2}
        Path(__file__).with_name('run-result.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
        print('Live run complete. Trace:',tid)
    asyncio.run(main())
