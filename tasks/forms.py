from django import forms
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from django.contrib.auth.models import User
from .models import Post, Comment, Category


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(required=True, max_length=50)
    last_name = forms.CharField(required=True, max_length=50)

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-input'
            field.help_text = None


class EditProfileForm(forms.ModelForm):
    bio = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-input', 'rows': 3, 'placeholder': 'Tell the community a bit about yourself…'})
    )

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'First name'}),
            'last_name':  forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Last name'}),
            'username':   forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Username'}),
            'email':      forms.EmailInput(attrs={'class': 'form-input'}),
        }

    def __init__(self, *args, **kwargs):
        self.profile = kwargs.pop('profile', None)
        super().__init__(*args, **kwargs)
        self.fields['email'].required = True
        for f in self.fields.values():
            f.help_text = None
        if self.profile:
            self.fields['bio'].initial = self.profile.bio

    def save(self, commit=True):
        user = super().save(commit=commit)
        if self.profile is not None:
            self.profile.bio = self.cleaned_data.get('bio', '')
            if commit:
                self.profile.save()
        return user


class StyledPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-input'
            field.widget.attrs.pop('autofocus', None)
            field.help_text = None


class PostForm(forms.ModelForm):
    content = forms.CharField(
        required=True,
        widget=forms.Textarea(attrs={'class': 'form-input', 'rows': 8, 'placeholder': 'Write your text here…'})
    )

    class Meta:
        model = Post
        fields = ['title', 'content', 'link', 'category']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Post title'}),
            'link': forms.URLInput(attrs={'class': 'form-input', 'placeholder': 'https://'}),
            'category': forms.Select(attrs={'class': 'form-input'}),
        }

    def clean_content(self):
        return self.cleaned_data['content'].strip()



class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Category name'}),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-input',
                'rows': 3,
                'placeholder': 'Share your thoughts…',
            }),
        }
        labels = {'content': ''}
