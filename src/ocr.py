import os
import pytesseract
import requests
import certifi
from pdf2image import convert_from_path
from nanonetsclient import NanonetsClient
from requests.auth import HTTPBasicAuth
#from azure.ai.documentintelligence import DocumentAnalysisClient
#from azure.core.credentials import AzureKeyCredential

def ocr_pytesseract_pdf(file_path: str) -> dict:
    try:
        pages = convert_from_path(file_path)
        text_pages = []

        for i, page in enumerate(pages):
            text = pytesseract.image_to_string(page)
            text_pages.append({
                "page": i + 1,
                "text": text.strip()
            })

        return {
            "file_name": os.path.basename(file_path),
            "pages": len(pages),
            "ocr_text": text_pages
        }

    except Exception as e:
        return {
            "file_name": os.path.basename(file_path),
            "error": str(e)
        }


def ocr_nanonet_pdf(file_path: str) -> dict:
    os.environ["SSL_CERT_FILE"] = certifi.where()
    print("SSL cert file set to:", certifi.where())

    if not os.path.exists(file_path):
        raise FileNotFoundError(file_path)

    # api_key = os.getenv("NANONETS_API_KEY")

    model_id = "2f1075da-d74e-4042-9886-c74969757e43"

    url = f"https://app.nanonets.com/api/v2/OCR/Model/{model_id}/LabelFile/"

    with open(file_path, "rb") as f:
        response = requests.post(
            url,
            auth=("6de9fc9e-e078-11f0-8056-6ee997848803", ""),
            files={"file": f},
            verify=certifi.where(),
            timeout=60
        )

    if response.status_code != 200:
        raise RuntimeError(
            f"Nanonets OCR failed [{response.status_code}]: {response.text}"
        )

    return {
        "file_name": os.path.basename(file_path),
        "ocr_result": response.json()
    }