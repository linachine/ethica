from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q, Count
from .models import Post, Category, Comment, UserProfile
from .forms import RegistrationForm, PostForm, EditProfileForm, StyledPasswordChangeForm, CommentForm, CategoryForm



def home(request):
    approved = Post.objects.filter(status='approved', author__is_staff=False, author__is_superuser=False)
    recent_posts = approved.order_by('-created_at')[:6]
    categories = Category.objects.all()
    contributors = User.objects.filter(is_staff=False, is_superuser=False)
    editors = User.objects.filter(is_staff=True, is_superuser=False)
    return render(request, 'tasks/home.html', {
        'recent_posts': recent_posts,
        'categories': categories,
        'total_posts': approved.count(),
        'total_categories': categories.count(),
        'total_contributors': contributors.count(),
        'total_editors': editors.count(),
    })


def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.save()
            login(request, user)
            messages.success(request, 'Welcome. Your account has been created.')
            return redirect('home')
    else:
        form = RegistrationForm()
    return render(request, 'tasks/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            next_url = request.GET.get('next', 'home')
            return redirect(next_url)
        messages.error(request, 'Invalid username or password.')
    return render(request, 'tasks/login.html')


def logout_view(request):
    logout(request)
    return redirect('home')


def post_list(request):
    approved = Post.objects.filter(status='approved', author__is_staff=False, author__is_superuser=False).select_related('author', 'category')
    total_count = approved.count()
    posts = approved
    categories = Category.objects.prefetch_related('posts')

    category_id = request.GET.get('category', '')
    query = request.GET.get('q', '').strip()
    selected_category_name = ''

    if category_id:
        posts = posts.filter(category_id=category_id)
        try:
            selected_category_name = Category.objects.get(id=category_id).name
        except Category.DoesNotExist:
            pass
    if query:
        posts = posts.filter(Q(title__icontains=query) | Q(content__icontains=query))

    posts_count = posts.count()
    paginator = Paginator(posts, 6)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'tasks/post_list.html', {
        'posts': page_obj,
        'page_obj': page_obj,
        'categories': categories,
        'selected_category': category_id,
        'selected_category_name': selected_category_name,
        'query': query,
        'total_count': total_count,
        'posts_count': posts_count,
    })


def post_detail(request, post_id):
    if request.user.is_authenticated and request.user.is_staff:
        post = get_object_or_404(Post, id=post_id)
    else:
        post = get_object_or_404(Post, id=post_id, status='approved',
                                  author__is_staff=False, author__is_superuser=False)
    comments = post.comments.select_related('author').filter(author__is_staff=False, author__is_superuser=False)
    form = CommentForm()
    return render(request, 'tasks/post_detail.html', {
        'post': post,
        'comments': comments,
        'comment_form': form,
    })


@login_required
def add_comment(request, post_id):
    post = get_object_or_404(Post, id=post_id, status='approved')
    if request.method == 'POST' and not request.user.is_staff:
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
    return redirect('post_detail', post_id=post_id)


@login_required
def delete_comment(request, comment_id):
    if request.method == 'POST':
        comment = get_object_or_404(Comment, id=comment_id)
        if request.user == comment.author:
            post_id = comment.post_id
            comment.delete()
            return redirect('post_detail', post_id=post_id)
    return redirect('home')


@login_required
def create_post(request):
    if request.user.is_staff:
        return redirect('home')
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.status = 'pending'
            post.save()
            messages.success(request, 'Your submission has been received and is awaiting review.')
            return redirect('post_list')
    else:
        form = PostForm()
    return render(request, 'tasks/create_post.html', {'form': form})


@login_required
def editor_approval(request):
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Access restricted to editors.')
        return redirect('home')
    active_tab = request.GET.get('tab', 'pending')
    pending = Post.objects.filter(status='pending').select_related('author', 'category').order_by('-created_at')
    if request.user.is_superuser:
        approved = Post.objects.filter(status='approved').select_related('author', 'category', 'handled_by').order_by('-created_at')
        rejected = Post.objects.filter(status='rejected').select_related('author', 'category', 'handled_by').order_by('-created_at')
    else:
        approved = Post.objects.filter(status='approved', handled_by=request.user).select_related('author', 'category', 'handled_by').order_by('-created_at')
        rejected = Post.objects.filter(status='rejected', handled_by=request.user).select_related('author', 'category', 'handled_by').order_by('-created_at')
    return render(request, 'tasks/editor_approval.html', {
        'pending_posts': pending,
        'approved_posts': approved,
        'rejected_posts': rejected,
        'active_tab': active_tab,
    })


@login_required
def approve_post(request, post_id):
    if not request.user.is_staff:
        return redirect('home')
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id)
        post.status = 'approved'
        post.handled_by = request.user
        post.save()
        messages.success(request, f'"{post.title}" has been approved.')
    return redirect('editor_approval')


@login_required
def reject_post(request, post_id):
    if not request.user.is_staff:
        return redirect('home')
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id)
        post.status = 'rejected'
        post.rejection_reason = request.POST.get('rejection_reason', '').strip()
        post.handled_by = request.user
        post.save()
        messages.success(request, f'"{post.title}" has been rejected.')
    return redirect('editor_approval')


# ── Post deletion ────────────────────────────────────────

@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, author=request.user)
    if request.method == 'POST':
        title = post.title
        post.delete()
        messages.success(request, f'"{title}" has been deleted.')
    return redirect('profile')


# ── User profile ─────────────────────────────────────────

def public_profile(request, username):
    profile_user = get_object_or_404(User, username=username)
    if profile_user.is_staff or profile_user.is_superuser:
        return redirect('home')
    user_profile, _ = UserProfile.objects.get_or_create(user=profile_user)
    posts = Post.objects.filter(author=profile_user, status='approved').order_by('-created_at')
    return render(request, 'tasks/public_profile.html', {
        'profile_user': profile_user,
        'user_profile': user_profile,
        'posts': posts,
    })


@login_required
def profile(request):
    if request.user.is_superuser and request.GET.get('tab') != 'settings':
        return redirect('admin_users')
    if request.user.is_staff and not request.user.is_superuser and request.GET.get('tab') != 'settings':
        return redirect('editor_approval')
    user_posts = Post.objects.filter(author=request.user).order_by('-created_at')
    profile_obj, _ = UserProfile.objects.get_or_create(user=request.user)
    active_tab = request.GET.get('tab', 'posts')
    settings_form = EditProfileForm(instance=request.user, profile=profile_obj)
    password_form = StyledPasswordChangeForm(request.user)
    return render(request, 'tasks/profile.html', {
        'user_posts': user_posts,
        'active_tab': active_tab,
        'settings_form': settings_form,
        'password_form': password_form,
        'profile_obj': profile_obj,
    })


@login_required
def edit_profile(request):
    if request.method == 'POST':
        profile_obj, _ = UserProfile.objects.get_or_create(user=request.user)
        form = EditProfileForm(request.POST, instance=request.user, profile=profile_obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated.')
        else:
            messages.error(request, 'Please correct the errors below.')
    return redirect('profile' + '?tab=settings')


@login_required
def change_password(request):
    if request.method == 'POST':
        form = StyledPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Password changed successfully.')
        else:
            messages.error(request, 'Please correct the errors below.')
    return redirect('profile' + '?tab=settings')


@login_required
def delete_account(request):
    if request.user.is_staff or request.user.is_superuser:
        messages.error(request, 'Staff accounts cannot be self-deleted.')
        return redirect('profile' + '?tab=settings')
    if request.method == 'POST':
        password = request.POST.get('password', '')
        user = authenticate(request, username=request.user.username, password=password)
        if user:
            logout(request)
            user.delete()
            messages.success(request, 'Your account has been deleted.')
            return redirect('home')
        messages.error(request, 'Incorrect password. Account not deleted.')
    return render(request, 'tasks/delete_account.html')


# ── Admin user management ────────────────────────────────

@login_required
def admin_users(request):
    if not request.user.is_superuser:
        messages.error(request, 'Access restricted to administrators.')
        return redirect('home')
    query = request.GET.get('q', '').strip()
    qs = User.objects.annotate(
        approved_posts_count=Count('posts', filter=Q(posts__status='approved')),
        rejected_posts_count=Count('posts', filter=Q(posts__status='rejected')),
    ).order_by('date_joined')
    if query:
        qs = qs.filter(
            Q(username__icontains=query) | Q(email__icontains=query) |
            Q(first_name__icontains=query) | Q(last_name__icontains=query)
        )
    paginator = Paginator(qs, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'tasks/admin_users.html', {'users': page_obj, 'page_obj': page_obj, 'query': query})


@login_required
def admin_toggle_staff(request, user_id):
    if not request.user.is_superuser:
        return redirect('home')
    if request.method == 'POST':
        target = get_object_or_404(User, id=user_id)
        if target == request.user:
            messages.error(request, 'You cannot change your own editor status.')
        else:
            target.is_staff = not target.is_staff
            target.save()
            status = 'granted editor access to' if target.is_staff else 'removed editor access from'
            messages.success(request, f'Successfully {status} {target.username}.')
    return redirect('admin_users')


@login_required
def admin_delete_user(request, user_id):
    if not request.user.is_superuser:
        return redirect('home')
    if request.method == 'POST':
        target = get_object_or_404(User, id=user_id)
        if target == request.user:
            messages.error(request, 'You cannot delete your own account from here.')
        else:
            username = target.username
            target.delete()
            messages.success(request, f'Account "{username}" has been deleted.')
    return redirect('admin_users')


@login_required
def admin_manage_posts(request):
    if not request.user.is_superuser:
        messages.error(request, 'Access restricted to administrators.')
        return redirect('home')
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()
    qs = Post.objects.select_related('author', 'category', 'handled_by').order_by('-created_at')
    if query:
        qs = qs.filter(
            Q(title__icontains=query) |
            Q(author__username__icontains=query) |
            Q(category__name__icontains=query) |
            Q(handled_by__username__icontains=query)
        )
    if status_filter in ('approved', 'pending', 'rejected'):
        qs = qs.filter(status=status_filter)
    paginator = Paginator(qs, 5)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'tasks/admin_posts.html', {
        'all_posts': page_obj, 'page_obj': page_obj,
        'query': query, 'status_filter': status_filter,
    })


@login_required
def admin_delete_any_post(request, post_id):
    if not request.user.is_superuser:
        return redirect('home')
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id)
        title = post.title
        post.delete()
        messages.success(request, f'Post "{title}" has been deleted.')
    return redirect('admin_manage_posts')


# ── Admin category management ────────────────────────────

@login_required
def admin_categories(request):
    if not request.user.is_superuser:
        messages.error(request, 'Access restricted to administrators.')
        return redirect('home')
    qs = Category.objects.annotate(
        approved_count=Count('posts', filter=Q(posts__status='approved')),
        pending_count=Count('posts', filter=Q(posts__status='pending')),
        rejected_count=Count('posts', filter=Q(posts__status='rejected')),
    ).order_by('name')
    create_form = CategoryForm()
    edit_category = None
    edit_form = None
    edit_id = request.GET.get('edit')
    if edit_id:
        try:
            edit_category = Category.objects.get(id=edit_id)
            edit_form = CategoryForm(instance=edit_category)
        except Category.DoesNotExist:
            pass
    paginator = Paginator(qs, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'tasks/admin_categories.html', {
        'categories': page_obj,
        'page_obj': page_obj,
        'create_form': create_form,
        'edit_form': edit_form,
        'edit_category': edit_category,
    })


@login_required
def admin_create_category(request):
    if not request.user.is_superuser:
        return redirect('home')
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, f'Category "{form.cleaned_data["name"]}" created.')
        else:
            messages.error(request, 'Invalid category name.')
    return redirect('admin_categories')


@login_required
def admin_edit_category(request, category_id):
    if not request.user.is_superuser:
        return redirect('home')
    if request.method == 'POST':
        category = get_object_or_404(Category, id=category_id)
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category updated.')
        else:
            messages.error(request, 'Invalid category name.')
    return redirect('admin_categories')


@login_required
def admin_delete_category(request, category_id):
    if not request.user.is_superuser:
        return redirect('home')
    if request.method == 'POST':
        category = get_object_or_404(Category, id=category_id)
        name = category.name
        category.delete()
        messages.success(request, f'Category "{name}" deleted.')
    return redirect('admin_categories')


# ── Admin comment moderation ─────────────────────────────

@login_required
def admin_comments(request):
    if not request.user.is_superuser:
        messages.error(request, 'Access restricted to administrators.')
        return redirect('home')
    query = request.GET.get('q', '').strip()
    qs = Comment.objects.select_related('author', 'post').order_by('-created_at')
    if query:
        qs = qs.filter(Q(author__username__icontains=query) | Q(post__title__icontains=query) | Q(content__icontains=query))
    paginator = Paginator(qs, 5)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'tasks/admin_comments.html', {'comments': page_obj, 'page_obj': page_obj, 'query': query})


@login_required
def admin_delete_any_comment(request, comment_id):
    if not request.user.is_superuser:
        return redirect('home')
    if request.method == 'POST':
        comment = get_object_or_404(Comment, id=comment_id)
        comment.delete()
        messages.success(request, 'Comment deleted.')
    return redirect('admin_comments')
