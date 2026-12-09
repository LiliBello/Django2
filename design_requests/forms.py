from django import forms
from PIL import Image, UnidentifiedImageError

from .models import DesignRequest, Category


ALLOWED_FORMATS = {'JPEG', 'PNG', 'BMP'}
MAX_IMAGE_SIZE = 2 * 1024 * 1024


class DesignRequestForm(forms.ModelForm):

    class Meta:
        model = DesignRequest
        fields = [
            'title',
            'description',
            'category',
            'image'
        ]

        widgets = {
            'description': forms.Textarea(
                attrs={'rows': 5}
            )
        }

    def clean_image(self):

        image = self.cleaned_data.get('image')

        if not image:
            raise forms.ValidationError(
                'Добавьте фотографию или план помещения.'
            )

        if image.size > MAX_IMAGE_SIZE:
            raise forms.ValidationError(
                'Размер файла не должен превышать 2 МБ.'
            )

        try:
            picture = Image.open(image)
            picture.verify()

            if picture.format not in ALLOWED_FORMATS:
                raise forms.ValidationError(
                    'Допустимые форматы: JPG, JPEG, PNG, BMP.'
                )

            image.seek(0)

        except (UnidentifiedImageError, OSError):
            raise forms.ValidationError(
                'Файл не является корректным изображением.'
            )

        return image


class CategoryForm(forms.ModelForm):

    class Meta:
        model = Category
        fields = ['name']

        labels = {
            'name': 'Название категории'
        }