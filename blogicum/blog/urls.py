from django.urls import path

from .views import (
    UpdateProfile,
    PostCreateView,
    UpdatePost,
    CreateComment,
    UpdateComment,
    index,
    post_detail,
    category_posts,
    profile_view,
    delete_post,
    delete_comment
)

app_name = 'blog'


urlpatterns = [
    # Можно лучше:
    # В будущем у нас могут появиться еще маршруты использующие `id`,
    # лучше сразу дать имя `post_id`, чтобы не запутаться.
    path('posts/<int:post_id>/', post_detail, name='post_detail'),
    path('category/<slug:category_slug>/', category_posts,
         name='category_posts'),
    path('', index, name='index'),
    path('profile/<str:username>/', profile_view, name='profile'),
    path('edit_profile/', UpdateProfile.as_view(), name='edit_profile'),
    path('posts/create/', PostCreateView.as_view(), name='create_post'),
    path('posts/<int:post_id>/edit/', UpdatePost.as_view(), name='edit_post'),
    path('posts/<int:post_id>/delete/', delete_post, name='delete_post'),
    path(
        'posts/<int:post_id>/comment/',
        CreateComment.as_view(),
        name='add_comment'
    ),
    path(
        'posts/<int:post_id>/edit_comment/<int:comment_id>/',
        UpdateComment.as_view(),
        name='edit_comment'
    ),
    path(
        'posts/<int:post_id>/delete_comment/<int:comment_id>/',
        delete_comment,
        name='delete_comment'
    )
]
