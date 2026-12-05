from django.shortcuts import render, get_object_or_404
from blog.models import Post, Category
from django.utils import timezone


def filter_published(queryset):
    now = timezone.now()
    return queryset.filter(is_published=True,
                           category__is_published=True,
                           pub_date__lte=now)


def index(request):
    posts = filter_published(
        Post.objects.select_related('category', 'location',
                                    'author'))[:5]
    return render(request, 'blog/index.html', {'post_list': posts})


def post_detail(request, id):
    post = get_object_or_404(
        filter_published(
            Post.objects.select_related('category', 'location', 'author')),
        pk=id)
    return render(request, 'blog/detail.html', {'post': post})


def category_posts(request, category_slug):
    category = get_object_or_404(Category, slug=category_slug,
                                 is_published=True)
    posts = filter_published(
        category.posts.select_related('location', 'author'))
    return render(request, 'blog/category.html', {
        'category': category,
        'post_list': posts,
    })
