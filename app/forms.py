from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.utils.translation import gettext_lazy as _
from .models import Blog, Comment, Product, Order, DELIVERY_CHOICES
from django.utils import timezone

class BootstrapAuthenticationForm(AuthenticationForm):
    """Authentication form which uses bootstrap CSS."""
    username = forms.CharField(
        max_length=254,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'User name'})
    )
    password = forms.CharField(
        label=_("Password"),
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder':'Password'})
    )

class FeedbackForm(forms.Form):
    name = forms.CharField(label="Ваше имя", min_length=2, max_length=30)
    design = forms.ChoiceField(
        label="Оцените дизайн сайта",
        choices=[('1','1'), ('2','2'), ('3','3'), ('4','4'), ('5','5')],
        widget=forms.RadioSelect
    )
    navigation = forms.BooleanField(label="Удобная навигация?", required=False)
    content = forms.ChoiceField(
        label="Как вам содержание сайта?",
        choices=[('good','Хорошее'), ('medium','Среднее'), ('bad','Плохое')]
    )
    wishes = forms.CharField(label="Ваши пожелания", widget=forms.Textarea, required=False, max_length=300)
    subscribe = forms.BooleanField(label="Получать уведомления?", required=False)

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('text',)
        labels = {'text': "Комментарий"}

class BlogForm(forms.ModelForm):
    class Meta:
        model = Blog
        fields = ('title', 'short_content', 'image', 'full_content', 'author')
        labels = {
            'title': 'Заголовок',
            'short_content': 'Краткое содержание',
            'image': 'Изображение поста',
            'full_content': 'Полное содержание статьи',
            'author': 'Автор'
        }

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['category','name','description','price','image','available','slug']

class OrderForm(forms.ModelForm):
    customer_name = forms.CharField(
        label='Имя',
        required=True,
        widget=forms.TextInput(attrs={'class':'form-control', 'placeholder':'Ваше имя'})
    )
    phone = forms.CharField(
        label='Телефон',
        required=True,
        widget=forms.TextInput(attrs={'class':'form-control', 'placeholder':'Ваш телефон'})
    )
    delivery_date = forms.DateField(
        label='Дата доставки',
        widget=forms.DateInput(attrs={'class':'form-control', 'type':'date', 'min': timezone.now().date()})
    )
    delivery_time = forms.TimeField(
        label='Время доставки',
        widget=forms.TimeInput(attrs={'class':'form-control', 'type':'time'})
    )

    class Meta:
        model = Order
        fields = ['customer_name', 'phone', 'delivery_type', 'address', 'delivery_date', 'delivery_time']

    def clean(self):
        cleaned_data = super().clean()
        customer_name = cleaned_data.get('customer_name')
        phone = cleaned_data.get('phone')
        delivery_type = cleaned_data.get('delivery_type')
        address = cleaned_data.get('address')

        if not customer_name:
            self.add_error('customer_name', 'Пожалуйста, укажите имя.')

        if not phone:
            self.add_error('phone', 'Пожалуйста, укажите телефон.')

        if delivery_type == 'delivery' and not address:
            self.add_error('address', 'Пожалуйста, укажите адрес доставки.')

        return cleaned_data

