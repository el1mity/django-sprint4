from django.shortcuts import render, get_object_or_404, redirect
from .models import Post, Category
from django.utils import timezone
from django.core.paginator import Paginator
from .forms import RegistrationForm


def registration(request):
    form = RegistrationForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('login')
    return render(request, 'registration/registration_form.html', {'form': form})


def filter_published(queryset):
    now = timezone.now()
    return queryset.filter(is_published=True,
                           category__is_published=True,
                           pub_date__lte=now)


def index(request):
    posts = filter_published(
        Post.objects.select_related('category', 'location',
                                    'author')).order_by('-pub_date')
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    context = {'page_obj': page_obj}
    return render(request, 'blog/index.html', context)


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
        category.posts.select_related('location', 'author'
                                      ).order_by('-pub_date'))
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    context = {'page_obj': page_obj, 'category': category}
    return render(request, 'blog/category.html', context)
