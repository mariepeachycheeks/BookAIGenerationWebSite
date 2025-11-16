import re

def changeJson(ai_response):
    
    # ai_response = original_json["ai_response"]
    
    
    clean_text = re.sub(r'<think>.*?</think>', '', ai_response, flags=re.DOTALL)
    
    
    sections = clean_text.split('---')
    
    pages = []
    page_number = 1
    
    for section in sections:
        section = section.strip()
        if section and len(section) > 20:  
            clean_section = re.sub(r'\*\*Page\s*\d+\*\*', '', section)
            clean_section = re.sub(r'Page\s*\d+', '', clean_section)
            clean_section = re.sub(r'\*\*', '', clean_section)
            clean_section = clean_section.strip()
            
            if clean_section:
                pages.append({
                    "page": page_number,
                    "text": clean_section
                })
                page_number += 1
    
    return pages
