from django.db import models
from django.urls import reverse

class Category(models.Model):
    id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=100)

    def __str__(self):
        return self.title

class Item(models.Model):
    id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=200)
    price = models.IntegerField(default=0)
    category = models.ForeignKey(Category, on_delete=models.SET_DEFAULT, default=0, related_name='items')
    description = models.TextField(default='No desc')
    shortdesc = models.TextField(default='No desc')
    image = models.ImageField(upload_to='images/', blank=True)


    def save(self, *args, **kwargs):
        if self.shortdesc == 'No desc' and self.description != 'No desc':
            self.shortdesc = f'{self.description[:16]}...'

        super().save(*args, **kwargs)


    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('product', args=[self.pk])
