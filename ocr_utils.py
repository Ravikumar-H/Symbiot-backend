import pytesseract
from PIL import Image
import numpy as np

# Set tesseract command path
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def perform_ocr(image: Image.Image):
    # Use pytesseract to extract words with bounding boxes.
    data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
    results = {}

    for i, text in enumerate(data['text']):
        if not text or not text.strip():
            continue

        block_num = data['block_num'][i]
        par_num = data['par_num'][i]
        line_num = data['line_num'][i]
        key = (block_num, par_num, line_num)

        x = data['left'][i]
        y = data['top'][i]
        w = data['width'][i]
        h = data['height'][i]
        conf_value = data.get('conf', [])[i]
        try:
            conf = float(conf_value)
        except (TypeError, ValueError):
            conf = 0.0

        if key not in results:
            results[key] = {
                'text': text.strip(),
                'bbox': [x, y, x + w, y + h],
                'confidence': conf,
            }
        else:
            entry = results[key]
            entry['text'] += ' ' + text.strip()
            entry['bbox'][0] = min(entry['bbox'][0], x)
            entry['bbox'][1] = min(entry['bbox'][1], y)
            entry['bbox'][2] = max(entry['bbox'][2], x + w)
            entry['bbox'][3] = max(entry['bbox'][3], y + h)
            entry['confidence'] = max(entry['confidence'], conf)

    ocr_results = []
    for entry in results.values():
        x1, y1, x2, y2 = entry['bbox']
        bbox = [[x1, y1], [x2, y1], [x2, y2], [x1, y2]]
        ocr_results.append((bbox, entry['text'], entry['confidence']))

    if not ocr_results:
        width, height = image.size
        bbox = [[0, 0], [width, 0], [width, height], [0, height]]
        return [(bbox, pytesseract.image_to_string(image), 1.0)]

    return ocr_results