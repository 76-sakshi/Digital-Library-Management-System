from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from .models import (
    Book,
    Category,
    Payment,
    Borrowing,
    LibrarySettings,
    FinePayment
)
from datetime import datetime
from math import ceil

# ==========================================
# HOME PAGE
# ==========================================

def home(request):
    return render(request, 'public/home.html')


# ==========================================
# LOGIN PAGE
# ==========================================

def login_page(request):

    if request.method == 'POST':

        username = request.POST.get(
            'username',
            ''
        ).strip()

        password = request.POST.get(
            'password',
            ''
        )

        # Empty field validation
        if not username or not password:

            messages.error(
                request,
                'Please enter username and password.'
            )

            return redirect('login')

        # Authenticate user
        user = authenticate(
            request,
            username=username,
            password=password
        )

        # Login successful
        if user is not None:

            # Prevent admin accounts from using normal login
            if user.is_staff:

                messages.error(
                    request,
                    'Admin accounts must use the Admin Login page.'
                )

                return redirect('login')

            login(request, user)

            messages.success(
                request,
                f'Welcome, {user.username}!'
            )

            return redirect('home')

        # Login failed
        messages.error(
            request,
            'Invalid username or password.'
        )

        return redirect('login')

    return render(
        request,
        'accounts/login.html'
    )

# ==========================================
# REGISTER PAGE
# ==========================================

def register_page(request):

    # Show registration page
    if request.method == 'GET':

        return render(
            request,
            'accounts/register.html'
        )

    # ======================================
    # GET FORM DATA
    # ======================================

    full_name = request.POST.get(
        'fullname',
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

    enrollment_number = request.POST.get(
        'enrollment',
        ''
    ).strip()

    phone = request.POST.get(
        'phone',
        ''
    ).strip()

    password = request.POST.get(
        'password',
        ''
    )

    confirm_password = request.POST.get(
        'confirm_password',
        ''
    )

    user_type = request.POST.get(
        'user_type',
        ''
    )


    # ======================================
    # REQUIRED FIELD VALIDATION
    # ======================================

    if not full_name:

        messages.error(
            request,
            'Please enter your full name.'
        )

        return redirect('register')


    if not username:

        messages.error(
            request,
            'Please enter a username.'
        )

        return redirect('register')


    if not email:

        messages.error(
            request,
            'Please enter your email address.'
        )

        return redirect('register')


    if not enrollment_number:

        messages.error(
            request,
            'Please enter your enrollment number.'
        )

        return redirect('register')


    if not phone:

        messages.error(
            request,
            'Please enter your phone number.'
        )

        return redirect('register')


    if not user_type:

        messages.error(
            request,
            'Please select Student or Teacher.'
        )

        return redirect('register')


    # ======================================
    # USERNAME CHECK
    # ======================================

    if User.objects.filter(
        username=username
    ).exists():

        messages.error(
            request,
            'Username already exists.'
        )

        return redirect('register')


    # ======================================
    # EMAIL CHECK
    # ======================================

    if User.objects.filter(
        email=email
    ).exists():

        messages.error(
            request,
            'Email already exists.'
        )

        return redirect('register')


    # ======================================
    # ENROLLMENT VALIDATION
    # ======================================
    # ======================================
    # ERP NUMBER / EMPLOYEE ID VALIDATION
    # ======================================

    import re

    if user_type == 'student':

        # Student ERP Number = exactly 12 digits
        if not re.fullmatch(r'\d{12}', enrollment_number):

            messages.error(
                request,
                'Student ERP Number must contain exactly 12 digits.'
            )

            return redirect('register')

    elif user_type == 'teacher':

        # Teacher Employee ID = 5–6 letters or numbers
        if not re.fullmatch(r'[A-Za-z0-9]{5,6}', enrollment_number):

            messages.error(
                request,
                'Teacher Employee ID must contain 5–6 letters or numbers.'
            )

            return redirect('register')

    else:

        messages.error(
            request,
            'Invalid user type.'
        )

        return redirect('register')
    
    # ======================================
    # DUPLICATE ENROLLMENT CHECK
    # ======================================

    if UserProfile.objects.filter(
        enrollment_number=enrollment_number
    ).exists():

            messages.error(
            request,
            'An account already exists with this ERP Number or Employee ID.'
        )
    return redirect('register')


    # ======================================
    # PHONE VALIDATION
    # ======================================

    if not phone.isdigit():

        messages.error(
            request,
            'Invalid phone number.'
        )

        return redirect('register')


    if len(phone) != 10:

        messages.error(
            request,
            'Invalid phone number.'
        )

        return redirect('register')


    # ======================================
    # PASSWORD VALIDATION
    # ======================================

    if password != confirm_password:

        messages.error(
            request,
            'Passwords do not match.'
        )

        return redirect('register')


    if len(password) < 8:

        messages.error(
            request,
            'Password must contain at least 8 characters.'
        )

        return redirect('register')


    # ======================================
    # CREATE DJANGO USER
    # ======================================

    user = User.objects.create_user(
        username=username,
        email=email,
        password=password
    )


    # ======================================
    # CREATE USER PROFILE
    # ======================================

    UserProfile.objects.create(
        user=user,
        full_name=full_name,
        user_type=user_type,
        enrollment_number=enrollment_number,
        phone=phone
    )


    # ======================================
    # AUTOMATIC LOGIN
    # ======================================

    login(request, user)


    # ======================================
    # SUCCESS MESSAGE
    # ======================================

    messages.success(
        request,
        'Account created successfully!'
    )


    # ======================================
    # REDIRECT TO HOME
    # ======================================

    return redirect('home')


# ==========================================
# LOGOUT
# ==========================================

def logout_page(request):

    logout(request)

    messages.success(
        request,
        'You have been logged out successfully.'
    )

    return redirect('home')

def books_page(request):
    books = Book.objects.select_related('category').all().order_by('-created_at')

    return render(
        request,
        'books/books.html',
        {
            'books': books
        }
    )


def categories_page(request):
    categories = Category.objects.all().order_by('name')

    return render(
        request,
        'books/categories.html',
        {
            'categories': categories
        }
    )


def category_books(request, category_id):
    category = Category.objects.get(id=category_id)

    books = Book.objects.filter(
        category=category
    ).order_by('-created_at')

    return render(
        request,
        'books/category_books.html',
        {
            'category': category,
            'books': books
        }
    )
def rent_book(request, book_id):

    if not request.user.is_authenticated:
        messages.error(
            request,
            'Please login to rent a book.'
        )
        return redirect('login')

    book = get_object_or_404(
        Book,
        id=book_id
    )

    if book.available_copies <= 0:
        messages.error(
            request,
            'This book is currently not available.'
        )
        return redirect('books')

    if request.method == 'POST':

        start_date = request.POST.get('start_date')
        return_date = request.POST.get('return_date')

        if not start_date or not return_date:
            messages.error(
                request,
                'Please select both dates.'
            )
            return redirect(
                'rent_book',
                book_id=book.id
            )

        try:
            start = datetime.strptime(
                start_date,
                '%Y-%m-%d'
            ).date()

            end = datetime.strptime(
                return_date,
                '%Y-%m-%d'
            ).date()

        except ValueError:
            messages.error(
                request,
                'Invalid date selected.'
            )
            return redirect(
                'rent_book',
                book_id=book.id
            )

        rental_days = (
            end - start
        ).days

        if rental_days <= 0:
            messages.error(
                request,
                'Return date must be after start date.'
            )
            return redirect(
                'rent_book',
                book_id=book.id
            )

        rental_periods = ceil(
            rental_days / book.rental_period_days
        )

        amount = (
            rental_periods *
            book.rental_price
        )

        # Create pending payment
        payment = Payment.objects.create(
            user=request.user,
            book=book,
            start_date=start,
            return_date=end,
            rental_days=rental_days,
            amount=amount,
            payment_status='pending'
        )

        return render(
            request,
            'payments/payment.html',
            {
                'payment': payment,
                'book': book,
                'start_date': start_date,
                'return_date': return_date,
                'rental_days': rental_days,
                'amount': amount,
            }
        )

    return render(
        request,
        'borrowing/rent_book.html',
        {
            'book': book
        }
    )
# ==============================
# MY BORROWINGS
# ==============================

def my_borrowings(request):

    if not request.user.is_authenticated:
        messages.error(
            request,
            'Please login to view your borrowed books.'
        )
        return redirect('login')

    borrowings = Borrowing.objects.select_related(
        'book'
    ).filter(
        user=request.user
    ).order_by(
        '-borrowed_date'
    )

    return render(
        request,
        'borrowing/my_borrowings.html',
        {
            'borrowings': borrowings
        }
    )
# ==============================
# RETURN BOOK
# ==============================
def return_book(request, borrowing_id):

    if not request.user.is_authenticated:
        messages.error(
            request,
            'Please login first.'
        )
        return redirect('login')

    borrowing = get_object_or_404(
        Borrowing,
        id=borrowing_id,
        user=request.user
    )

    if request.method != 'POST':
        return redirect('my_borrowings')

    if borrowing.status == 'returned':
        messages.info(
            request,
            'This book has already been returned.'
        )
        return redirect('my_borrowings')

    book = borrowing.book

    actual_return_date = datetime.now().date()

    # Calculate late days
    late_days = (
        actual_return_date -
        borrowing.return_date
    ).days

    if late_days < 0:
        late_days = 0

    # Get library fine rate
    library_settings = LibrarySettings.objects.first()

    if library_settings:
        fine_per_day = library_settings.fine_per_day
    else:
        fine_per_day = 5

    # Calculate fine
    fine_amount = (
        late_days *
        fine_per_day
    )

    # Update borrowing
    borrowing.status = 'returned'
    borrowing.actual_return_date = actual_return_date
    borrowing.fine_amount = fine_amount
    borrowing.save()

    # Create fine payment if there is a fine
    if fine_amount > 0:

        FinePayment.objects.create(
            borrowing=borrowing,
            user=request.user,
            amount=fine_amount,
            payment_status='pending'
        )

    # Increase available copies
    book.available_copies += 1
    book.save()

    # Message
    if fine_amount > 0:

        messages.warning(
            request,
            f'Book returned. Late fine: ₹{fine_amount}'
        )

    else:

        messages.success(
            request,
            f'"{book.title}" returned successfully.'
        )

    return redirect('my_borrowings')
def pay_fine(request, borrowing_id):

    if not request.user.is_authenticated:
        messages.error(
            request,
            'Please login first.'
        )
        return redirect('login')

    borrowing = get_object_or_404(
        Borrowing,
        id=borrowing_id,
        user=request.user
    )

    if borrowing.fine_amount <= 0:
        messages.info(
            request,
            'There is no fine for this book.'
        )
        return redirect('my_borrowings')

    fine_payment = FinePayment.objects.filter(
        borrowing=borrowing
    ).first()

    if not fine_payment:

        fine_payment = FinePayment.objects.create(
            borrowing=borrowing,
            user=request.user,
            amount=borrowing.fine_amount,
            payment_status='pending'
        )

    if fine_payment.payment_status == 'paid':

        messages.info(
            request,
            'This fine has already been paid.'
        )

        return redirect('my_borrowings')

    return render(
        request,
        'payments/fine_payment.html',
        {
            'fine_payment': fine_payment,
            'borrowing': borrowing,
            'book': borrowing.book,
        }
    )
def about_page(request):
    return render(request, 'public/about.html')