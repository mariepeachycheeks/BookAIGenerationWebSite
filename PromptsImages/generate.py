import re
import json
from pathlib import Path
from typing import List, Dict
from LMStudioClient import LMStudioClient  # <- import our new class

STORY_FILE = "story.txt"
OUTPUT_FILE = "generated_prompts.json"

# Put EXACT model name from LM Studio (ex: "qwen2.5:latest")
MODEL_NAME = "qwen2.5:latest"

DEFAULT_NEGATIVE = "ngtvH, ngtv, ngtvB"

# Initialize our local LM Studio client
client = LMStudioClient("http://127.0.0.1:1234/v1")


# ------------------------------------------------------
# Split story into pages
# ------------------------------------------------------
def load_pages(file_path: str) -> List[str]:
    text = Path(file_path).read_text(encoding="utf-8")
    text = text.replace("\r", "")

    pattern = r"(?:\*\*Page\s+\d+\*\*|Page\s+\d+)(.*?)(?=\*\*Page\s+\d+\*\*|Page\s+\d+|$)"
    raw_pages = re.findall(pattern, text, flags=re.DOTALL | re.IGNORECASE)

    return [p.strip().replace("---", "").strip() for p in raw_pages if p.strip()]


def clean_text(text: str) -> str:
    # Remove <think>...</think> (dotall to handle newlines)
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
    return text.strip()


# ------------------------------------------------------
# Extract characters using LM Studio + your model
# ------------------------------------------------------
def extract_characters(full_story: str) -> List[str]:

    system = "Extract character names only. Comma-separated. No explanations. No <think>."
    user = full_story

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


def generate_prompt_for_page(page_text: str, page_index: int, characters: List[str]) -> Dict[str, str]:

    system_prompt = """
    You are an expert art director for children's storybooks.
    Your goal is to write HIGHLY DETAILED, RICH, and VISUAL Stable Diffusion prompts.
    
    Output format MUST be exactly 3 lines:
    
    "Personnage": <Short character visual description>
    POSITIVE: <A very long, detailed, and descriptive paragraph describing the scene. Include lighting, colors, atmosphere, specific details of the environment, and character actions. Paint a picture with words.>
    NEGATIVE: <keywords>

    Do not use simple keywords. Write full, flowery, descriptive sentences (without "I think" or "This image shows").
    """

    user_prompt = f"""
    Page number: {page_index}
    Characters: {", ".join(characters)}

    Page text:
    \"\"\"
    {page_text}
    \"\"\"

    Generate for this page:
    1. "Personnage": Visual description of who is in the scene (max 10 words, TRANSLATE TO ENGLISH).
    2. POSITIVE: Main prompt in English. START with character visual details, then describe the action, then the background, lighting, and mood. Be very verbose and artistic. Translate everything to English.
    3. NEGATIVE: DEFAULT_NEGATIVE: "{DEFAULT_NEGATIVE}"

    IMPORTANT: Output ONLY the 3 lines. ALL OUTPUT MUST BE IN ENGLISH.
    """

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
    
    # Fallback if parsing fails, but try to keep it clean
    positive_text = pos_match.group(1).strip() if pos_match else out

    return {
        "positive": positive_text,
        "negative": DEFAULT_NEGATIVE  # FORCE DEFAULT as requested
    }


# ------------------------------------------------------
# Generate global story metadata (Personnage + POSITIVE)
# ------------------------------------------------------
# ------------------------------------------------------
# Generate global story metadata (Personnage + POSITIVE)
# ------------------------------------------------------
def generate_global_metadata(full_story: str) -> Dict[str, str]:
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
        "POSITIVE": pos.group(1).strip() if pos else "fantasy style, detailed"
    }


# ------------------------------------------------------
# MAIN PIPELINE
# ------------------------------------------------------
def main():

    full_text = Path(STORY_FILE).read_text(encoding="utf-8")
    pages = load_pages(STORY_FILE)

    # 1. Extract global context (Personnage + POSITIVE)
    global_meta = generate_global_metadata(full_text)
    
    # 2. Extract character names for per-page consistency
    characters = extract_characters(full_text)

    # Init result with global metadata
    result = {
        "Personnage": global_meta["Personnage"],
        "POSITIVE": global_meta["POSITIVE"],
        "NEGATIVE": DEFAULT_NEGATIVE
    }

    print(f"Global Context: {result['Personnage']} | {result['POSITIVE']}")

    for i, page in enumerate(pages, start=1):
        print(f"Generating page {i}...")
        prompts = generate_prompt_for_page(page, i, characters)
        result[f"POSITIVE_Img{i}"] = prompts["positive"]
        result[f"NEGATIVE_Img{i}"] = prompts["negative"]

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump([result], f, indent=4, ensure_ascii=False)

    print("✔ Prompts saved to", OUTPUT_FILE)


if __name__ == "__main__":
    main()
