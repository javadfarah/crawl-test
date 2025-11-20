from scraper.models import Author


class AuthorRepository:
    @staticmethod
    def create_author(name,
                      date_of_birth,
                      place_of_birth):
        author, _ = Author.objects.get_or_create(name=name,
                                                 date_of_birth=date_of_birth,
                                                 place_of_birth=place_of_birth,
                                                 )
        return author
