import re

def changeJson(ai_response):

    # ai_response = original_json["ai_response"]


    clean_text = re.sub(r'<think>.*?</think>', '', ai_response, flags=re.DOTALL)


    sections = clean_text.split('---')

    pages = []
    page_number = 1
    moral_section = None

    for section in sections:
        section = section.strip()
        if section and len(section) > 20:
            clean_section = re.sub(r'\*\*Page\s*\d+\*\*', '', section)
            clean_section = re.sub(r'Page\s*\d+', '', clean_section)
            clean_section = re.sub(r'\*\*', '', clean_section)
            clean_section = re.sub(r'^[Tt]itle:\s*', '', clean_section)
            clean_section = clean_section.strip()

            # Détecter si c'est la morale
            is_moral = (
                re.search(r'\bmorale?\b', clean_section, re.IGNORECASE) or
                re.search(r'^(The\s+)?Moral', clean_section, re.IGNORECASE) or
                re.search(r'^\**La\s+morale', clean_section, re.IGNORECASE)
            )

            if clean_section:
                if is_moral:
                    # Stocker la morale séparément
                    moral_section = clean_section
                else:
                    pages.append({
                        "page": page_number,
                        "text": clean_section
                    })
                    page_number += 1

    # Ajouter la morale comme dernière page si elle existe
    if moral_section:
        pages.append({
            "page": page_number,
            "text": moral_section
        })

    return pages
