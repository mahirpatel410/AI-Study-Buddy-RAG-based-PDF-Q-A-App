import os
from dotenv import load_dotenv
load_dotenv()
GROQ_API_KEY=os.getenv('GROQ_API_KEY','')
GROQ_URL='https://api.groq.com/openai/v1/chat/completions'
GROQ_MODEL=os.getenv('GROQ_MODEL','llama-3.1-8b-instant')
DATA_DIR=os.getenv('DATA_DIR','./data')
CHROMA_DIR=os.path.join(DATA_DIR,'chroma')
MAX_FILE_MB=int(os.getenv('MAX_FILE_MB','20'))
ALLOWED_ORIGINS=os.getenv('ALLOWED_ORIGINS','http://localhost:5173').split(',')
