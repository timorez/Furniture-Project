from django import forms

from .models import Item


class CatalogFilterForm(forms.Form):
    SORT_CHOICES = (
        ('', 'Без сортировки'),
        ('price_asc', 'По возрастанию цены'),
        ('price_desc', 'По убыванию цены'),
    )

    q = forms.CharField(required=False, max_length=100)
    category = forms.MultipleChoiceField(required=False, choices=())
    slider = forms.IntegerField(required=False, min_value=0, max_value=100000)
    sort = forms.ChoiceField(required=False, choices=SORT_CHOICES)

    def __init__(self, *args, categories=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].choices = [
            (str(category.pk), category.title) for category in categories
        ]


class ItemCreateForm(forms.ModelForm):
    price = forms.IntegerField(min_value=0)
    image = forms.ImageField(required=False)

    class Meta:
        model = Item
        fields = ('title', 'price', 'category', 'description', 'shortdesc', 'image')
