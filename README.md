# Cookpad Recipe Scraper 🍳

A comprehensive Python web scraper that extracts all published recipes from a Cookpad profile, including complete metadata, ingredients, instructions, cooking time, story, and images.

## 📊 Collection Stats

- **Total Recipes Scraped**: 481 recipes
- **Success Rate**: 100%
- **Data Completeness**: Full metadata extraction including images, ingredients, instructions, story, and cooking time
- **Coverage**: Complete profile scraping with automatic pagination

## 🚀 Features

- **Complete Recipe Extraction**: Scrapes title, story, cooking time, ingredients, instructions, and images
- **Automatic Pagination**: Discovers and processes all recipe pages automatically
- **Robust Error Handling**: Continues processing even if individual recipes fail
- **Progress Tracking**: Real-time progress updates with percentage completion
- **Auto-Save**: Saves progress every 25 recipes to prevent data loss
- **Rate Limiting**: Respectful scraping with delays to avoid overwhelming the server
- **Multiple Selector Fallbacks**: Handles different recipe page layouts gracefully
- **UTF-8 Encoding**: Proper handling of Hungarian characters and special symbols

## 📋 Requirements

```
Python 3.7+
requests
beautifulsoup4
```

## 🔧 Installation

1. Clone this repository:

```bash
git clone https://github.com/yourusername/cookpad-scraper.git
cd cookpad-scraper
```

2. Create and activate a virtual environment:

```bash
python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate
```

3. Install dependencies:

```bash
pip install requests beautifulsoup4
```

## 🏃‍♂️ Usage

Run the scraper:

```bash
python cookpad_scraper.py
```

The scraper will:

1. Discover all recipe pages from the profile (up to 50 pages)
2. Extract complete metadata from each recipe
3. Save progress automatically every 25 recipes
4. Generate a final JSON file with all recipes

## 📁 Output

The scraper generates `cookpad_full_recipes.json` containing an array of recipe objects:

```json
[
  {
    "title": "Recipe Title",
    "url": "https://cookpad.com/hu/receptek/...",
    "story": "Recipe story/description",
    "cooking_time": "30 perc",
    "images": ["https://img-global.cpcdn.com/recipes/..."],
    "ingredients": ["2 cups flour", "1 tsp salt"],
    "instructions": ["Mix ingredients...", "Bake for 30 minutes..."]
  }
]
```

## 🔍 Technical Details

### Pagination Discovery

- Automatically detects the total number of recipe pages
- Stops when 3 consecutive empty pages are found
- Handles up to 50 pages (configurable)

### Data Extraction

- **Images**: Extracts from `<picture>` elements and fallback `<img>` tags
- **Ingredients**: Multiple CSS selector fallbacks for different page layouts
- **Instructions**: Robust text extraction with proper numbering
- **Story**: Extracts from textarea placeholders or dedicated sections
- **Cooking Time**: Finds duration from labels and structured data

### Error Handling

- Individual recipe failures don't stop the entire process
- Multiple selector strategies for different recipe page formats
- Graceful handling of missing data fields
- Comprehensive logging of success/failure rates

## 📈 Performance

- **Rate Limiting**: 0.8 seconds between requests
- **Progress Tracking**: Real-time percentage completion
- **Memory Efficient**: Processes recipes one at a time
- **Auto-Save**: Prevents data loss during long-running scrapes

## 🛡️ Ethical Considerations

This scraper is designed to:

- Respect server resources with appropriate delays
- Handle errors gracefully without overwhelming the target site
- Extract publicly available data only
- Include proper User-Agent headers

## 📊 Sample Results

The scraper successfully extracted:

- **481 unique recipes** from 25 pages
- **100% success rate** with comprehensive error handling
- **Complete metadata** including images, ingredients, and instructions
- **Proper Unicode handling** for Hungarian recipe content

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

This tool is for educational and personal use only. Please respect the website's terms of service and robots.txt file. The author is not responsible for any misuse of this tool.

## 🔮 Future Enhancements

- [ ] Support for multiple profiles
- [ ] Recipe categorization and tagging
- [ ] Export to other formats (CSV, Excel)
- [ ] Recipe duplicate detection
- [ ] Image downloading and local storage
- [ ] Nutrition information extraction
- [ ] Recipe rating and review extraction

---

Built with ❤️ for the cooking community
