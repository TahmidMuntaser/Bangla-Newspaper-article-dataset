import requests
from bs4 import BeautifulSoup
import time
import json

headers = {"User-Agent": "Mozilla/5.0"}

categories = {
    "bangladesh": "https://samakal.com/bangladesh",
    "politics": "https://samakal.com/politics",
    "economics": "https://samakal.com/economics",
    "sports": "https://samakal.com/sports",
    "international": "https://samakal.com/international",
    "education": "https://samakal.com/sub/education",
    "technology": "https://samakal.com/technology"
}

f = open("news_dataset.txt", "w", encoding="utf-8")
id_counter = 1


def get_links(url):
    try:
        res = requests.get(url, headers=headers)
        soup = BeautifulSoup(res.content, "html.parser")

        links = set()
        for a in soup.select("a[href*='/article/']"):
            link = a.get("href")
            if not link:
                continue

            if link.startswith("/"):
                link = "https://samakal.com" + link

            links.add(link)

        return list(links)

    except Exception as e:
        print("Link error:", e)
        return []


def scrape_article(url):
    try:
        res = requests.get(url, headers=headers)
        soup = BeautifulSoup(res.content, "html.parser")

        headline_tag = soup.find("h1")
        headline = headline_tag.get_text(strip=True) if headline_tag else ""

        publish_time = ""

        meta_div = soup.find("div", class_="details")
        if meta_div:
            text = meta_div.get_text(" ", strip=True)
            if "আপডেট:" in text:
                publish_time = text.split("আপডেট:")[-1].strip()

        if not publish_time:
            for script in soup.find_all("script", type="application/ld+json"):
                try:
                    data = json.loads(script.string)

                    if isinstance(data, dict) and data.get("@type") == "NewsArticle":
                        publish_time = data.get("datePublished", "")
                        break

                    if isinstance(data, list):
                        for item in data:
                            if item.get("@type") == "NewsArticle":
                                publish_time = item.get("datePublished", "")
                                break

                except:
                    continue

        content_div = soup.find("div", id="contentDetails")
        details = ""

        if content_div:
            paragraphs = content_div.find_all("p")
            details = " ".join(
                p.get_text(strip=True)
                for p in paragraphs
                if len(p.get_text(strip=True)) > 20
            )

        return headline, details, publish_time

    except Exception as e:
        print("Article error:", e)
        return None, None, None


for label, base_url in categories.items():

    print(f"\nScraping: {label}")

    empty_count = 0

    for page in range(1, 6):
        print(f"  Page {page}")

        url = f"{base_url}?page={page}"
        links = get_links(url)

        if not links:
            empty_count += 1
            print(f"  Empty page {page}")

            if empty_count >= 2:
                print("  Stopping pagination")
                break

            continue

        empty_count = 0

        for link in links:
            headline, details, publish_time = scrape_article(link)

            if headline and details:
                f.write(f"ID: {id_counter}\n")
                f.write(f"Headline: {headline}\n")
                f.write(f"Segment: {label}\n")
                f.write(f"Time: {publish_time}\n")
                f.write(f"Details: {details}\n")
                f.write("=" * 80 + "\n")

                id_counter += 1

            time.sleep(0.5)

f.close()
print("\nDone")