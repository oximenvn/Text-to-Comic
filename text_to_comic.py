import os
import requests
import json
import urllib.parse
from dotenv import load_dotenv
from PIL import Image
from io import BytesIO

load_dotenv()

# --- CONFIGURATION ---
POLLINATIONS_API_KEY = os.getenv("POLLINATIONS_API_KEY", "")

INPUT_STORY_FILE = "story.txt"          # The file containing the story text
COVER_IMAGE_URL = ""                    # The URL to the cover image used as style reference
OUTPUT_DIR = "comic_output"             # Directory to save the generated comic images and markdown

def generate_comic_script(story_text):
    """
    Uses Pollinations Text API to break down the story into scenes.
    Returns a list of dictionaries with 'image_prompt' and 'caption'.
    """
    prompt = f"""
Convert the following story text into a sequence of scenes for a comic book.
For each scene, provide two fields:
1. "image_prompt": A highly detailed English prompt describing the visual scene for an image generation model. Mention the visual style matching a comic book. Keep descriptions vivid.
2. "caption": A short Vietnamese text for the comic caption/dialogue.

Story Text:
{story_text}

Return ONLY a valid JSON array of objects. Example:
[
  {{"image_prompt": "A young hero standing on a hill, looking at a distant castle, fantasy comic art style", "caption": "Chàng dũng sĩ trẻ tuổi đứng trên ngọn đồi ngắm nhìn lâu đài xa xăm."}}
]
"""
    print("Generating comic script from story...")
    
    # URL encode the prompt for the GET request
    encoded_prompt = urllib.parse.quote(prompt)
    
    # We use model=openai and json=true to ensure JSON output
    url = f"https://gen.pollinations.ai/text/{encoded_prompt}?model=gemini-fast&json=true"
    
    headers = {}
    if POLLINATIONS_API_KEY:
        headers["Authorization"] = f"Bearer {POLLINATIONS_API_KEY}"
        
    try:
        response = requests.get(url, headers=headers, timeout=60)
        response.raise_for_status()
        
        # Parse the response text as JSON
        try:
            scenes = response.json()
            return scenes
        except json.JSONDecodeError:
            # Sometime the model returns markdown JSON block, let's clean it
            text = response.text.strip()
            if text.startswith("```json"):
                text = text[7:]
            if text.endswith("```"):
                text = text[:-3]
            scenes = json.loads(text.strip())
            return scenes

    except Exception as e:
        print(f"Error generating comic script: {e}")
        # Print the raw text if possible for debugging
        if 'response' in locals():
            print(f"Raw response: {response.text}")
        return []

def generate_scene_image(scene_index, image_prompt, cover_image_url):
    """
    Uses Pollinations Image API to generate an image for the scene.
    Saves it to the output directory.
    """
    print(f"Generating image for Scene {scene_index + 1}...")
    
    # Enhance the prompt slightly for consistency
    full_prompt = f"{image_prompt}, comic book style, highly detailed, vivid colors"
    encoded_prompt = urllib.parse.quote(full_prompt)
    
    # Generate URL with model kontext or seedream capable of handling reference images. 
    # model options from docs supporting image: kontext, gptimage, seedream, klein, nanobanana
    model = "flux" 
    
    # Base URL
    url = f"https://gen.pollinations.ai/image/{encoded_prompt}?model={model}&width=1024&height=1024&seed=42"
    
    # If a cover image URL is provided, append it as a reference
    if cover_image_url:
        encoded_image_url = urllib.parse.quote(cover_image_url)
        url += f"&image={encoded_image_url}"
    
    headers = {}
    if POLLINATIONS_API_KEY:
        headers["Authorization"] = f"Bearer {POLLINATIONS_API_KEY}"
        
    try:
        response = requests.get(url, headers=headers, timeout=60)
        response.raise_for_status()
        
        # Save image
        image_filename = f"scene_{scene_index + 1:03d}.jpg"
        image_path = os.path.join(OUTPUT_DIR, image_filename)
        
        with open(image_path, "wb") as f:
            f.write(response.content)
            
        return image_filename
    except Exception as e:
        print(f"Error generating image for Scene {scene_index + 1}: {e}")
        return None

def create_comic(story_text, cover_image_url):
    """
    Main pipeline to convert the story text and cover image into a comic.
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    scenes = generate_comic_script(story_text)
    
    if not scenes:
        print("Failed to generate scenes from the story text.")
        return
        
    print(f"Successfully generated {len(scenes)} scenes. Generating images...")
    
    markdown_content = "# Comic Book\n\n"
    
    if cover_image_url:
        markdown_content += f"## Ảnh bìa tham khảo\n![Cover Image]({cover_image_url})\n\n"
    
    for i, scene in enumerate(scenes):
        image_prompt = scene.get('image_prompt', '')
        caption = scene.get('caption', f"Cảnh {i+1}")
        
        print(f"\n--- Scene {i+1} ---")
        print(f"Prompt: {image_prompt}")
        print(f"Caption: {caption}")
        
        image_filename = generate_scene_image(i, image_prompt, cover_image_url)
        
        if image_filename:
            markdown_content += f"### Cảnh {i+1}\n"
            markdown_content += f"![Scene {i+1}]({image_filename})\n\n"
            markdown_content += f"> {caption}\n\n"
            markdown_content += "---\n\n"
            
    # Save the markdown file
    md_path = os.path.join(OUTPUT_DIR, "comic.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(markdown_content)
        
    print(f"\nComic generation complete! Output saved to {OUTPUT_DIR}")
    print(f"Open {md_path} to view your comic.")

if __name__ == "__main__":
    story_text = ""
    
    # Try reading from story.txt
    if os.path.exists(INPUT_STORY_FILE):
        with open(INPUT_STORY_FILE, "r", encoding="utf-8") as f:
            story_text = f.read().strip()
            
    if not story_text:
        # Provide a default sample story if no file exists
        print(f"No text found in {INPUT_STORY_FILE}. Using a sample story.")
        story_text = """
Ngày xửa ngày xưa, tại một vương quốc xa xôi có một con rồng lửa khổng lồ tên là Ignis ngủ vùi trong hang tối. 
Một ngày nọ, một cô bé dũng cảm tên là Lyra quyết định đánh thức con rồng để nhờ nó giúp đỡ xua đuổi những con quái vật bóng tối đang đe dọa ngôi làng. 
Khi Lyra đối mặt với Ignis, con rồng gầm lên giận dữ, phễu ra những tràng lửa. Tuy nhiên, bằng sự đồng cảm và một bài hát êm dịu, Lyra đã thu phục được con rồng. 
Cuối cùng, Ignis bay lượn trên bầu trời, thổi lửa thiêu rụi bọn quái vật bóng tối, mang lại bình yên cho vương quốc.
"""
        # Create story.txt for the user
        with open(INPUT_STORY_FILE, "w", encoding="utf-8") as f:
            f.write(story_text.strip())
            
    print("--- TEXT TO COMIC GENERATOR ---")
    
    # You can update COVER_IMAGE_URL here.
    # We will use a default blank or ignore if none provided
    cover_image_url = COVER_IMAGE_URL if COVER_IMAGE_URL else input("Enter cover image URL (or press Enter to skip): ").strip()
    
    create_comic(story_text, cover_image_url)
