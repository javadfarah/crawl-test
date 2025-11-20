from django.db import models


class Quote(models.Model):
    text = models.TextField()
    tags = models.ManyToManyField('Tag', related_name='quotes')
    author = models.ForeignKey('Author', related_name='author_quotes', on_delete=models.PROTECT, null=False)
    slug = models.CharField(max_length=40, unique=True, db_index=True)
