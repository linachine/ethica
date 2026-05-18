from .models import Post


def pending_count(request):
    if request.user.is_authenticated and request.user.is_staff:
        return {'pending_count': Post.objects.filter(status='pending').count()}
    return {'pending_count': 0}
