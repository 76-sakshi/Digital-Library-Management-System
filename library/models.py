from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator


from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator

class UserProfile(models.Model):

    USER_TYPE_CHOICES = [
        ('student', 'Student'),
        ('teacher', 'Teacher'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    full_name = models.CharField(max_length=100)

    user_type = models.CharField(
        max_length=10,
        choices=USER_TYPE_CHOICES
    )

    enrollment_number = models.CharField(
        max_length=12,
        unique=True
    )

    phone = models.CharField(
        max_length=10,
        validators=[
            RegexValidator(
                regex=r'^\d{10}$',
                message='Phone number must contain exactly 10 digits.'
            )
        ]
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def clean(self):
        super().clean()

        if self.user_type == 'student':
            if not self.enrollment_number.isdigit() or len(self.enrollment_number) != 12:
                raise ValidationError({
                    'enrollment_number':
                    'Student ERP Number must contain exactly 12 digits.'
                })

        elif self.user_type == 'teacher':
            import re

            if not re.fullmatch(
                r'[A-Za-z0-9]{5,6}',
                self.enrollment_number
            ):
                raise ValidationError({
                    'enrollment_number':
                    'Teacher Employee ID must contain 5–6 letters or numbers.'
                })

    def __str__(self):
        return f"{self.full_name} - {self.user_type}"
    
class Category(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True
    )

    description = models.TextField(
        blank=True
    )

    def __str__(self):
        return self.name


class Book(models.Model):

    title = models.CharField(
        max_length=200
    )

    author = models.CharField(
        max_length=150
    )

    isbn = models.CharField(
        max_length=20,
        unique=True
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='books'
    )
    edition = models.CharField(
    max_length=50,
    null=True,
    blank=True
)
    publisher = models.CharField(
        max_length=150,
        blank=True
    )

    publication_year = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    description = models.TextField(
        blank=True
    )

    cover_image = models.ImageField(
        upload_to='book_covers/',
        blank=True,
        null=True
    )

    total_copies = models.PositiveIntegerField(
        default=1
    )

    available_copies = models.PositiveIntegerField(
        default=1
    )
    rental_price = models.DecimalField(
    max_digits=8,
    decimal_places=2,
    default=15.00
)

    rental_period_days = models.PositiveIntegerField(
    default=7
)
    

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.title

# ==============================
# PAYMENT
# ==============================

class Payment(models.Model):

    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='payments'
    )

    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='payments'
    )

    start_date = models.DateField()

    return_date = models.DateField()

    rental_days = models.PositiveIntegerField()

    amount = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    payment_status = models.CharField(
        max_length=10,
        choices=PAYMENT_STATUS_CHOICES,
        default='pending'
    )
    razorpay_order_id = models.CharField(
    max_length=100,
    unique=True,
    null=True,
    blank=True
)
    transaction_id = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        unique=True
    )

    payment_date = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.user.username} - {self.book.title} - ₹{self.amount}"
# ==============================
# BORROWING
# ==============================

class Borrowing(models.Model):

    STATUS_CHOICES = [
        ('borrowed', 'Borrowed'),
        ('returned', 'Returned'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='borrowings'
    )

    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='borrowings'
    )

    payment = models.OneToOneField(
        Payment,
        on_delete=models.CASCADE,
        related_name='borrowing'
    )

    borrowed_date = models.DateField()

    return_date = models.DateField()

    actual_return_date = models.DateField(
        null=True,
        blank=True
    )
    fine_amount = models.DecimalField(
    max_digits=8,
    decimal_places=2,
    default=0.00
)
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='borrowed'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.user.username} - {self.book.title} - {self.status}"

class LibrarySettings(models.Model):

    fine_per_day = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=5.00
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"Fine per day: ₹{self.fine_per_day}"

class FinePayment(models.Model):

    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
    ]

    borrowing = models.OneToOneField(
        Borrowing,
        on_delete=models.CASCADE,
        related_name='fine_payment'
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='fine_payments'
    )

    amount = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    payment_status = models.CharField(
        max_length=10,
        choices=PAYMENT_STATUS_CHOICES,
        default='pending'
    )

    payment_date = models.DateTimeField(
        auto_now_add=True
    )

    confirmed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    def __str__(self):
        return (
            f"{self.user.username} - "
            f"Fine ₹{self.amount} - "
            f"{self.payment_status}"
        )