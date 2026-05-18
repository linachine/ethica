from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Posts
    path('posts/', views.post_list, name='post_list'),
    path('posts/create/', views.create_post, name='create_post'),
    path('posts/<int:post_id>/', views.post_detail, name='post_detail'),

    # Editor
    path('editor/', views.editor_approval, name='editor_approval'),
    path('editor/approve/<int:post_id>/', views.approve_post, name='approve_post'),
    path('editor/reject/<int:post_id>/', views.reject_post, name='reject_post'),

    path('posts/<int:post_id>/delete/', views.delete_post, name='delete_post'),
    path('posts/<int:post_id>/comment/', views.add_comment, name='add_comment'),
    path('comments/<int:comment_id>/delete/', views.delete_comment, name='delete_comment'),

    # User profile
    path('profile/', views.profile, name='profile'),
    path('users/<str:username>/', views.public_profile, name='public_profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/password/', views.change_password, name='change_password'),
    path('profile/delete/', views.delete_account, name='delete_account'),

    # Admin user management
    path('accounts/', views.admin_users, name='admin_users'),
    path('accounts/<int:user_id>/toggle-staff/', views.admin_toggle_staff, name='admin_toggle_staff'),
    path('accounts/<int:user_id>/delete/', views.admin_delete_user, name='admin_delete_user'),

    # Admin post management
    path('accounts/posts/', views.admin_manage_posts, name='admin_manage_posts'),
    path('accounts/posts/<int:post_id>/delete/', views.admin_delete_any_post, name='admin_delete_any_post'),

    # Admin category management
    path('accounts/categories/', views.admin_categories, name='admin_categories'),
    path('accounts/categories/create/', views.admin_create_category, name='admin_create_category'),
    path('accounts/categories/<int:category_id>/edit/', views.admin_edit_category, name='admin_edit_category'),
    path('accounts/categories/<int:category_id>/delete/', views.admin_delete_category, name='admin_delete_category'),

    # Admin comment moderation
    path('accounts/comments/', views.admin_comments, name='admin_comments'),
    path('accounts/comments/<int:comment_id>/delete/', views.admin_delete_any_comment, name='admin_delete_any_comment'),
]
