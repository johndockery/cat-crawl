from bs4 import BeautifulSoup
import requests
import re

API_START_URL="https://morepablo.com/no_robots/crawler/start.html"
API_BASE="https://morepablo.com"

cat_pages = []
seen_pages = [API_START_URL]

def fetch_page(url):
    print("visiting", url)
    response = requests.get(url)
    
    soup = BeautifulSoup(response.text, 'html.parser')

    ## find cats
    find_cat(soup, url)

    ## find next set of urls and mark them as seen
    next_urls = extract_urls(soup)

    for link in next_urls:
        fetch_page(link)

def find_cat(soup_obj, url):
    text = soup_obj.get_text()
    pattern = r"\bcat(?:s)?\b"

    matches = re.findall(pattern, text, re.IGNORECASE)

    if len(matches) > 0:
        if url not in cat_pages:
            cat_pages.append(url)

def mark_seen(url):
    if url not in seen_pages:
        seen_pages.append(url)
        

def extract_urls(soup_obj):
    urls_to_search = []
    for link in soup_obj.find_all('a'):
        actual_link = link.get('href')
        actual_link_with_base = API_BASE + actual_link
        if actual_link_with_base not in seen_pages:
            urls_to_search.append(actual_link_with_base)
            mark_seen(actual_link_with_base)

    return urls_to_search


if __name__ == "__main__":
    fetch_page(API_START_URL)

    print("cat pages", cat_pages)
