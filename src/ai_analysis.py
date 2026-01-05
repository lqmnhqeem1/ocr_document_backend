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
# You are an expert forensic document analyst specializing in detecting forged or tampered financial and official documents.

# TASK: Analyze the following document data extracted by Azure Document Intelligence and determine if the document shows signs of forgery, tampering, or inconsistencies.

# ANALYSIS FOCUS:
# 1. **Numerical Consistency**: Check if amounts in numbers match amounts in words
# 2. **Date Consistency**: Verify all dates are logical and consistent
# 3. **ID/Reference Consistency**: Check for duplicate or conflicting reference numbers
# 4. **Table Integrity**: Verify calculations in tables are mathematically correct
# 5. **Text Quality**: Look for signs of text replacement or insertion
# 6. **Format Consistency**: Check if formatting is consistent throughout the document
# 7. **Logical Flow**: Verify the document content makes logical sense
#  8. **Forgery Detection**: Detect any forgery data and not align with the user data.
#  9. **Spelling and Grammar**: any spelling errors, grammatical errors, or any other errors in the document.
#  10. **Inconsistencies**: any other inconsistencies in the document. or incomplete sentences.
#  11. **Student ID**: check if the student ID is consistent accross the documents.
#  13. **Name**: check if the name is consistent accross the documents.
#  14. **Date of Birth**: check if the date of birth is consistent accross the documents.
#  15. **Gender**: check if the gender is consistent accross the documents.
#  16. **Race**: check if the race is consistent accross the documents.
#  17. **Nationality**: check if the nationality is consistent accross the documents.
#  18. **Address**: check if the address is consistent accross the documents.
#  19. ** If the inconsistencies are found, please provide the page number and the content of the inconsistency.
#  20. ** If the inconsistencies are found, the confidence rate should be low. 
 
#  DOCUMENT DATA:
#  This is the EXACT JSON response from Azure Document Intelligence (raw, unprocessed):
#  ---
#  {json.dumps(documents)}
#  ---

# REQUIRED RESPONSE FORMAT:
# Verdict: [GENUINE/SUSPICIOUS]
# Confidence: [0-100]%
# Issues Found: [List specific issues, or 'None' if genuine]
# Key Evidence: [Main evidence supporting your verdict]
# Recommendation: [Brief recommendation for next steps]

# Be thorough but concise. Focus on concrete evidence of tampering or inconsistencies.
# """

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
