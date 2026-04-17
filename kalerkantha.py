import time
import json
import random
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

categories = {
    "bangladesh": "https://www.kalerkantho.com/online/national",
    "politics": "https://www.kalerkantho.com/online/politics",
    "international": "https://www.kalerkantho.com/online/international",
    "sports": "https://www.kalerkantho.com/online/sports",
    "economics": "https://www.kalerkantho.com/online/business"
}

f = open("kalerkantho_dataset.txt", "w", encoding="utf-8")
id_counter = 1
seen_links = set()


def human_delay(a=1500, b=3000):
    return random.randint(a, b)


def scroll_page(page, scrolls=15):
    for i in range(scrolls):
        print(f"  Scrolling {i+1}")
        page.mouse.wheel(0, random.randint(3000, 6000))
        page.wait_for_timeout(human_delay())


def is_blocked(html):
    return "Sorry, you have been blocked" in html


def get_links(page, url):
    page.goto(url)
    page.wait_for_timeout(5000)

    html = page.content()
    if is_blocked(html):
        print("Blocked on category page")
        return []

    scroll_page(page, 15)

    soup = BeautifulSoup(page.content(), "html.parser")

    links = set()

    for a in soup.find_all("a", href=True):
        link = a["href"]
        parts = link.split("/")

        if (
            link.startswith("/online/")
            and len(parts) >= 7
            and parts[-1].isdigit()
        ):
            full = "https://www.kalerkantho.com" + link
            links.add(full)

    return list(links)


def clean_text(paragraphs):
    cleaned = []

    for p in paragraphs:
        text = p.get_text(strip=True)
        text = text.lstrip(". ").rstrip()

        if len(text) > 20:
            cleaned.append(text)

    return " ".join(cleaned)


def scrape_article(page, url):
    try:
        print(f"Processing: {url}")

        page.goto(url)
        page.wait_for_timeout(human_delay())

        html = page.content()
        if is_blocked(html):
            print("Blocked on article:", url)
            return None, None, None

        soup = BeautifulSoup(html, "html.parser")

        headline = ""
        publish_time = ""
        details = ""

        for script in soup.find_all("script", type="application/ld+json"):
            try:
                data = json.loads(script.string)

                if isinstance(data, dict) and data.get("@type") in ["NewsArticle", "Article"]:
                    headline = data.get("headline", "")
                    publish_time = data.get("datePublished", "")

                    raw = data.get("articleBody", "")
                    if raw:
                        raw_soup = BeautifulSoup(raw, "html.parser")
                        details = clean_text(raw_soup.find_all("p"))

                    break
            except:
                continue

        if not headline:
            h1 = soup.find("h1")
            if h1:
                headline = h1.get_text(strip=True)

        if not details:
            content_div = (
                soup.find("div", class_="details") or
                soup.find("article") or
                soup.find("div")
            )

            if content_div:
                details = clean_text(content_div.find_all("p"))

        return headline.strip(), details.strip(), publish_time

    except Exception as e:
        print("Article error:", e)
        return None, None, None


with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=False,
        args=["--disable-blink-features=AutomationControlled"]
    )

    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36",
        viewport={"width": 1280, "height": 800},
        locale="en-US"
    )

    page = context.new_page()

    # stealth fix
    page.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined
        });
    """)

    for label, url in categories.items():
        print(f"\nScraping: {label}")

        links = get_links(page, url)
        print(f"Found {len(links)} links")

        for link in links:

            if link in seen_links:
                continue
            seen_links.add(link)

            headline, details, publish_time = scrape_article(page, link)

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
                print("Skipped:", headline)

            time.sleep(random.uniform(2, 4))

    browser.close()

f.close()
print("\nDone")