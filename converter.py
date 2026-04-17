import csv

input_file = "kalerkantho_dataset.txt"
output_file = "kalerkantho_news.csv"

data = []

with open(input_file, "r", encoding="utf-8") as f:
    content = f.read()

articles = content.split("=" * 80)

for article in articles:
    article = article.strip()
    if not article:
        continue

    lines = article.split("\n")

    item = {
        "id": "",
        "headline": "",
        "segment": "",
        "time": "",
        "details": ""
    }

    for line in lines:
        if line.startswith("ID:"):
            item["id"] = line.replace("ID:", "").strip()

        elif line.startswith("Headline:"):
            item["headline"] = line.replace("Headline:", "").strip()

        elif line.startswith("Segment:"):
            item["segment"] = line.replace("Segment:", "").strip()

        elif line.startswith("Time:"):
            item["time"] = line.replace("Time:", "").strip()

        elif line.startswith("Details:"):
            item["details"] = line.replace("Details:", "").strip()

    # 🔥 FIX 1: remove newlines inside text
    item["headline"] = item["headline"].replace("\n", " ")
    item["details"] = item["details"].replace("\n", " ")

    data.append(item)


# 🔥 FIX 2: use proper quoting
with open(output_file, "w", newline="", encoding="utf-8-sig") as csvfile:
    writer = csv.DictWriter(
        csvfile,
        fieldnames=["id", "headline", "segment", "time", "details"],
        quoting=csv.QUOTE_ALL
    )
    writer.writeheader()
    writer.writerows(data)

print("CSV saved")