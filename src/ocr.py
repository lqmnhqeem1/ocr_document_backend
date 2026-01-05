import os
import pytesseract
import requests
import certifi
from pdf2image import convert_from_path
from nanonetsclient import NanonetsClient
from requests.auth import HTTPBasicAuth
from PIL import Image
from azure.core.credentials import AzureKeyCredential
from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.credentials import AzureKeyCredential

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


def ocr_azuredoc_pdf(file_path: str) -> dict:
    """
    Extract text and structured data from a PDF using Azure Document Intelligence Service.
    
    Args:
        file_path (str): Path to the PDF file
        
    Returns:
        dict: Extracted data including pages, tables, and text content
    """
    try:
        # Get Azure credentials from environment variables
        endpoint = os.getenv("AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT")
        api_key = os.getenv("AZURE_DOCUMENT_INTELLIGENCE_KEY")
        
        if not endpoint or not api_key:
            raise ValueError(
                "Azure Document Intelligence credentials not found. "
                "Please set AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT and AZURE_DOCUMENT_INTELLIGENCE_API_KEY"
            )
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Initialize Azure Document Intelligence client
        client = DocumentIntelligenceClient(endpoint=endpoint, credential=AzureKeyCredential(api_key))
        
        # Read and analyze the PDF file
        with open(file_path, "rb") as f:
            poller = client.begin_analyze_document("prebuilt-read", body=f)
            result = poller.result()
        
        # Extract data from result
        extracted_data = {
            "file_name": os.path.basename(file_path),
            "pages": len(result.pages) if result.pages else 0,
            "pages_data": []
        }
        
        # Process each page
        if result.pages:
            for page_idx, page in enumerate(result.pages):
                page_data = {
                    "page_number": page.page_number,
                    "text": "",
                    "tables": [],
                    "key_value_pairs": []
                }
                
                # Extract text from page
                if page.lines:
                    page_data["text"] = "\n".join([line.content for line in page.lines])
                
                # Extract tables from page
                if hasattr(result, 'tables') and result.tables:
                    for table in result.tables:
                        if table.bounding_regions and table.bounding_regions[0].page_number == page.page_number:
                            table_data = {
                                "rows": table.row_count,
                                "columns": table.column_count,
                                "cells": []
                            }
                            for cell in table.cells:
                                table_data["cells"].append({
                                    "row": cell.row_index,
                                    "column": cell.column_index,
                                    "content": cell.content
                                })
                            page_data["tables"].append(table_data)
                
                extracted_data["pages_data"].append(page_data)
        
        # Extract document-level key-value pairs if available
        if hasattr(result, 'key_value_pairs') and result.key_value_pairs:
            extracted_data["key_value_pairs"] = [
                {
                    "key": pair.key.content if pair.key else None,
                    "value": pair.value.content if pair.value else None
                }
                for pair in result.key_value_pairs
            ]
        
        return extracted_data
        
    except Exception as e:
        return {
            "file_name": os.path.basename(file_path),
            "error": str(e),
            "error_type": type(e).__name__
        }


def ocr_pytesseract_tiff(file_path: str) -> dict:
    """
    Extract text from a multi-page TIFF document using pytesseract.
    
    Args:
        file_path (str): Path to the TIFF file
        
    Returns:
        dict: Extracted text for each page
    """
    
    try:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        img = Image.open(file_path)
        text_pages = []
        page_num = 1
        while True:
            text = pytesseract.image_to_string(img)
            text_pages.append({
                "page": page_num,
                "text": text.strip()
            })
            page_num += 1
            try:
                img.seek(img.tell() + 1)
            except EOFError:
                break
        return {
            "file_name": os.path.basename(file_path),
            "pages": len(text_pages),
            "ocr_text": text_pages
        }
    except Exception as e:
        return {
            "file_name": os.path.basename(file_path),
            "error": str(e)
        }

def ocr_azuredoc_tiff(file_path: str) -> dict:
    """
    Extract text and structured data from a TIFF document using Azure Document Intelligence Service.
    Args:
        file_path (str): Path to the TIFF file
    Returns:
        dict: Extracted data including pages, tables, and text content
    """
    try:
        endpoint = os.getenv("AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT")
        api_key = os.getenv("AZURE_DOCUMENT_INTELLIGENCE_KEY")
        if not endpoint or not api_key:
            raise ValueError(
                "Azure Document Intelligence credentials not found. "
                "Please set AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT and AZURE_DOCUMENT_INTELLIGENCE_KEY"
            )
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        client = DocumentIntelligenceClient(endpoint=endpoint, credential=AzureKeyCredential(api_key))
        with open(file_path, "rb") as f:
            poller = client.begin_analyze_document("prebuilt-read", body=f)
            result = poller.result()
        extracted_data = {
            "file_name": os.path.basename(file_path),
            "pages": len(result.pages) if result.pages else 0,
            "pages_data": []
        }
        if result.pages:
            for page_idx, page in enumerate(result.pages):
                page_data = {
                    "page_number": page.page_number,
                    "text": "",
                    "tables": [],
                    "key_value_pairs": []
                }
                if page.lines:
                    page_data["text"] = "\n".join([line.content for line in page.lines])
                if hasattr(result, 'tables') and result.tables:
                    for table in result.tables:
                        if table.bounding_regions and table.bounding_regions[0].page_number == page.page_number:
                            table_data = {
                                "rows": table.row_count,
                                "columns": table.column_count,
                                "cells": []
                            }
                            for cell in table.cells:
                                table_data["cells"].append({
                                    "row": cell.row_index,
                                    "column": cell.column_index,
                                    "content": cell.content
                                })
                            page_data["tables"].append(table_data)
                extracted_data["pages_data"].append(page_data)
        if hasattr(result, 'key_value_pairs') and result.key_value_pairs:
            extracted_data["key_value_pairs"] = [
                {
                    "key": pair.key.content if pair.key else None,
                    "value": pair.value.content if pair.value else None
                }
                for pair in result.key_value_pairs
            ]
        return extracted_data
    except Exception as e:
        return {
            "file_name": os.path.basename(file_path),
            "error": str(e),
            "error_type": type(e).__name__
        }