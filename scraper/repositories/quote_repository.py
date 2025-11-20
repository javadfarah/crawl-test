from scraper.models import Quote


class QuoteRepository:

    @staticmethod
    def create_quote(text,
                     tags,
                     slug,author):

        quote, created = Quote.objects.get_or_create(text=text,
                                           slug=slug,author=author
                                           )
        quote.tags.set(tags)
        return quote
