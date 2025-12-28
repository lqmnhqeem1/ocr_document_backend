import re

def run_heuristics(documents: list) -> dict:
    try:
        combined_text = " ".join(
            page["text"]
            for doc in documents
            if "ocr_text" in doc
            for page in doc["ocr_text"]
        ).lower()

        return {
            "passport_number_pattern_found": bool(
                re.search(r"[a-z]\d{7,8}", combined_text)
            ),
            "date_pattern_found": bool(
                re.search(r"\d{2}/\d{2}/\d{4}", combined_text)
            ),
            "signature_keyword_found": "signature" in combined_text
        }

    except Exception as e:
        return {
            "heuristic_error": str(e)
        }
