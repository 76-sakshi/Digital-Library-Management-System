from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)
from datetime import date
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.models import User
from library.models import (
    Book,
    Category,
    Payment,
    UserProfile,
    Borrowing,
    LibrarySettings,
    FinePayment
)
# ==============================
# ADMIN LOGIN
# ==============================
def admin_login(request):

    # Already logged-in admin
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('admin_dashboard')

    if request.method == 'POST':

        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        # Empty field validation
        if not username or not password:

            messages.error(
                request,
                'Please enter username and password.'
            )

            return redirect('admin_login')

        # Authenticate user
        user = authenticate(
            request,
            username=username,
            password=password
        )

        # Only staff users can enter admin panel
        if user is not None:

            if user.is_staff:

                login(request, user)

                messages.success(
                    request,
                    'Welcome to Admin Panel!'
                )

                return redirect('admin_dashboard')

            # Normal user trying admin login
            messages.error(
                request,
                'This is a student/teacher account. Please use the normal login page.'
            )

            return redirect('admin_login')

        # Invalid credentials
        messages.error(
            request,
            'Invalid username or password.'
        )

        return redirect('admin_login')

    return render(
        request,
        'admin_panel/login.html'
    )
# ==============================
# ADMIN DASHBOARD
# ==============================

def admin_dashboard(request):

    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect('admin_login')

    total_users = User.objects.count()

    total_books = Book.objects.count()

    total_categories = Category.objects.count()

    available_books = sum(
        book.available_copies
        for book in Book.objects.all()
    )

    context = {
        'total_users': total_users,
        'total_books': total_books,
        'total_categories': total_categories,
        'available_books': available_books,
    }

    return render(
        request,
        'admin_panel/dashboard.html',
        context
    )


# ==============================
# ADD BOOK
# ==============================


def add_book(request):

    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect('admin_login')

    categories = Category.objects.all().order_by('name')

    if request.method == 'POST':

        title = request.POST.get('title', '').strip()
        author = request.POST.get('author', '').strip()
        edition = request.POST.get('edition', '').strip()
        isbn = request.POST.get('isbn', '').strip()
        category_id = request.POST.get('category')
        publisher = request.POST.get('publisher', '').strip()
        publication_year = request.POST.get('publication_year')
        description = request.POST.get('description', '').strip()
        total_copies = request.POST.get('total_copies')
        rental_price = request.POST.get('rental_price')
        rental_period_days = request.POST.get('rental_period_days')
        cover_image = request.FILES.get('cover_image')

        # Validate edition
        if not edition:
            messages.error(request, 'Please enter the book edition.')
            return redirect('add_book')

        # Check duplicate ISBN
        if Book.objects.filter(isbn=isbn).exists():
            messages.error(
                request,
                'A book with this ISBN already exists.'
            )
            return redirect('add_book')

        # Get category
        category = Category.objects.get(id=category_id)

        # Create book
        Book.objects.create(
            title=title,
            author=author,
            edition=edition,
            isbn=isbn,
            category=category,
            publisher=publisher,
            publication_year=publication_year or None,
            description=description,
            cover_image=cover_image,
            total_copies=total_copies,
            available_copies=total_copies,
            rental_price=rental_price,
            rental_period_days=rental_period_days
        )

        messages.success(
            request,
            'Book added successfully.'
        )

        return redirect('admin_dashboard')

    return render(
        request,
        'admin_panel/add_book.html',
        {
            'categories': categories
        }
    )
# ==============================
# MANAGE BOOKS
# ==============================

def manage_books(request):

    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect('admin_login')

    books = Book.objects.select_related(
        'category'
    ).all().order_by('-created_at')

    return render(
        request,
        'admin_panel/manage_books.html',
        {
            'books': books
        }
    )
# ==============================
# EDIT BOOK
# ==============================


def edit_book(request, book_id):

    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect('admin_login')

    book = get_object_or_404(
        Book,
        id=book_id
    )

    categories = Category.objects.all().order_by('name')

    if request.method == 'POST':

        title = request.POST.get('title', '').strip()
        author = request.POST.get('author', '').strip()
        edition = request.POST.get('edition', '').strip()
        isbn = request.POST.get('isbn', '').strip()
        category_id = request.POST.get('category')
        publisher = request.POST.get('publisher', '').strip()
        publication_year = request.POST.get('publication_year')
        description = request.POST.get('description', '').strip()
        total_copies = request.POST.get('total_copies')
        rental_price = request.POST.get('rental_price')
        rental_period_days = request.POST.get('rental_period_days')
        cover_image = request.FILES.get('cover_image')

        # Validate edition
        if not edition:
            messages.error(
                request,
                'Please enter the book edition.'
            )
            return redirect('edit_book', book_id=book.id)

        # Check ISBN only if it belongs to another book
        if Book.objects.filter(
            isbn=isbn
        ).exclude(
            id=book.id
        ).exists():

            messages.error(
                request,
                'Another book already uses this ISBN.'
            )

            return redirect(
                'edit_book',
                book_id=book.id
            )

        category = get_object_or_404(
            Category,
            id=category_id
        )

        old_total = book.total_copies
        old_available = book.available_copies

        book.title = title
        book.author = author
        book.edition = edition
        book.isbn = isbn
        book.category = category
        book.publisher = publisher
        book.publication_year = publication_year or None
        book.description = description

        # Keep the existing cover if no new image is uploaded
        if cover_image:
            book.cover_image = cover_image

        book.total_copies = total_copies

        # Adjust available copies when total copies changes
        borrowed_copies = old_total - old_available
        new_available = int(total_copies) - borrowed_copies

        book.available_copies = max(
            0,
            new_available
        )

        book.rental_price = rental_price
        book.rental_period_days = rental_period_days

        book.save()

        messages.success(
            request,
            'Book updated successfully.'
        )

        return redirect('manage_books')

    return render(
        request,
        'admin_panel/edit_book.html',
        {
            'book': book,
            'categories': categories
        }
    )
# ==============================
# MANAGE CATEGORIES
# ==============================

def manage_categories(request):

    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect('admin_login')

    categories = Category.objects.all().order_by('name')

    return render(
        request,
        'admin_panel/manage_categories.html',
        {
            'categories': categories
        }
    )


# ==============================
# ADD CATEGORY
# ==============================

def add_category(request):

    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect('admin_login')

    if request.method == 'POST':

        name = request.POST.get(
            'name',
            ''
        ).strip()

        description = request.POST.get(
            'description',
            ''
        ).strip()

        if not name:

            messages.error(
                request,
                'Category name is required.'
            )

            return redirect('manage_categories')

        # Check duplicate category

        if Category.objects.filter(
            name__iexact=name
        ).exists():

            messages.error(
                request,
                'This category already exists.'
            )

            return redirect('manage_categories')

        # Create category

        Category.objects.create(
            name=name,
            description=description
        )

        messages.success(
            request,
            'Category added successfully.'
        )

        return redirect('manage_categories')

    return redirect('manage_categories')
# ==============================
# DELETE BOOK
# ==============================

def delete_book(request, book_id):

    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect('admin_login')

    book = get_object_or_404(
        Book,
        id=book_id
    )

    if request.method == 'POST':

        book.delete()

        messages.success(
            request,
            'Book deleted successfully.'
        )

        return redirect('manage_books')

    return render(
        request,
        'admin_panel/delete_book.html',
        {
            'book': book
        }
    )
# ==============================
# MANAGE USERS
# ==============================

def manage_users(request):

    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect('admin_login')

    users = User.objects.select_related(
        'profile'
    ).filter(
        is_staff=False
    ).order_by('-date_joined')

    return render(
        request,
        'admin_panel/manage_users.html',
        {
            'users': users
        }
    )


# ==============================
# EDIT USER
# ==============================

def edit_user(request, user_id):

    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect('admin_login')

    user = get_object_or_404(
        User,
        id=user_id
    )

    profile = get_object_or_404(
        UserProfile,
        user=user
    )

    if request.method == 'POST':

        full_name = request.POST.get(
            'full_name',
            ''
        ).strip()

        username = request.POST.get(
            'username',
            ''
        ).strip()

        email = request.POST.get(
            'email',
            ''
        ).strip()

        user_type = request.POST.get(
            'user_type',
            ''
        ).strip()

        enrollment_number = request.POST.get(
            'enrollment_number',
            ''
        ).strip()

        phone = request.POST.get(
            'phone',
            ''
        ).strip()

        # Required fields

        if not full_name or not username or not email:
            messages.error(
                request,
                'Please fill all required fields.'
            )
            return redirect(
                'edit_user',
                user_id=user.id
            )

        # Username duplicate check

        if User.objects.filter(
            username=username
        ).exclude(
            id=user.id
        ).exists():

            messages.error(
                request,
                'This username already exists.'
            )

            return redirect(
                'edit_user',
                user_id=user.id
            )

        # Email duplicate check

        if User.objects.filter(
            email=email
        ).exclude(
            id=user.id
        ).exists():

            messages.error(
                request,
                'This email already exists.'
            )

            return redirect(
                'edit_user',
                user_id=user.id
            )

        # User type validation

        if user_type not in ['student', 'teacher']:

            messages.error(
                request,
                'Invalid user type.'
            )

            return redirect(
                'edit_user',
                user_id=user.id
            )

        # Enrollment validation

        if not enrollment_number.isdigit():

            messages.error(
                request,
                'Enrollment number must contain only digits.'
            )

            return redirect(
                'edit_user',
                user_id=user.id
            )

        if user_type == 'student' and len(enrollment_number) != 12:

            messages.error(
                request,
                'Student enrollment number must contain exactly 12 digits.'
            )

            return redirect(
                'edit_user',
                user_id=user.id
            )

        if user_type == 'teacher' and len(enrollment_number) != 14:

            messages.error(
                request,
                'Teacher enrollment number must contain exactly 14 digits.'
            )

            return redirect(
                'edit_user',
                user_id=user.id
            )

        # Enrollment duplicate check

        if UserProfile.objects.filter(
            enrollment_number=enrollment_number
        ).exclude(
            user=user
        ).exists():

            messages.error(
                request,
                'This enrollment number already exists.'
            )

            return redirect(
                'edit_user',
                user_id=user.id
            )

        # Phone validation

        if not phone.isdigit() or len(phone) != 10:

            messages.error(
                request,
                'Phone number must contain exactly 10 digits.'
            )

            return redirect(
                'edit_user',
                user_id=user.id
            )

        # Update User

        user.username = username
        user.email = email
        user.save()

        # Update UserProfile

        profile.full_name = full_name
        profile.user_type = user_type
        profile.enrollment_number = enrollment_number
        profile.phone = phone
        profile.save()

        messages.success(
            request,
            'User updated successfully.'
        )

        return redirect('manage_users')

    return render(
        request,
        'admin_panel/edit_user.html',
        {
            'user_account': user,
            'profile': profile
        }
    )


# ==============================
# DELETE USER
# ==============================

def delete_user(request, user_id):

    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect('admin_login')

    user = get_object_or_404(
        User,
        id=user_id
    )

    if user.is_staff:
        messages.error(
            request,
            'Admin accounts cannot be deleted here.'
        )
        return redirect('manage_users')

    if request.method == 'POST':

        username = user.username

        user.delete()

        messages.success(
            request,
            f'User "{username}" deleted successfully.'
        )

        return redirect('manage_users')

    return render(
        request,
        'admin_panel/delete_user.html',
        {
            'user_account': user
        }
    )
# ==============================
# MANAGE PAYMENTS
# ==============================

def manage_payments(request):

    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect('admin_login')

    payments = Payment.objects.select_related(
        'user',
        'book'
    ).all().order_by('-payment_date')

    return render(
        request,
        'admin_panel/manage_payments.html',
        {
            'payments': payments
        }
    )
# ==============================
# CONFIRM PAYMENT
# ==============================

def confirm_payment(request, payment_id):

    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect('admin_login')

    payment = get_object_or_404(
        Payment,
        id=payment_id
    )

    if request.method != 'POST':
        return redirect('manage_payments')

    if payment.payment_status == 'paid':
        messages.info(
            request,
            'This payment has already been confirmed.'
        )
        return redirect('manage_payments')

    book = payment.book

    if book.available_copies <= 0:
        messages.error(
            request,
            'This book is no longer available.'
        )
        return redirect('manage_payments')

    # Confirm payment
    payment.payment_status = 'paid'
    payment.save()

    # Reduce available copies
    book.available_copies -= 1
    book.save()

    # Create borrowing record
    Borrowing.objects.create(
        user=payment.user,
        book=payment.book,
        payment=payment,
        borrowed_date=payment.start_date,
        return_date=payment.return_date,
        status='borrowed'
    )

    messages.success(
        request,
        'Payment confirmed and book rental approved.'
    )

    return redirect('manage_payments')
# ==============================
# MANAGE BORROWINGS
# ==============================
def manage_borrowings(request):

    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect('admin_login')

    borrowings = Borrowing.objects.select_related(
        'user',
        'book'
    ).all().order_by(
        '-borrowed_date'
    )

    return render(
        request,
        'admin_panel/manage_borrowings.html',
        {
            'borrowings': borrowings,
            'today': date.today()
        }
    )
# ==============================
# LIBRARY SETTINGS
# ==============================

def library_settings(request):

    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect('admin_login')

    settings_obj = LibrarySettings.objects.first()

    if not settings_obj:
        settings_obj = LibrarySettings.objects.create(
            fine_per_day=5.00
        )

    if request.method == 'POST':

        fine_per_day = request.POST.get(
            'fine_per_day',
            ''
        ).strip()

        try:
            fine_per_day = float(fine_per_day)

            if fine_per_day < 0:
                raise ValueError

        except ValueError:

            messages.error(
                request,
                'Please enter a valid fine amount.'
            )

            return redirect('library_settings')

        settings_obj.fine_per_day = fine_per_day
        settings_obj.save()

        messages.success(
            request,
            'Fine rate updated successfully.'
        )

        return redirect('library_settings')

    return render(
        request,
        'admin_panel/library_settings.html',
        {
            'settings': settings_obj
        }
    )
def manage_fine_payments(request):

    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect('admin_login')

    fine_payments = FinePayment.objects.select_related(
        'user',
        'borrowing',
        'borrowing__book'
    ).all().order_by(
        '-payment_date'
    )

    return render(
        request,
        'admin_panel/manage_fine_payments.html',
        {
            'fine_payments': fine_payments
        }
    )
def confirm_fine_payment(request, fine_payment_id):

    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect('admin_login')

    fine_payment = get_object_or_404(
        FinePayment,
        id=fine_payment_id
    )

    if request.method != 'POST':
        return redirect('manage_fine_payments')

    if fine_payment.payment_status == 'paid':
        messages.info(
            request,
            'This fine payment has already been confirmed.'
        )
        return redirect('manage_fine_payments')

    fine_payment.payment_status = 'paid'
    fine_payment.confirmed_at = datetime.now()
    fine_payment.save()

    messages.success(
        request,
        'Fine payment confirmed successfully.'
    )

    return redirect('manage_fine_payments')
# ==============================
# ADMIN LOGOUT
# ==============================

def admin_logout(request):

    logout(request)

    messages.success(
        request,
        'Admin logged out successfully.'
    )

    return redirect('admin_login')