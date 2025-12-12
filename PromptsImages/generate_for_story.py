"""
Script d'intégration pour générer les prompts d'images à partir d'une histoire
Ce script est appelé par la route Flask pour créer le fichier prompts.json
"""
import sys
import re
import json
from pathlib import Path
from typing import List, Dict
from LMStudioClient import LMStudioClient

# Configuration
MODEL_NAME = "qwen/qwen2.5-vl-7b"
DEFAULT_NEGATIVE = "ngtvH, ngtv, ngtvB"

# Initialize LM Studio client
client = LMStudioClient("http://10.42.189.132:1234/v1")

print(f"Using model: {MODEL_NAME}")


def clean_text(text: str) -> str:
    """Remove <think>...</think> tags and extra whitespace"""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
    return text.strip()


def parse_story_pages(story_json: str) -> List[Dict]:
    """
    Parse the story content.
    1. Tries to parse as standard JSON.
    2. If that fails, treats it as raw text and splits by paragraphs to create pages.
    """
    # 1. Nettoyage de base (<think> tags)
    cleaned_content = clean_text(story_json)

    # --- TENTATIVE 1 : PARSING JSON ---
    try:
        # On cherche les crochets [] pour isoler le JSON
        start_idx = cleaned_content.find('[')
        end_idx = cleaned_content.rfind(']') + 1

        if start_idx != -1 and end_idx != -1:
            json_candidate = cleaned_content[start_idx:end_idx]
            return json.loads(json_candidate)
        
        # Si pas de crochets, on essaie de parser tout le contenu (cas d'un dict unique)
        return json.loads(cleaned_content)

    except (json.JSONDecodeError, ValueError):
        # --- TENTATIVE 2 : MODE SAUVETAGE (TEXTE BRUT) ---
        print("Warning: Input is not valid JSON. Switching to Raw Text parsing.")
        
        # On découpe le texte par paragraphes (doubles sauts de ligne)
        # On ignore les lignes trop courtes ou vides
        paragraphs = [
            p.strip() for p in cleaned_content.split('\n\n') 
            if p.strip() and len(p.strip()) > 10
        ]

        # Si le découpage par \n\n ne donne rien, on essaie par \n simple
        if not paragraphs:
             paragraphs = [p.strip() for p in cleaned_content.split('\n') if p.strip()]

        # On reconstruit une structure de "pages" artificielle
        pages = []
        for i, text in enumerate(paragraphs, start=1):
            pages.append({
                "page": i,
                "text": text
            })
            
        if pages:
            print(f"SUCCESS: Recovered {len(pages)} pages from raw text.")
            return pages
        
        print("Error: Could not parse JSON and could not extract text pages.")
        return []
    except Exception as e:
        print(f"ERROR: Unexpected error in parsing: {e}")
        return []


def extract_characters(pages: List[Dict]) -> List[str]:
    """Extract character names from the full story using LM Studio"""
    full_story = "\n".join([page.get('text', '') for page in pages])

    system = "Extract character names only. Comma-separated. No explanations. No <think>."
    user = full_story[:2000]  # Limit context size

    try:
        out = client.chat(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user}
            ],
            temperature=0.1,
            max_tokens=200
        )

        out = clean_text(out)
        return [c.strip() for c in out.split(",") if c.strip()]
    except Exception as e:
        print(f"Warning: Could not extract characters: {e}")
        return []


def generate_global_metadata(pages: List[Dict]) -> Dict[str, str]:
    """Generate global metadata (Personnage + POSITIVE) for the story"""
    full_story = "\n".join([page.get('text', '') for page in pages])

    system_prompt = """
    You are an expert art director.
    Analyze the provided story text and extract ONLY the main character.
    1. "Personnage": A detailed visual description of the main character TRANSLATED TO ENGLISH. Specify species, clothes, and key features found IN THE TEXT. Max 10 words. output MUST be English.
    2. "POSITIVE": A brief visual description of the main character + art style keywords in English.

    Output format specific (2 lines only):
    Personnage: <English description>
    POSITIVE: <English keywords>

    No <think>. No explanations. Only use facts from the story. ALL OUTPUT MUST BE IN ENGLISH.
    """

    try:
        out = client.chat(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": full_story[:2000]}
            ],
            temperature=0.3,
            max_tokens=200
        )

        out = clean_text(out)

        pers = re.search(r"Personnage:\s*(.*)", out, re.IGNORECASE)
        pos = re.search(r"POSITIVE:\s*(.*)", out, re.IGNORECASE)

        return {
            "Personnage": pers.group(1).strip() if pers else "Unknown Character",
            "POSITIVE": pos.group(1).strip() if pos else "children's storybook illustration, colorful, friendly, magical"
        }
    except Exception as e:
        print(f"Warning: Could not generate global metadata: {e}")
        return {
            "Personnage": "Story Character",
            "POSITIVE": "children's storybook illustration, colorful, friendly, magical"
        }


def generate_prompt_for_page(page_text: str, page_index: int, characters: List[str]) -> Dict[str, str]:
    """Generate a detailed prompt for a single page"""

    system_prompt = """
    You are an expert art director for children's storybooks.
    Your goal is to write HIGHLY DETAILED, RICH, and VISUAL Stable Diffusion prompts.

    Output format MUST be exactly 2 lines:

    POSITIVE: <A very long, detailed, and descriptive paragraph describing the scene. Include lighting, colors, atmosphere, specific details of the environment, and character actions. Paint a picture with words.>
    NEGATIVE: <keywords>

    Do not use simple keywords. Write full, flowery, descriptive sentences (without "I think" or "This image shows").
    """

    user_prompt = f"""
    Page number: {page_index}
    Characters: {", ".join(characters) if characters else "story characters"}

    Page text:
    \"\"\"
    {page_text}
    \"\"\"

    Generate for this page:
    1. POSITIVE: Main prompt in English. START with character visual details, then describe the action, then the background, lighting, and mood. Be very verbose and artistic. Translate everything to English.
    2. NEGATIVE: DEFAULT_NEGATIVE: "{DEFAULT_NEGATIVE}"

    IMPORTANT: Output ONLY the 2 lines. ALL OUTPUT MUST BE IN ENGLISH.
    """

    try:
        out = client.chat(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=800
        )

        out = clean_text(out)

        # Robust parsing
        pos_match = re.search(r"POSITIVE:\s*(.*)", out, re.IGNORECASE)

        # Fallback if parsing fails
        positive_text = pos_match.group(1).strip() if pos_match else out

        return {
            "positive": positive_text,
            "negative": DEFAULT_NEGATIVE
        }
    except Exception as e:
        print(f"WARNING: Warning: Could not generate prompt for page {page_index}: {e}")
        return {
            "positive": f"{page_text}, children's storybook art, colorful illustration, fantasy style",
            "negative": DEFAULT_NEGATIVE
        }


def generate_prompts_json(story_json: str, story_id: int, output_path: str) -> bool:
    """
    Main function to generate prompts.json from story JSON

    Args:
        story_json: JSON string containing the story pages
        story_id: ID of the story
        output_path: Path where to save the prompts.json file

    Returns:
        bool: True if successful, False otherwise
    """
    print(f"\n{'='*60}")
    print(f"🎨 Generating image prompts for Story #{story_id}...")
    print(f"{'='*60}\n")

    # Parse story pages
    print(f"Parsing story JSON...")
    print(f"   JSON type: {type(story_json)}")
    print(f"   JSON length: {len(story_json) if story_json else 0} chars")

    pages = parse_story_pages(story_json)
    if not pages:
        print("Error: Could not parse story pages")
        return False

    print(f"Successfully parsed {len(pages)} pages")
    for i, page in enumerate(pages[:3], 1):  # Show first 3 pages as sample
        text_preview = page.get('text', '')[:50]
        print(f"   Page {i}: {text_preview}...")

    # Extract global metadata
    print("\n🔍 Extracting global metadata...")
    global_meta = generate_global_metadata(pages)

    # Extract characters
    print("👥 Extracting characters...")
    characters = extract_characters(pages)
    print(f"   Found characters: {', '.join(characters) if characters else 'None'}")

    # Initialize result with global metadata
    result = {
        "Personnage": f"Story_{story_id}",
        "POSITIVE": global_meta["POSITIVE"],
        "NEGATIVE": DEFAULT_NEGATIVE
    }

    # Generate prompts for each page (skip first page which is the title)
    for i, page in enumerate(pages, start=1):
        # Skip the first page (title)
        if i == 1:
            print(f"SKIPPING: Skipping page 1 (title page)...")
            continue

        print(f"🖼️  Generating prompt for page {i}...")
        page_text = page.get('text', '')
        prompts = generate_prompt_for_page(page_text, i, characters)
        # Generate image numbers starting from 1 (even though we skip page 1)
        img_num = i - 1
        result[f"POSITIVE_Img{img_num}"] = prompts["positive"]
        result[f"NEGATIVE_Img{img_num}"] = prompts["negative"]

    # Save to file
    try:
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump([result], f, indent=2, ensure_ascii=False)

        print(f"SUCCESS: Prompts saved to {output_path}")
        return True
    except Exception as e:
        print(f"ERROR: Error saving file: {e}")
        return False


if __name__ == "__main__":
    # For testing purposes
    if len(sys.argv) < 4:
        print("Usage: python generate_for_story.py <story_json> <story_id> <output_path>")
        sys.exit(1)

    story_json = sys.argv[1]
    story_id = int(sys.argv[2])
    output_path = sys.argv[3]

    success = generate_prompts_json(story_json, story_id, output_path)
    sys.exit(0 if success else 1)
