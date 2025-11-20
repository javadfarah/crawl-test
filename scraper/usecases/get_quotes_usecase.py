from scraper.scrapers.quotes_scraper import QuotesScraper


class GetQuotesUsecase:
    @staticmethod
    def run():
        scraper = QuotesScraper()

        scraper.configure(
            username="admin",
            password="admin",
            proxies={"http": "socks5://127.0.0.1:2334", "https": "socks5://127.0.0.1:2334"}
        )

        if scraper.login():
            print("Login successful!")
            data = scraper.scrape()
            print(data)
        else:
            print("Login failed.")


GetQuotesUsecase.run()
