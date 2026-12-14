from django.shortcuts import render, get_object_or_404, redirect
from .models import Post, Category, Comment
from django.utils import timezone
from django.core.paginator import Paginator
from .forms import RegistrationForm, PostForm, CommentForm, ProfileEditForm
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.contrib.auth import logout

User = get_user_model()


def registration(request):
    if request.user.is_authenticated:
        return redirect('blog:index')
    form = RegistrationForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('login')
    return render(request, 'registration/registration_form.html',
                  {'form': form})


def profile(request, username):
    profile_user = get_object_or_404(User, username=username)
    is_owner = request.user == profile_user
    if is_owner:
        posts = Post.objects.filter(
            author=profile_user
        ).annotate(
            comment_count=Count('comments')
        ).order_by('-pub_date')
    else:
        posts = filter_published(
            Post.objects.filter(author=profile_user)
        ).annotate(
            comment_count=Count('comments')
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


@login_required
def edit_profile(request):
    form = ProfileEditForm(request.POST or None, instance=request.user)
    if form.is_valid():
        form.save()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/user.html',
                  {'form': form})


@login_required
def create_post(request):
    form = PostForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.is_hidden_by_author = not form.cleaned_data['is_published']
        post.save()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def edit_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if request.user != post.author:
        return redirect('blog:post_detail', id=post_id)
    if post.is_hidden_by_admin:
        return redirect('blog:post_detail', id=post_id)
    form = PostForm(request.POST or None, request.FILES or None, instance=post)
    if form.is_valid():
        if form.has_changed():
            post = form.save(commit=False)
            post.is_hidden_by_author = not form.cleaned_data['is_published']
            post.edited_at = timezone.now()
            post.save()
        return redirect('blog:post_detail', id=post_id)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if request.user != post.author:
        return redirect('blog:post_detail', id=post_id)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:profile', username=request.user.username)
    form = PostForm(instance=post)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def add_comment(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if request.user != post.author:
        post = get_object_or_404(
            filter_published(Post.objects.all()), pk=post_id)
    form = CommentForm(request.POST or None)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = post
        comment.save()
        return redirect('blog:post_detail', id=post_id)
    comments = post.comments.select_related('author')
    context = {
        'post': post,
        'comments': comments,
        'form': form,
    }
    return render(request, 'blog/detail.html', context)


@login_required
def edit_comment(request, post_id, comment_id):
    comment = get_object_or_404(Comment, pk=comment_id, post_id=post_id)
    if request.user != comment.author:
        return redirect('blog:post_detail', id=post_id)
    form = CommentForm(request.POST or None, instance=comment)
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', id=post_id)
    context = {'form': form, 'comment': comment}
    return render(request, 'blog/comment.html', context)


@login_required
def delete_comment(request, post_id, comment_id):
    comment = get_object_or_404(Comment, pk=comment_id, post_id=post_id)
    if request.user != comment.author:
        return redirect('blog:post_detail', id=post_id)
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', id=post_id)
    context = {'comment': comment}
    return render(request, 'blog/comment.html', context)


def filter_published(queryset):
    now = timezone.now()
    return queryset.filter(is_published=True,
                           is_hidden_by_author=False,
                           category__is_published=True,
                           pub_date__lte=now)


def index(request):
    posts = filter_published(
        Post.objects.select_related('category', 'location', 'author')
    ).annotate(
        comment_count=Count('comments')
    ).order_by('-pub_date')
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    context = {'page_obj': page_obj}
    return render(request, 'blog/index.html', context)


def post_detail(request, id):
    post = get_object_or_404(Post, pk=id)
    if request.user != post.author:
        post = get_object_or_404(
            filter_published(Post.objects.all()),
            pk=id
        )
    comments = post.comments.select_related('author')
    context = {
        'post': post,
        'comments': comments,
        'form': CommentForm(),
    }
    return render(request, 'blog/detail.html', context)


def category_posts(request, category_slug):
    category = get_object_or_404(Category, slug=category_slug,
                                 is_published=True)
    posts = filter_published(
        category.posts.select_related('location', 'author')
    ).annotate(
        comment_count=Count('comments')
    ).order_by('-pub_date')
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    context = {'page_obj': page_obj, 'category': category}
    return render(request, 'blog/category.html', context)


def logout_view(request):
    logout(request)
    return redirect('blog:index')
