from django.urls import path
from django.http import HttpResponse

app_name = 'wardrobe'


def gallery_placeholder(request):
    return HttpResponse(
        "<h2 style='font-family:sans-serif;padding:2rem;'>Wardrobe Gallery — Coming Day 5! 👗</h2>"
        "<a href='/' style='font-family:sans-serif;padding:0 2rem;'>← Back to Home</a>"
    )


urlpatterns = [
    path('gallery/', gallery_placeholder, name='gallery'),
]
