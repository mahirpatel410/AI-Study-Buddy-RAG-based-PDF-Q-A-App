import requests
from .config import GROQ_API_KEY,GROQ_URL,GROQ_MODEL

def chat(system,user,max_tokens=700):
    if not GROQ_API_KEY: raise RuntimeError('GROQ_API_KEY is not configured. Add it to backend/.env.')
    response=requests.post(GROQ_URL,headers={'Authorization':f'Bearer {GROQ_API_KEY}'},json={'model':GROQ_MODEL,'messages':[{'role':'system','content':system},{'role':'user','content':user}],'temperature':0.2,'max_tokens':max_tokens},timeout=45)
    response.raise_for_status(); return response.json()['choices'][0]['message']['content']
