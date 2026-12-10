import requests
from bs4 import BeautifulSoup
from markdownify import markdownify
from pathlib import Path
from urllib.parse import urlparse
from urllib.parse import urljoin

def main():
    urls = set()

    urls.add("config.html")
    urls.add("config.html")
    urls.add("forms.html")

    print(urls)
    base_url = "https://docs.preside.org/devguides/"

    for url in urls:
        soup = fetch_page(urljoin(base_url, url))
        links = discover_links(soup)

        print(f"Found {len(links)} unique URLs")

        for link in links:
            print(link)

        break

        title = soup.title.get_text(strip=True)
        markdown = extract_markdown(soup)
        save_document(url, title, markdown)


def fetch_page(url: str) -> BeautifulSoup:
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    return BeautifulSoup(response.text, "html.parser")

def extract_markdown(soup: BeautifulSoup) -> str:
    print(soup.title.get_text())
    print(soup.prettify()[:2000])

    article = soup.select_one("div.body")

    if article is None:
        raise ValueError("Article container not found")

    for element in article.select(".tile-wrap, .toc-navigation, .anchorjs-link"):
        element.decompose()

    return markdownify(
        str(article),
        heading_style="ATX"
    )

def save_document(url: str, title: str, markdown: str) -> None:
    output_dir = Path("data/raw")
    output_dir.mkdir(parents=True, exist_ok=True)

    filename = Path(urlparse(url).path).with_suffix(".md").name
    file_path = output_dir / filename

    content = f"""---
        title: "{title}"
        source: "{url}"
        ---

        {markdown.strip()}
    """

    file_path.write_text(content, encoding="utf-8")
    print(f"Saved: {file_path}")

def discover_links(soup: BeautifulSoup) -> list[str]:
    base_url = "https://docs.preside.org/"
    urls = set()

    for link in soup.select("a[href]"):
        href = link["href"]

        if href.startswith("#"):
            continue

        url = urljoin(base_url, href)

        if not url.startswith("https://docs.preside.org/devguides/"):
            continue

        if not url.endswith(".html"):
            continue

        urls.add(url)

    return sorted(urls)

if __name__ == "__main__":
    main()