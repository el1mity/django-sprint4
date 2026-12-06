from django.contrib import admin
from .models import Category, Location, Post, Comment

admin.site.empty_value_display = 'Не задано'


class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        'is_published',
        'title',
        'slug'
    )


class LocationAdmin(admin.ModelAdmin):
    list_display = (
        'is_published',
        'name'
    )


class PostAdmin(admin.ModelAdmin):
    list_display = (
        'pub_date',
        'author',
        'category',
        'is_published',
        'title',
    )


class CommentAdmin(admin.ModelAdmin):
    list_display = ('post', 'author', 'created_at')


admin.site.register(Post, PostAdmin)
admin.site.register(Category, CategoryAdmin)
admin.site.register(Location, LocationAdmin)
admin.site.register(Comment, CommentAdmin)
