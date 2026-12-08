import pymupdf


def extract_assembled_paragraphs(pdf_path, password=None, start_page=13, top_margin=50, bottom_margin=0):
    doc = pymupdf.open(pdf_path)

    if doc.needs_pass and password:
        if not doc.authenticate(password):
            raise ValueError("Mot de passe incorrect.")

    paragraphs = []
    start_index = max(0, start_page - 1)

    for page_index in range(start_index, len(doc)):
        page = doc[page_index]
        current_page_number = page_index + 1
        page_height = page.rect.height

        blocks = page.get_text("blocks")

        for block in blocks:
            x0, y0, x1, y1, text, block_no, block_type = block

            if block_type != 0:
                continue
            if y0 < top_margin or y1 > (page_height - bottom_margin):
                continue

            clean_text = " ".join(text.split())
            if not clean_text:
                continue

            if paragraphs:
                last_item = paragraphs[-1]
                last_text = last_item["text"]

                if not last_text.endswith(('.', '!', '?', ':', '»', '"')):
                    if last_text.endswith('-'):
                        last_item["text"] = last_text[:-1] + clean_text
                    else:
                        last_item["text"] = last_text + " " + clean_text

                    last_item["end_page"] = current_page_number
                    continue

            paragraphs.append({
                "start_page": current_page_number,
                "end_page": current_page_number,
                "text": clean_text
            })

    doc.close()
    return paragraphs
