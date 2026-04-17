import requests
from bs4 import BeautifulSoup
import time
import json

headers = {"User-Agent": "Mozilla/5.0"}

# 🗂️ Categories
categories = {
    "bangladesh": "https://dailynayadiganta.com/bangladesh",
    "international": "https://dailynayadiganta.com/international",
    "sports": "https://dailynayadiganta.com/sports",
    "economics": "https://dailynayadiganta.com/economy",
    "arts": "https://dailynayadiganta.com/arts-literature",
    "technology": "https://dailynayadiganta.com/science-technology"
}

f = open("nayadiganta_dataset.txt", "w", encoding="utf-8")
id_counter = 1
seen_links = set()  # 🔥 prevent duplicates


# 🔗 GET LINKS
def get_links(url, base_url):
    try:
        res = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(res.content, "html.parser")

        links = set()

        # extract category path
        category_path = base_url.replace("https://dailynayadiganta.com", "")

        for a in soup.find_all("a", href=True):
            link = a["href"]

            # ✅ dynamic filter for all categories
            if category_path in link and len(link.split("/")) > 4:
                if link.startswith("http"):
                    links.add(link)
                else:
                    links.add("https://dailynayadiganta.com" + link)

        return list(links)

    except Exception as e:
        print("Link error:", e)
        return []


# 📰 SCRAPE ARTICLE
def scrape_article(url):
    try:
        res = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(res.content, "html.parser")

        headline = ""
        publish_time = ""
        details = ""

        # ✅ headline
        h1 = soup.find("h1")
        if h1:
            headline = h1.get_text(strip=True)

        # ✅ publish time
        for script in soup.find_all("script", type="application/ld+json"):
            try:
                data = json.loads(script.string)

                if isinstance(data, dict) and data.get("@type") == "NewsArticle":
                    publish_time = data.get("datePublished", "")
                    break

            except:
                continue

        # fallback meta
        if not publish_time:
            meta_time = soup.find("meta", {"property": "article:published_time"})
            if meta_time:
                publish_time = meta_time.get("content", "")

        # ✅ content
        content_div = soup.find("div", class_="postpage")

        if not content_div:
            content_div = soup.find("article")  # fallback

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


# 🚀 MAIN LOOP
for label, base_url in categories.items():

    print(f"\nScraping: {label}")

    empty_count = 0

    for page in range(1, 6):  
        print(f"  Page {page}")

        url = f"{base_url}?page={page}"
        links = get_links(url, base_url)

        print(f"  Found {len(links)} links")

        if not links:
            empty_count += 1
            print(f"  Empty page {page}")

            if empty_count >= 2:
                print("  Stopping pagination")
                break

            continue

        empty_count = 0

        for link in links:

            # 🔥 avoid duplicates
            if link in seen_links:
                continue
            seen_links.add(link)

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