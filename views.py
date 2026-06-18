from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User

from .forms import RegisterForm, PostForm
from .models import Post, Like, Comment, Follow


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')

    else:
        form = RegisterForm()

    return render(request, 'register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')

    else:
        form = AuthenticationForm()

    return render(request, 'login.html', {'form': form})


def user_logout(request):
    logout(request)
    return redirect('login')


@login_required
def home(request):

    if request.method == 'POST':
        form = PostForm(request.POST)

        if form.is_valid():
            post = form.save(commit=False)
            post.user = request.user
            post.save()

            return redirect('home')

    else:
        form = PostForm()

    posts = Post.objects.all().order_by('-created_at')

    return render(request,
                  'home.html',
                  {'form': form, 'posts': posts})

@login_required
def like_post(request, post_id):

    post = Post.objects.get(id=post_id)

    like_exists = Like.objects.filter(
        post=post,
        user=request.user
    ).exists()

    if not like_exists:
        Like.objects.create(
            post=post,
            user=request.user
        )

    return redirect('home')

@login_required
def like_post(request, post_id):
    post = Post.objects.get(id=post_id)

    if not Like.objects.filter(post=post, user=request.user).exists():
        Like.objects.create(post=post, user=request.user)

    return redirect('home')


@login_required
def add_comment(request, post_id):

    if request.method == 'POST':
        post = Post.objects.get(id=post_id)

        text = request.POST.get('comment')

        Comment.objects.create(
            post=post,
            user=request.user,
            text=text
        )

    return redirect('home')


@login_required
def profile(request, user_id):

    profile_user = User.objects.get(id=user_id)

    posts = Post.objects.filter(user=profile_user)

    followers = Follow.objects.filter(
        following=profile_user
    ).count()

    following = Follow.objects.filter(
        follower=profile_user
    ).count()

    return render(
        request,
        'profile.html',
        {
            'profile_user': profile_user,
            'posts': posts,
            'followers': followers,
            'following': following
        }
    )


@login_required
def follow_user(request, user_id):

    user_to_follow = User.objects.get(id=user_id)

    if user_to_follow != request.user:

        if not Follow.objects.filter(
            follower=request.user,
            following=user_to_follow
        ).exists():

            Follow.objects.create(
                follower=request.user,
                following=user_to_follow
            )

    return redirect('profile', user_id=user_id)