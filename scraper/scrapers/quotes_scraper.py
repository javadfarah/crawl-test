import os
import sys

print('Python %s on %s' % (sys.version, sys.platform))
import django

print('Django %s' % django.get_version())
sys.path.append("/app/src/")
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quotes_scraper.settings')
if 'setup' in dir(django):
    django.setup()

import hashlib
from datetime import datetime
from typing import Dict, List, Optional
import requests
from bs4 import BeautifulSoup
from scraper.repositories import AuthorRepository, QuoteRepository, TagRepository
from scraper.scrapers.interfaces.base_scraper import BaseScraper


class QuotesScraper(BaseScraper):

    def __init__(self):
        self.session = requests.Session()
        self.login_url = "https://quotes.toscrape.com/login"
        self.home_url = "https://quotes.toscrape.com/"
        self.username = None
        self.password = None
        self.proxies = None
        self.headers = {
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Safari/537.36"
        }

    def _get_author_details(self, url: str) -> Dict:
        """
        Scrapes the author's profile page and returns all details.
        """

        # Make absolute URL if needed
        if url.startswith("/"):
            url = self.home_url.rstrip("/") + url

        resp = self.session.get(url)
        soup = BeautifulSoup(resp.text, "html.parser")

        name = soup.select_one(".author-title").get_text(strip=True)
        birth_date = soup.select_one(".author-born-date").get_text(strip=True)
        birth_location = soup.select_one(".author-born-location").get_text(strip=True)
        if birth_date:
            birth_date = self._transform_author_birth_date(birth_date)
        return {
            "name": name,
            "born_date": birth_date,
            "born_location": birth_location,
        }

    def _save_author_details(self, author_details: Dict):
        return AuthorRepository.create_author(name=author_details.get("name"),
                                              date_of_birth=author_details.get("born_date"),
                                              place_of_birth=author_details.get("born_location"))

    def configure(self,
                  username: str,
                  password: str,
                  proxies: Optional[Dict[str, str]] = None,
                  headers: Optional[Dict[str, str]] = None,
                  login_url: Optional[str] = None,
                  home_url: Optional[str] = None
                  ) -> None:

        self.username = username
        self.password = password

        if proxies:
            self.proxies = proxies
            self.session.proxies.update(proxies)

        if headers:
            self.headers.update(headers)
            self.session.headers.update(headers)

        if login_url:
            self.login_url = login_url

        if home_url:
            self.home_url = home_url

    # --------------------------------------------------
    # LOGIN
    # --------------------------------------------------
    def login(self) -> bool:
        resp = self.session.get(self.login_url)
        soup = BeautifulSoup(resp.text, "html.parser")

        csrf = soup.find("input", {"name": "csrf_token"})
        if not csrf:
            print("Cannot find CSRF token.")
            return False

        token = csrf["value"]

        payload = {
            "csrf_token": token,
            "username": self.username,
            "password": self.password,
        }

        resp = self.session.post(self.login_url, data=payload)

        return "Logout" in resp.text

    def get_session(self):
        return self.session

    @staticmethod
    def make_quote_slug(text: str) -> str:
        return hashlib.sha1(text.strip().lower().encode()).hexdigest()

    @staticmethod
    def _transform_author_birth_date(text: str):

        _date = datetime.strptime(text, "%B %d, %Y").date()
        return _date

    @staticmethod
    def _save_quote(quote: Dict):
        QuoteRepository.create_quote(text=quote.get('text'), tags=quote.get('tags', []), author=quote.get('author'),
                                     slug=quote.get('slug'))

    @staticmethod
    def _save_tags(tags):
        return TagRepository.create_tags(tags)
    @staticmethod
    def _get_saved_tags(tags):
        return TagRepository.get_tags_by_name(tags)

    def scrape(self) -> List[Dict]:
        """
        Scrapes ALL quotes from all pages, including:
        - quote text
        - tags
        - author name
        - FULL author info (from author profile page)
        """

        page_url = self.home_url

        while True:
            resp = self.session.get(page_url)
            soup = BeautifulSoup(resp.text, "html.parser")

            for q in soup.select(".quote"):
                text = q.select_one(".text").get_text(strip=True)
                tags = [t.get_text(strip=True) for t in q.select(".tag")]

                # author page link
                author_link = q.select_one("span a[href]")["href"]
                author_details = self._get_author_details(author_link)
                author = self._save_author_details(author_details)
                self._save_tags(tags)
                tag_ids = self._get_saved_tags(tags)
                self._save_quote({
                    "text": text,
                    "author": author,
                    "tags": tag_ids,
                    "slug": self.make_quote_slug(text),
                })


            # Check next page
            next_btn = soup.select_one("li.next a")
            if not next_btn:
                break
            next_page = next_btn["href"]
            print("getting next page...")
            page_url = self.home_url.rstrip("/") + "/" + next_page

