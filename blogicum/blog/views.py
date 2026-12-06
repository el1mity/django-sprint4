from django.shortcuts import render, get_object_or_404, redirect
from .models import Post, Category
from django.utils import timezone
from django.core.paginator import Paginator
from .forms import RegistrationForm, PostForm
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required

User = get_user_model()


def registration(request):
    form = RegistrationForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('login')
    return render(request, 'registration/registration_form.html', {'form': form})


def profile(request, username):
    profile_user = get_object_or_404(User, username=username)
    is_owner = request.user == profile_user
    if is_owner:
         posts = Post.objects.filter(author=profile_user).order_by('-pub_date')
    else:
        posts = filter_published(
            Post.objects.filter(author=profile_user)
        ).order_by('-pub_date')
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    context = {
        'profile': profile_user,
        'page_obj': page_obj,
        'is_owner': is_owner
    }
    return render(request, 'blog/profile.html', context)


def edit_profile(request):
    return render(request, 'blog/edit_profile.html')


@login_required
def create_post(request):
    form = PostForm(request.POST or None, request.FILES or None)
    if form.is_valid():
       post = form.save(commit=False)
       post.author = request.user
       post.save()
       return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html', {'form': form})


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
