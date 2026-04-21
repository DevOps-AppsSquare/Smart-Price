# SmartPrice KW
## Price Comparison Platform for Kuwait Co-op Stores
### ISC 499 Capstone Project - Ahmad Alsaleem & Omar Sifan

## How to Run

```
python -m pip install flask requests beautifulsoup4
python app.py
```

Then open http://127.0.0.1:5000 in your browser
For Arabic: http://127.0.0.1:5000/?lang=ar

## Project Structure
```
smartprice/
  app.py              # Main Flask app (routes, search, data)
  scraper.py          # Web scraping engine
  requirements.txt    # Dependencies
  README.md
  static/
    img/
      logo.png        # App logo (512x512)
      favicon.ico     # Browser tab icon
      favicon.png     # Logo icon (64x64)
      apple-touch-icon.png
      logo-horizontal.png
  templates/
    index.html        # Home page + search results
    product.html      # Product detail page
```

## Stats
- 170 products across 14 categories
- 10 cooperative stores
- Bilingual (Arabic / English)
- AI-powered fuzzy search
- Real-time autocomplete

## Technologies
- Python Flask (backend)
- BeautifulSoup + Requests (web scraping)
- HTML/CSS/JS with Jinja2 (frontend)
- Fuzzy string matching (AI search)
