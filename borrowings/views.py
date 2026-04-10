from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import Borrowing
from .serializers import BorrowingSerializer
from core.permissions import IsAdminRole

class BorrowingViewSet(viewsets.ModelViewSet):
    serializer_class = BorrowingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'Admin':
            return Borrowing.objects.all().order_by('-borrow_date')
        return Borrowing.objects.filter(user=user).order_by('-borrow_date')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def request_return(self, request, pk=None):
        borrowing = self.get_object()
        
        if borrowing.user != request.user and request.user.role != 'Admin':
            return Response({"detail": "You do not have permission to perform this action."}, status=status.HTTP_403_FORBIDDEN)
            
        if borrowing.status != 'BORROWED':
            return Response({"detail": "This book is not currently marked as borrowed or already requested return."}, status=status.HTTP_400_BAD_REQUEST)
            
        borrowing.status = 'RETURN_REQUESTED'
        borrowing.return_date = timezone.now()
        borrowing.save()
        return Response({"status": "Return requested. Please bring the physical book to the lab."}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], permission_classes=[IsAdminRole])
    def confirm_return(self, request, pk=None):
        borrowing = self.get_object()
        
        if borrowing.status == 'RETURNED':
            return Response({"detail": "This book has already been returned."}, status=status.HTTP_400_BAD_REQUEST)
            
        borrowing.status = 'RETURNED'
        borrowing.return_date = timezone.now()
        borrowing.save()
        
        book = borrowing.book
        book.available_copies += 1
        book.save()
        
        return Response({"status": "Return confirmed. Book is now available."}, status=status.HTTP_200_OK)
