from django.contrib import admin
from .models import Category, Location, Post, Comment

admin.site.empty_value_display = 'Не задано'


@admin.action(description='Скрыть выбранные')
def make_unpublished(modeladmin, request, queryset):
    if modeladmin.model == Post:
        queryset.update(is_published=False, is_hidden_by_admin=True)
    else:
        queryset.update(is_published=False)

@admin.action(description='Опубликовать выбранные')
def make_published(modeladmin, request, queryset):
    if modeladmin.model == Post:
        queryset.update(is_published=True, is_hidden_by_admin=False,
                        is_hidden_by_author=False)
    else:
        queryset.update(is_published=True)


class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'is_published',
        'slug'
    )
    list_per_page = 10
    list_editable = ('is_published',)
    actions = [make_published, make_unpublished]


class LocationAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'is_published'
    )
    list_per_page = 10
    list_editable = ('is_published',)
    actions = [make_published, make_unpublished]


class PostAdmin(admin.ModelAdmin):
    list_display = (
        'pub_date',
        'author',
        'category',
        'is_published',
        'title',
        'is_hidden_by_admin',
        'is_hidden_by_author',
        'edited_at'
    )
    list_filter = ('is_published', 'is_hidden_by_admin', 'category')
    list_per_page = 10
    list_editable = ('is_published',)
    actions = [make_published, make_unpublished]


class CommentAdmin(admin.ModelAdmin):
    list_display = ('post', 'author', 'text', 'created_at')
    list_filter = ('author', 'created_at')
    list_per_page = 10


admin.site.register(Post, PostAdmin)
admin.site.register(Category, CategoryAdmin)
admin.site.register(Location, LocationAdmin)
admin.site.register(Comment, CommentAdmin)
