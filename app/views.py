"""
Definition of views for the flower shop website "Летний сад".
"""

from datetime import datetime
from decimal import Decimal
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Product, Order, OrderItem, Category, News, Blog, Comment
from .forms import FeedbackForm, CommentForm, BlogForm, OrderForm


# --- HELPERS ---

def _cart_session(request):
    return request.session.setdefault('cart', {})


def is_client(user):
    return user.is_authenticated and not user.is_staff and not user.is_superuser


def is_manager(user):
    return user.is_authenticated and user.is_staff and not user.is_superuser


def is_admin(user):
    return user.is_authenticated and user.is_superuser


# --- PUBLIC PAGES ---

def home(request):
    latest_news = News.objects.order_by('-date')[:3]
    return render(request, 'app/index.html', {
        'title': 'Летний сад — магазин цветов',
        'message': 'Добро пожаловать в магазин цветов «Летний сад»!',
        'year': datetime.now().year,
        'latest_news': latest_news,
    })


def about(request):
    return render(request, 'app/about.html', {
        'title': 'О магазине «Летний сад»',
        'message': 'История нашего магазина и наши ценности.',
        'year': datetime.now().year,
    })


def contact(request):
    return render(request, 'app/contact.html', {
        'title': 'Контакты',
        'message': 'Свяжитесь с нами удобным для вас способом.',
        'year': datetime.now().year,
    })


def catalog(request, category_slug=None):
    category = None
    categories = Category.objects.all()
    products = Product.objects.filter(available=True)
    if category_slug:
        category = Category.objects.get(slug=category_slug)
        products = products.filter(category=category)
    return render(request, 'app/catalog.html', {
        'title': 'Каталог цветов',
        'categories': categories,
        'category': category,
        'products': products,
    })


def news_list(request):
    news = News.objects.order_by('-date')
    return render(request, 'app/news.html', {'news': news})


def blog(request):
    posts = Blog.objects.order_by('-posted')
    return render(request, 'app/blog.html', {
        'title': 'Блог',
        'posts': posts,
        'year': datetime.now().year,
    })


def blogpost(request, parametr):
    post_1 = Blog.objects.get(id=parametr)
    comments = Comment.objects.filter(post=parametr).order_by('-date')

    if request.method == "POST" and request.user.is_authenticated:
        form = CommentForm(request.POST)
        if form.is_valid():
            comment_f = form.save(commit=False)
            comment_f.author = request.user
            comment_f.date = datetime.now()
            comment_f.post = post_1
            comment_f.save()
            return redirect('blogpost', parametr=post_1.id)
    else:
        form = CommentForm()

    return render(request, 'app/blogpost.html', {
        'post_1': post_1,
        'comments': comments,
        'form': form,
        'year': datetime.now().year,
    })


def links(request):
    return render(request, 'app/links.html')


def pool(request):
    data = {}
    if request.method == "POST":
        form = FeedbackForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            return render(request, 'app/pool.html', {
                'form': None,
                'data': data,
                'title': 'Обратная связь',
                'year': datetime.now().year
            })
    else:
        form = FeedbackForm()

    return render(request, 'app/pool.html', {
        'form': form,
        'title': 'Обратная связь',
        'year': datetime.now().year
    })


# --- REGISTRATION ---

def registration(request):
    if request.method == "POST":
        regform = UserCreationForm(request.POST)
        if regform.is_valid():
            user = regform.save(commit=False)
            user.is_staff = False
            user.is_active = True
            user.is_superuser = False
            user.date_joined = datetime.now()
            user.last_login = datetime.now()
            user.save()
            return redirect('home')
    else:
        regform = UserCreationForm()

    return render(request, 'app/registration.html', {
        'regform': regform,
        'year': datetime.now().year,
    })


# --- CART ---

@login_required
@user_passes_test(is_client)
def add_to_cart(request, product_id):
    cart = _cart_session(request)
    qty = int(request.POST.get('quantity', 1))
    cart[str(product_id)] = cart.get(str(product_id), 0) + qty
    request.session.modified = True
    return redirect('cart')


@login_required
@user_passes_test(is_client)
def cart_view(request):
    cart = _cart_session(request)
    product_ids = [int(pk) for pk in cart.keys()]
    products = Product.objects.filter(id__in=product_ids)
    items = []
    total = Decimal('0')
    for p in products:
        q = cart.get(str(p.id), 0)
        subtotal = p.price * q
        items.append({'product': p, 'quantity': q, 'subtotal': subtotal})
        total += subtotal
    return render(request, 'app/cart.html', {'items': items, 'total': total})


@login_required
@user_passes_test(is_client)
def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('cart')

    products = Product.objects.filter(id__in=[int(k) for k in cart.keys()])
    items = []
    total = Decimal('0')
    for p in products:
        qty = cart.get(str(p.id))
        subtotal = p.price * qty
        items.append({'product': p, 'quantity': qty, 'subtotal': subtotal})
        total += subtotal

    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            order = Order.objects.create(
                client=request.user,
                customer_name=data['customer_name'],
                phone=data['phone'],
                delivery_type=data['delivery_type'],
                address=data.get('address', ''),
                delivery_date=data['delivery_date'],
                delivery_time=data['delivery_time'],
                total=total
            )
            # Создаем позиции заказа
            for item in items:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    price=item['product'].price,
                    quantity=item['quantity']
                )
            # Очищаем корзину
            request.session['cart'] = {}
            return redirect('my_orders')
    else:
        form = OrderForm()

    return render(request, 'app/checkout.html', {'form': form, 'cart_items': items, 'total': total})


@login_required
@user_passes_test(is_client)
def my_orders(request):
    orders = Order.objects.filter(client=request.user).order_by('-id')
    return render(request, 'app/my_orders.html', {'orders': orders})


@login_required
@user_passes_test(is_client)
def remove_from_cart(request, product_id):
    cart = _cart_session(request)
    cart.pop(str(product_id), None)
    request.session.modified = True
    return redirect('cart')


@login_required
@user_passes_test(is_client)
def decrease_quantity(request, product_id):
    cart = _cart_session(request)
    if str(product_id) in cart:
        if cart[str(product_id)] > 1:
            cart[str(product_id)] -= 1
        else:
            del cart[str(product_id)]
        request.session.modified = True
    return redirect('cart')


# --- MANAGER & ADMIN PAGES ---

@login_required
@user_passes_test(is_manager)
def manage_orders(request):
    orders = Order.objects.all().order_by('-id')  # Сортировка по последним заказам
    return render(request, 'app/manage_orders.html', {'orders': orders})


@login_required
@user_passes_test(is_manager)
def order_details_manager(request, order_id):
    order = Order.objects.get(id=order_id)
    items = OrderItem.objects.filter(order=order)
    return render(request, 'app/order_details_manager.html', {
        'order': order,
        'items': items
    })

@login_required
@user_passes_test(is_manager)
def update_order_status(request, order_id):
    if request.method == "POST":
        order = Order.objects.get(id=order_id)
        status = request.POST.get('status')
        if status in ['processing', 'shipped', 'cancelled']:
            order.status = status
            order.save()
    return redirect('manage_orders')


@login_required
@user_passes_test(is_admin)
def newpost(request):
    if request.method == 'POST':
        form = BlogForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('blog')
    else:
        form = BlogForm()
    return render(request, 'app/newpost.html', {'form': form})


@login_required
@user_passes_test(is_admin)
def delete_user(request, user_id):
    user = User.objects.get(id=user_id)
    if user.is_staff or not user.is_superuser:
        user.delete()
    return redirect('manage_users')


# --- VIDEO POSTS ---

def videopost(request):
    videos = [
        {'src': '/media/video/video1.mp4', 'poster': '/media/video/poster1.jpg'},
        {'src': '/media/video/video2.mp4', 'poster': '/media/video/poster2.jpg'},
    ]
    return render(request, 'app/videopost.html', {'videos': videos})



