from django.db import models
from django.contrib import admin
from datetime import datetime
from django.urls import reverse
from django.contrib.auth.models import User
from datetime import datetime, time


# --- BLOG ---
class Blog(models.Model):
    title = models.CharField(max_length=200, verbose_name="Заголовок")
    short_content = models.TextField(max_length=500, verbose_name="Краткое содержание")
    full_content = models.TextField(verbose_name="Полное содержание")
    posted = models.DateTimeField(default=datetime.now, db_index=True, verbose_name="Опубликована")

    image = models.ImageField(
        upload_to='blog_images/',
        default='temp.jpg',
        blank=True,
        null=True,
        verbose_name="Изображение"
    )

    author = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        verbose_name="Автор"
    )

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('blog_detail', args=[str(self.id)])


# --- COMMENT ---
class Comment(models.Model):
    text = models.TextField(verbose_name="Текст комментария")
    date = models.DateTimeField(auto_now_add=True, verbose_name="Дата комментария")

    author = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        verbose_name="Автор"
    )

    post = models.ForeignKey(
        Blog,
        on_delete=models.CASCADE,
        verbose_name="Статья"
    )

    def __str__(self):
        return f"{self.author}: {self.text[:20]}"


# --- РЕГИСТРАЦИЯ В АДМИНКЕ ---
admin.site.register(Blog)
admin.site.register(Comment)


class Category(models.Model):
    name = models.CharField(max_length=100)
    parent = models.ForeignKey('self', null=True, blank=True, related_name='children', on_delete=models.CASCADE)
    slug = models.SlugField(max_length=150, unique=True)

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def __str__(self):
        return self.name

class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='products/', null=True, blank=True)
    available = models.BooleanField(default=True)
    slug = models.SlugField(max_length=200, unique=True)

    def __str__(self):
        return self.name

DELIVERY_CHOICES = [
    ('pickup', 'Самовывоз'),
    ('delivery', 'Доставка'),
]

class Order(models.Model):
    STATUS_CHOICES = [
        ('new','Новый'),
        ('processing','В обработке'),
        ('shipped','Отправлен'),
        ('completed','Выполнен'),
        ('cancelled','Отменён'),
    ]

    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders', null=True, blank=True)
    created = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    # Новые поля для оформления заказа
    customer_name = models.CharField(max_length=100, default='Не указано')
    phone = models.CharField(max_length=20, default='Не указан')
    delivery_type = models.CharField(max_length=10, choices=DELIVERY_CHOICES, default='pickup')
    address = models.CharField(max_length=255, blank=True, default='')
    delivery_date = models.DateField(default=datetime.now)
    delivery_time = models.TimeField(default=time(hour=12, minute=0))

    def __str__(self):
        return f"Заказ #{self.id} — {self.customer_name}"

class OrderStatus(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.product} x {self.quantity}"



from django.db import models

class News(models.Model):
    title = models.CharField(max_length=200)
    text = models.TextField()
    date = models.DateTimeField(auto_now_add=True)
    image = models.ImageField(upload_to='news_images/', blank=True, null=True)

    def __str__(self):
        return self.title
