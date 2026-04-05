from fastapi import FastAPI
from pydantic import BaseModel
from google import genai
from rag import get_similar, save_user_data
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = genai.Client(api_key=api_key)

class Input(BaseModel):
    text: str
    user_id: str

@app.post("/extract")
@app.post("/extract")
def extract(data: Input):
    user_text = data.text[:2000]

    context = get_similar(user_text, data.user_id)

    prompt = f"""
Context from past meetings (for reference only):
{context}

Current transcript:
{user_text}

Rules:
- Extract ONLY real tasks
- Do NOT guess or create fake tasks
- If no tasks found, return []
- Assign priority:
  - High → today, tonight, ASAP, immediately, urgent
  - Medium → tomorrow, this week, specific day (Monday, Friday)
  - Low → no deadline

Return STRICT JSON:
[
  {{
    "person": "",
    "task": "",
    "deadline": "",
    "priority": ""
  }}
]
"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )


        result = response.text if hasattr(response, "text") else str(response)

    except Exception as e:
        print("🔥 ERROR:", e)

        result = """
        [
          {
            "person": "System",
            "task": "API quota exceeded / error",
            "deadline": "-",
            "priority": "High"
          }
        ]
        """

    save_user_data(data.user_id, user_text)

    return {"result": result}