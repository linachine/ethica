from django.contrib import admin
from .models import Category, Post, Comment


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name']


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'category', 'status', 'created_at']
    list_filter = ['status', 'category']
    search_fields = ['title', 'content']
    actions = ['approve_posts', 'reject_posts']

    @admin.action(description='Approve selected posts')
    def approve_posts(self, request, queryset):
        queryset.update(status='approved')

    @admin.action(description='Reject selected posts')
    def reject_posts(self, request, queryset):
        queryset.update(status='rejected')


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['author', 'post', 'created_at']
    search_fields = ['content', 'author__username', 'post__title']
