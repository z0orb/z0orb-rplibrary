from rest_framework import serializers
from .models import Borrowing
from books.models import Book
from books.serializers import BookSerializer

class BorrowingSerializer(serializers.ModelSerializer):
    book_details = BookSerializer(source='book', read_only=True)
    book_id = serializers.PrimaryKeyRelatedField(
        queryset=Book.objects.all(), source='book', write_only=True
    )
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Borrowing
        fields = ('id', 'user', 'book_id', 'book_details', 'status', 'borrow_date', 'return_date')
        read_only_fields = ('status', 'borrow_date', 'return_date')

    def validate(self, attrs):
        book = attrs.get('book')
        if book.available_copies <= 0:
            raise serializers.ValidationError({"book": "This book is currently not available for borrowing."})
        return attrs

    def create(self, validated_data):
        book = validated_data['book']
        book.available_copies -= 1
        book.save()

        return super().create(validated_data)
