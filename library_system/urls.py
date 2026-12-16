
from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path, include
from library.views import (
    home,
    login_page,
    register_page,
    logout_page,
    books_page,
    categories_page,
    category_books,
    rent_book,
    about_page,
    my_borrowings,
    return_book,
    pay_fine
)

urlpatterns = [
    path(
    'admin-panel/',
    include('admin_panel.urls')
    ),
    path(
    'my-borrowings/',
    my_borrowings,
    name='my_borrowings'
),
    path(
    'about/',
    about_page,
    name='about'
),
path(
    'pay-fine/<int:borrowing_id>/',
    pay_fine,
    name='pay_fine'
),
path(
    'return-book/<int:borrowing_id>/',
    return_book,
    name='return_book'
),
path(
    'rent/<int:book_id>/',
    rent_book,
    name='rent_book'
),

    path(
        'admin/',
        admin.site.urls
    ),

    path(
        '',
        home,
        name='home'
    ),

    path(
        'login/',
        login_page,
        name='login'
    ),

    path(
        'register/',
        register_page,
        name='register'
    ),

    path(
        'logout/',
        logout_page,
        name='logout'
    ),
    path(
    'books/',
    books_page,
    name='books'
),

path(
    'categories/',
    categories_page,
    name='categories'
),

path(
    'categories/<int:category_id>/',
    category_books,
    name='category_books'
),
]
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )