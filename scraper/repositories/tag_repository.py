from scraper.models import Tag


class TagRepository:
    @staticmethod
    def create_tags(tags):
        tags = Tag.objects.bulk_create([Tag(name=tag) for tag in tags], ignore_conflicts=True)
        return tags

    @staticmethod
    def get_tags_by_name(names):
        return Tag.objects.filter(name__in=names).all()
