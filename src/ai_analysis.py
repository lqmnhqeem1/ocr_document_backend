import os
import json
from dotenv import load_dotenv
from openai import AzureOpenAI

load_dotenv()

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION")
)

DEPLOYMENT_NAME = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME")


def analyze_with_ai(documents: list, heuristics: dict) -> dict:
    try:
        prompt = f"""
You are a financial document verification AI.

INPUT:
1. OCR results from multiple related documents
2. Heuristic checks output

TASKS:
- Identify document type for each file (passport, eCOM, supporting)
- Cross-check identity consistency across documents
- Detect mismatch, forgery indicators, or missing information
- Produce a final verification decision
- Identify passport no for all documents are matched
- Identify the name for all documents are matched

OUTPUT:
Return STRICT JSON in the 
following schema:

{{
  "documents_analysis": [
    {{
      "file_name": "",
      "document_type": "",
      "summary": ""
    }}
  ],
  "ai_analysis": {{
    "risk_score": 0.0,
    "explanation": ""
  }},
  "final_decision": {{
    "status": "APPROVED | FLAGGED | REJECTED",
    "confidence_score": 0.0,
    "recommended_action": ""
  }}
}}

OCR DATA:
{json.dumps(documents)}

HEURISTICS:
{json.dumps(heuristics)}
"""
#         prompt = f"""
# You are a financial document verification AI.

# INPUT:

#         """

        response = client.chat.completions.create(
            model=DEPLOYMENT_NAME,
            messages=[
                {"role": "system", "content": "You must return valid JSON only."},
                {"role": "user", "content": prompt}
            ]
        )

        return json.loads(response.choices[0].message.content)

    except Exception as e:
        return {
            "ai_error": str(e)
        }
