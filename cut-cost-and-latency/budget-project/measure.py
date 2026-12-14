"""Measure actual Gemini usage and elapsed time for two small MCP workflows."""
import asyncio,json,os,sys,time
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai.errors import APIError
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
root=Path(__file__).resolve().parent
keypath=Path(os.environ.get('COURSE_ENV_FILE',str(root/'.env')))
load_dotenv(keypath/'.env' if keypath.is_dir() else keypath)
MODEL='gemini-3.5-flash-lite'
class Meter:
 def __init__(self,client,steps,output):
  self.client=client;self.step_limit=steps;self.output_limit=output;self.calls=[];self.attempts=0
 def generate(self,prompt):
  if len(self.calls)>=self.step_limit:raise RuntimeError('Model-step budget reached')
  n=self.client.models.count_tokens(model=MODEL,contents=prompt).total_tokens
  if n>1024:raise RuntimeError('Input-token budget reached')
  started=time.perf_counter()
  for attempt in range(3):
   self.attempts+=1
   try:
    r=self.client.models.generate_content(model=MODEL,contents=prompt,config={'max_output_tokens':self.output_limit,'temperature':0});break
   except APIError as e:
    if e.code not in (429,500,503) or attempt==2:raise
    time.sleep(3*2**attempt)
  u=r.usage_metadata
  self.calls.append({'input_tokens':u.prompt_token_count or 0,'output_tokens':u.candidates_token_count or 0,'total_tokens':u.total_token_count or 0,'seconds':round(time.perf_counter()-started,3)})
  if r.candidates and 'MAX_TOKENS' in str(r.candidates[0].finish_reason):raise RuntimeError('Generation cap cut off the answer; reject it and review the budget')
  if not r.text:raise RuntimeError('No answer returned within generation budget')
  return r.text
def quality(answer):
 text=answer.lower()
 checks={'server': 'server' in text,'client':'client' in text,'tools':'tool' in text,'source_1':'[1]' in text,'source_2':'[2]' in text}
 return {'checks':checks,'passed':all(checks.values()),'warning':'Presence checks only; inspect the answer for correctness.'}
async def variant(session,client,optimized):
 meter=Meter(client,1 if optimized else 2,128 if optimized else 256)
 tool_lists=0;cache_hits=0;cached=None
 async def tools():
  nonlocal tool_lists,cache_hits,cached
  if optimized and cached is not None:cache_hits+=1;return cached
  result=await session.list_tools();tool_lists+=1
  if optimized:cached=result
  return result
 started=time.perf_counter()
 await tools()
 if optimized:
  results=await asyncio.gather(session.call_tool('read_source',{'source_id':1}),session.call_tool('read_source',{'source_id':2}))
 else:
  results=[await session.call_tool('read_source',{'source_id':i}) for i in (1,2)]
 sources='\n'.join(r.content[0].text for r in results)
 if not optimized:
  facts=await asyncio.to_thread(meter.generate,'Extract both facts from these fixed course sources. Preserve their [1] and [2] markers. Do not add any other facts.\n'+sources)
 else:facts=sources
 await tools()
 answer=await asyncio.to_thread(meter.generate,'Use only the supplied facts. Write two short sentences explaining how MCP servers and clients relate. Include the words server, client and tools. Cite the facts using [1] and [2].\n'+facts)
 elapsed=time.perf_counter()-started
 return {'version':'Optimized' if optimized else 'Baseline','model':MODEL,'model_step_limit':meter.step_limit,'output_token_limit_per_call':meter.output_limit,'input_token_limit_per_call':1024,'model_calls':len(meter.calls),'attempts':meter.attempts,'tool_list_requests':tool_lists,'local_cache_hits':cache_hits,'tool_calls':2,'parallel_tools':optimized,'seconds':round(elapsed,3),'input_tokens':sum(c['input_tokens'] for c in meter.calls),'output_tokens':sum(c['output_tokens'] for c in meter.calls),'total_tokens':sum(c['total_tokens'] for c in meter.calls),'answer':answer,'quality':quality(answer),'calls':meter.calls}
async def main():
 client=genai.Client(api_key=os.environ.get('GEMINI_API_KEY') or os.environ.get('GOOGLE_API_KEY'))
 async with stdio_client(StdioServerParameters(command=sys.executable,args=[str(root/'tool_server.py')])) as streams:
  async with ClientSession(*streams) as session:
   await session.initialize()
   rows=[await variant(session,client,False),await variant(session,client,True)]
 report={'recorded_at':time.strftime('%Y-%m-%dT%H:%M:%S'),'model':MODEL,'source':'two supplied course fixtures','rows':rows,'notes':['One paired live run; latency varies.','No dollar-cost claim: counts are measured usage, not an invoice.','Tool-list cache is local application reuse, not Gemini context caching.','Usage totals are returned metadata; failed-request token usage may be unavailable.','Case checks are necessary examples, not proof of factual correctness.']}
 (root/'measured-run.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 print('Live paired run complete: budgets, actual usage, elapsed seconds and answer checks saved')
if __name__=='__main__':asyncio.run(main())
