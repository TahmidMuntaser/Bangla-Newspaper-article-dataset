import time
import json
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

# ALL CATEGORIES
categories = {
    "bangladesh": "https://www.prothomalo.com/bangladesh",
    "politics": "https://www.prothomalo.com/politics",
    "international": "https://www.prothomalo.com/world",
    "economics": "https://www.prothomalo.com/business",
    "sports": "https://www.prothomalo.com/sports",
    "education": "https://www.prothomalo.com/education",
    "technology": "https://www.prothomalo.com/technology"
}

f = open("prothomalo_dataset.txt", "w", encoding="utf-8")
id_counter = 1
seen_links = set()


# SCROLL
def load_more(page, scrolls=25):
    for i in range(scrolls):
        print(f"  Scrolling {i+1}")
        page.mouse.wheel(0, 5000)
        page.wait_for_timeout(1500)


# GET LINKS (UPDATED)
def get_links(page, url):
    page.goto(url)
    page.wait_for_timeout(5000)

    load_more(page, 25)

    soup = BeautifulSoup(page.content(), "html.parser")

    links = set()

    for a in soup.find_all("a", href=True):
        link = a["href"]

        #  SUPPORT ALL CATEGORIES
        if any(cat in link for cat in [
            "/bangladesh/", "/politics/", "/world/",
            "/business/", "/sports/", "/education/", "/technology/"
        ]) and len(link.split("/")) >= 5:

            if link.startswith("http"):
                links.add(link)
            else:
                links.add("https://www.prothomalo.com" + link)

    return list(links)


#  CLEAN TEXT
def clean_text_list(paragraphs):
    cleaned = []

    for p in paragraphs:
        text = p.get_text(strip=True)
        text = text.lstrip(". ").rstrip()

        if len(text) > 20:
            cleaned.append(text)

    return " ".join(cleaned)


# SCRAPE ARTICLE
def scrape_article(page, url):
    try:
        print(f"Processing: {url}")

        page.goto(url)
        page.wait_for_timeout(3000)

        soup = BeautifulSoup(page.content(), "html.parser")

        headline = ""
        publish_time = ""
        details = ""

        # JSON-LD
        for script in soup.find_all("script", type="application/ld+json"):
            try:
                data = json.loads(script.string)

                if isinstance(data, dict) and data.get("@type") in ["NewsArticle", "Article"]:
                    headline = data.get("headline", "")
                    publish_time = data.get("datePublished", "")

                    raw = data.get("articleBody", "")
                    if raw:
                        raw_soup = BeautifulSoup(raw, "html.parser")
                        details = clean_text_list(raw_soup.find_all("p"))

                    break
            except:
                continue

        # fallback headline
        if not headline:
            h1 = soup.find("h1")
            if h1:
                headline = h1.get_text(strip=True)

        # fallback details
        if not details:
            content_div = (
                soup.find("div", {"itemprop": "articleBody"}) or
                soup.find("article") or
                soup.find("div", class_="story-element") or
                soup.find("div", class_="content")
            )

            if content_div:
                details = clean_text_list(content_div.find_all("p"))

        return headline.strip(), details.strip(), publish_time

    except Exception as e:
        print("Article error:", e)
        return None, None, None


#  MAIN
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)

    page = browser.new_page(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
    )

    for label, url in categories.items():
        print(f"\nScraping: {label}")

        links = get_links(page, url)
        print(f"Found {len(links)} links")

        for link in links:

            if link in seen_links:
                continue
            seen_links.add(link)

            headline, details, publish_time = scrape_article(page, link)

            #  FILTER BAD DATA
            if (
                headline and
                details and
                len(headline) > 10 and
                len(details) > 100
            ):
                f.write(f"ID: {id_counter}\n")
                f.write(f"Headline: {headline}\n")
                f.write(f"Segment: {label}\n")
                f.write(f"Time: {publish_time}\n")
                f.write(f"Details: {details}\n")
                f.write("=" * 80 + "\n")

                id_counter += 1
            else:
                print("❌ Skipped:", headline)

            time.sleep(1)

    browser.close()

f.close()
print("\nDone")