import httpx
from bs4 import BeautifulSoup

def scrape_website(website):
    print(f"Accessing {website}...")
    
    # We use a "User-Agent" to look like a real browser so we don't get blocked
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    try:
        # Instead of opening a browser, we just "request" the data
        response = httpx.get(website, headers=headers, follow_redirects=True, timeout=10)
        
        if response.status_code == 200:
            print("Page loaded...")
            return response.text
        else:
            print(f"Failed to load. Status: {response.status_code}")
            return ""
    except Exception as e:
        print(f"Error scraping: {e}")
        return ""

def extract_body_content(html_content):
    soup = BeautifulSoup(html_content, "html.parser")
    # Some recipes use <article> tags, but <body> is a safe bet
    body_content = soup.body
    return str(body_content) if body_content else ""

def clean_body_content(body_content):
    soup = BeautifulSoup(body_content, "html.parser")

    # Remove non-text elements
    for script_or_style in soup(["script", "style", "nav", "footer", "header"]):
        script_or_style.extract()

    cleaned_content = soup.get_text(separator="\n")
    cleaned_content = "\n".join(
        line.strip() for line in cleaned_content.splitlines() if line.strip()
    )

    return cleaned_content

def split_dom_content(dom_content, max_length=10000):
    return [
        dom_content[i: i + max_length] for i in range(0, len(dom_content), max_length)
    ]