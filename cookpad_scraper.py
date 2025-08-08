import requests
from bs4 import BeautifulSoup
import json
import time

BASE_URL = "https://cookpad.com"
PROFILE_URL = "https://cookpad.com/hu/felhasznalok/6659384/receptek"

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0",
    "Accept-Language": "hu-HU,hu;q=0.9"
})

def get_recipe_links(profile_url, max_pages=50):  # Increased to handle 481 recipes
    all_links = []
    page = 1
    consecutive_empty_pages = 0
    
    print(f"🔍 Starting to discover all recipes from profile...")
    
    while page <= max_pages:
        # Add page parameter to URL
        if '?' in profile_url:
            current_url = f"{profile_url}&page={page}"
        else:
            current_url = f"{profile_url}?page={page}"
            
        print(f"📄 Scraping page {page}...")
        response = session.get(current_url)
        
        if response.status_code != 200:
            print(f"❌ Failed to load page {page} (status: {response.status_code}), stopping pagination")
            break
            
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Try alternative selectors for recipe links
        page_links = []
        for link in soup.select("a[href*='/hu/receptek/']"):
            href = link.get("href")
            if isinstance(href, str) and href.startswith("/hu/receptek/"):
                full_url = BASE_URL + href
                page_links.append(full_url)
        
        # Remove "create new recipe" links and other non-recipe URLs
        page_links = [link for link in page_links if 
                     "/uj" not in link and 
                     "create_recipe" not in link and
                     "?for=" not in link and
                     "via=" not in link]
        
        print(f"   Found {len(page_links)} recipe links on page {page}")
        
        # If no new links found, increment empty page counter
        if not page_links:
            consecutive_empty_pages += 1
            print(f"   No recipes found on page {page} (empty page {consecutive_empty_pages}/3)")
            
            # If we hit 3 consecutive empty pages, we've likely reached the end
            if consecutive_empty_pages >= 3:
                print("🏁 Reached end of recipes (3 consecutive empty pages)")
                break
        else:
            consecutive_empty_pages = 0  # Reset counter if we found recipes
            all_links.extend(page_links)
            
        page += 1
        
        # Add a small delay between page requests to be respectful
        time.sleep(0.5)
    
    # Remove duplicates while preserving order
    unique_links = list(dict.fromkeys(all_links))
    print(f"📊 Total unique recipe links discovered: {len(unique_links)}")
    return unique_links

def parse_recipe(url):
    response = session.get(url)
    soup = BeautifulSoup(response.text, "html.parser")

    h1_tag = soup.select_one("h1")
    title = h1_tag.get_text(strip=True) if h1_tag else "No title found"

    # Recipe story/description
    story_textarea = soup.select_one('textarea[placeholder*="Ird le a recept tortenetet"]')
    story = story_textarea.get_text(strip=True) if story_textarea else ""
    
    # Recipe images
    images = []
    
    # Try to find picture elements
    picture_elements = soup.select("picture")
    for picture in picture_elements:
        # Look for img tag inside picture
        img = picture.select_one("img")
        if img and img.get("src"):
            src = img.get("src")
            if isinstance(src, str):
                if src.startswith("//"):
                    src = "https:" + src
                elif src.startswith("/"):
                    src = BASE_URL + src
                images.append(src)
    
    # If no pictures found, try regular img tags
    if not images:
        img_elements = soup.select("img")
        for img in img_elements:
            src = img.get("src")
            if src and isinstance(src, str):
                # More comprehensive filtering - look for recipe-related images
                if (any(keyword in src.lower() for keyword in ["recipe", "food", "dish", "cooking", "cookpad"]) or 
                    any(cls in str(img.get("class", "")).lower() for cls in ["recipe", "food", "dish", "main"]) or
                    "recipe" in str(img.get("alt", "")).lower()):
                    if src.startswith("//"):
                        src = "https:" + src
                    elif src.startswith("/"):
                        src = BASE_URL + src
                    images.append(src)
    
    # Remove duplicates and limit to reasonable number
    images = list(dict.fromkeys(images))[:5]  # Keep max 5 unique images
    
    # Cooking time - simplified approach
    cooking_time = ""
    cooking_time_elements = soup.select('label:contains("Mennyi ideig keszul")')
    if not cooking_time_elements:
        # Try broader search
        for element in soup.find_all(text=True):
            if "Mennyi ideig keszul" in str(element):
                parent = element.parent
                if parent:
                    # Look for nearby input or time information
                    sibling = parent.find_next_sibling()
                    if sibling:
                        cooking_time = sibling.get_text(strip=True)
                break

    # Ingredients
    ingredients = [
        li.get_text(strip=True)
        for li in soup.select(".ingredient-list li")
    ]

    # Instructions - try multiple selectors
    instructions = []
    
    # Try original selector
    steps = soup.select(".step-list .step")
    if steps:
        instructions = [step.get_text(strip=True) for step in steps]
    else:
        # Try alternative selectors
        selectors_to_try = [
            ".recipe-steps li",
            ".steps li", 
            ".instructions li",
            ".step",
            "ol li",
            "[class*='step']",
            "[class*='instruction']"
        ]
        
        for selector in selectors_to_try:
            steps = soup.select(selector)
            if steps:
                instructions = [step.get_text(strip=True) for step in steps if step.get_text(strip=True)]
                break
    
    print(f"Found {len(instructions)} instructions for: {title}")

    return {
        "title": title,
        "url": url,
        "story": story,
        "cooking_time": cooking_time,
        "images": images,
        "ingredients": ingredients,
        "instructions": instructions
    }

# Main flow
print("🍳 COOKPAD RECIPE SCRAPER - FULL COLLECTION MODE")
print("=" * 60)

# Discover all recipe links
recipe_links = get_recipe_links(PROFILE_URL)  # Remove max_pages limit to get all
recipes = []
failed_recipes = []

if not recipe_links:
    print("❌ No recipe links found. Exiting.")
    exit()

print(f"\n🚀 Starting to scrape {len(recipe_links)} recipes...")
print("=" * 60)

# Process each recipe
for i, link in enumerate(recipe_links, 1):
    try:
        # Progress indicator
        progress = f"[{i:3d}/{len(recipe_links)}]"
        percentage = f"({i/len(recipe_links)*100:.1f}%)"
        
        print(f"{progress} {percentage} Processing: {link}")
        
        recipe = parse_recipe(link)
        recipes.append(recipe)
        
        # Show success with recipe title
        title = recipe['title'][:50] + "..." if len(recipe['title']) > 50 else recipe['title']
        print(f"    ✅ {title}")
        
        # Save progress every 25 recipes
        if i % 25 == 0:
            with open("cookpad_full_recipes.json", "w", encoding="utf-8") as f:
                json.dump(recipes, f, ensure_ascii=False, indent=2)
            print(f"    💾 Progress saved ({i} recipes)")
        
        # Respectful delay
        time.sleep(0.8)
        
    except Exception as e:
        failed_recipes.append({"url": link, "error": str(e)})
        print(f"    ❌ Failed: {str(e)[:50]}...")
        
        # Continue with next recipe instead of stopping
        continue

# Final save
print("\n" + "=" * 60)
print("💾 Saving final results...")

with open("cookpad_full_recipes.json", "w", encoding="utf-8") as f:
    json.dump(recipes, f, ensure_ascii=False, indent=2)

# Save failed recipes for review
if failed_recipes:
    with open("failed_recipes.json", "w", encoding="utf-8") as f:
        json.dump(failed_recipes, f, ensure_ascii=False, indent=2)

# Final statistics
print(f"🎉 SCRAPING COMPLETE!")
print(f"   ✅ Successfully scraped: {len(recipes)} recipes")
print(f"   ❌ Failed to scrape: {len(failed_recipes)} recipes")
print(f"   📊 Success rate: {len(recipes)/(len(recipes)+len(failed_recipes))*100:.1f}%")
print(f"   💾 Saved to: cookpad_full_recipes.json")
if failed_recipes:
    print(f"   ⚠️  Failed URLs saved to: failed_recipes.json")
