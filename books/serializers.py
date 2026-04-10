from rest_framework import serializers
from .models import Tag, Book

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ('id', 'name', 'created_at')

class BookSerializer(serializers.ModelSerializer):
    tags = TagSerializer(many=True, read_only=True)
    tag_ids = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(), source='tags', many=True, write_only=True, required=False
    )

    class Meta:
        model = Book
        fields = ('id', 'title', 'author', 'description', 'cover_image', 'tags', 'tag_ids', 'total_copies', 'available_copies', 'created_at')
        read_only_fields = ('available_copies',) 
    def create(self, validated_data):
        tags_data = validated_data.pop('tags', [])
        total = validated_data.get('total_copies', 1)
        validated_data['available_copies'] = total
        
        book = getattr(super(), 'create')(validated_data)
        if tags_data:
            book.tags.set(tags_data)
        return book

    def update(self, instance, validated_data):
        if 'total_copies' in validated_data:
            diff = validated_data['total_copies'] - instance.total_copies
            validated_data['available_copies'] = instance.available_copies + diff
            
        tags_data = validated_data.pop('tags', None)
        book = getattr(super(), 'update')(instance, validated_data)
        if tags_data is not None:
            book.tags.set(tags_data)
        return book
