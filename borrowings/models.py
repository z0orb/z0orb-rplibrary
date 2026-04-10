from django.db import models
from django.conf import settings
from books.models import Book
from core.models import TimeStampedModel

class Borrowing(TimeStampedModel):
    STATUS_CHOICES = (
        ('BORROWED', 'Borrowed'),
        ('RETURN_REQUESTED', 'Return Requested'),
        ('RETURNED', 'Returned'),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='borrowings')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='borrowings')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='BORROWED')
    borrow_date = models.DateTimeField(auto_now_add=True)
    return_date = models.DateTimeField(null=True, blank=True) 

    def __str__(self):
        return f"{self.user.email} borrowed {self.book.title}"
