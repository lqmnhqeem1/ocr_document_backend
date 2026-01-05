import os
import json
from src.ocr import ocr_pytesseract_pdf, ocr_nanonet_pdf, ocr_azuredoc_pdf, ocr_pytesseract_tiff, ocr_azuredoc_tiff
from src.heuristics import run_heuristics
from src.ai_analysis import analyze_with_ai
from src.test import test

INPUT_FOLDER = "input_docs"

def main():
    documents = []
    errors = []

    for file in os.listdir(INPUT_FOLDER):
        if file.lower().endswith(".pdf"):
            try:
                # result = ocr_pytesseract_pdf(os.path.join(INPUT_FOLDER, file))
                # result = ocr_nanonet_pdf(os.path.join(INPUT_FOLDER, file))
                result = ocr_azuredoc_pdf(os.path.join(INPUT_FOLDER, file))
                # result = ocr_pytesseract_tiff(os.path.join(INPUT_FOLDER, file))
                documents.append(result)
            except Exception as e:
                errors.append({
                    "file": file,
                    "error": str(e)
                })
        if file.lower().endswith(".tiff") or file.lower().endswith(".tif"):
            try:
                # result = ocr_pytesseract_tiff(os.path.join(INPUT_FOLDER, file))
                result = ocr_azuredoc_tiff(os.path.join(INPUT_FOLDER, file))
                documents.append(result)
            except Exception as e:
                errors.append({
                    "file": file,
                    "error": str(e)
                })
    # heuristics = run_heuristics(documents)
    # ai_result = analyze_with_ai(documents, heuristics)

    output = {
        "files_processed": [
            {
                "file_name": d.get("file_name"),
                "pages": d.get("pages")
            }
            for d in documents if "pages" in d
        ],
        # "heuristic_checks": heuristics,
        # "ai_result": ai_result,
        "errors": errors
    }

    print(json.dumps(output, indent=2))

# def main():
#     test()

if __name__ == "__main__":
    main()
