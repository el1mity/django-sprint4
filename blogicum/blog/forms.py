from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from django import forms
from .models import Post, Comment
from django.utils import timezone

User = get_user_model()


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')

    def clean_email(self):
        email = self.cleaned_data['email']
        if email and User.objects.filter(
                email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError(
                'Пользователь с такой почтой уже существует.')
        return email


class ProfileEditForm(forms.ModelForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'username', 'email')

    def clean_email(self):
        email = self.cleaned_data['email']
        if email and User.objects.filter(
                email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError(
                'Пользователь с такой почтой уже существует.')
            
        return email


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = (
            'title', 'text', 'pub_date',
            'location', 'category', 'image', 'is_draft')
        widgets = {
            'pub_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M'
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            self.fields['pub_date'].initial = None

    def clean_pub_date(self):
        pub_date = self.cleaned_data.get('pub_date')
        if not self.instance._state.adding:
            old_date = self.instance.pub_date
            if pub_date is None:
                return old_date
            if pub_date.replace(second=0, microsecond=0) == old_date.replace(second=0, microsecond=0):
                return old_date
        if pub_date is None:
            return timezone.now()
        # округляем до минут для сравнения
        now = timezone.now().replace(second=0, microsecond=0)
        if pub_date.replace(second=0, microsecond=0) < now:
            raise forms.ValidationError('Нельзя указывать дату публикации в прошлом.')
        return pub_date

    def clean(self):
        cleaned_data = super().clean()
        is_draft = cleaned_data.get('is_draft')
        if self.instance.pk and not self.instance.is_published and not is_draft:
            raise forms.ValidationError(
                'Этот пост скрыт администратором. Вы не можете его опубликовать.')
        return cleaned_data


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('text',)
