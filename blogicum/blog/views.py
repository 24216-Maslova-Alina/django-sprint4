from django.shortcuts import get_object_or_404, redirect, render
# Можно лучше:
# При использовании часового пояса отличного от UTC, будет
# выскакивать warning, поэтому лучше заменить время на это
# from django.utils import timezone и использовать timezone вместо datetime.
from django.utils.timezone import now
from django.views.generic import CreateView, UpdateView
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse, reverse_lazy
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.db.models import Count

from core.constants import POSTS_BY_PAGE
from .models import Category, Post, User, Comment
from .forms import PostForm, CommentForm


# Надо исправить:
# Вызов now() на уровне модуля недопустим.
# POSTS = Post.objects.filter(..., pub_date__lt=now(),) Так делать нельзя.
# NOW = now()

# Надо исправить:
# Выносим повторяющийся код в функцию.
# Можно лучше:
# Можно рассказать про менеджеры моделей и queryset и вынести туда.
def filtered_select_posts(posts):
    # Можно лучше: Тут может быть queryset, а может быть Post.objects,
    # лучше так, как тут, но нужно рассказать про эту версию.
    # Можно лучше:
    # Студенты проходили в теории оптимизацию запросов, напоминаем им об этом.
    # https://django.fun/tutorials/select_related-i-prefetch_related-v-django/
    return posts.select_related(
        'author', 'category', 'location'
    ).filter(
        is_published=True,
        pub_date__lte=now(),
        category__is_published=True,
    )


def index(request):
    post_list = filtered_select_posts(Post.objects)
    post_list = pagination(request, post_list)
    # Надо исправить:
    # Тут чаще всего есть и сортировка и срез 5 постов, убираем сортировку
    # в модель, а срез в константу.
    return render(request, 'blog/index.html', {'page_obj': post_list})


def post_detail(request, post_id):
    # Надо исправить:
    # Тут студенты часто в get_object_or_404 вставляют еще и filter,
    # объясняем им, что шорткат может принимать так же несколько аргументов.
    # Надо исправить:
    # ВНИМАНИЕ! Студенты любят писать тут .values(), он тут не нужен,
    # обсуждение тут https://app.pachca.com/chats?thread_id=1960571
    post = get_object_or_404(
        Post.objects,
        id=post_id
    )

    user = post.author
    if request.user != user:
        post = get_object_or_404(
            filtered_select_posts(Post.objects),
            id=post_id
        )

    comments = post.comments.all()

    context = {
        'post': post,
        'comments': comments,
        'form': CommentForm(),
    }
    return render(request, 'blog/detail.html', context)


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True
    )
    # Можно лучше:
    # Напоминаем, что достать посты можно из категории, используя related_name.
    post_list = filtered_select_posts(category.posts)
    post_list = pagination(request, post_list)
    # Надо исправить:
    # Фильтрация по категории должна происходить по объекту, а не по слаг.
    return render(request, 'blog/category.html', {
        'page_obj': post_list,
        'category': category
    })


def profile_view(request, username):
    user = get_object_or_404(User, username=username)
    posts = Post.objects.filter(author=user)

    if request.user != user:
        posts = filtered_select_posts(posts)

    posts = pagination(request, posts)

    context = {
        'profile': user,
        'page_obj': posts
    }
    return render(request, 'blog/profile.html', context)


def pagination(request, posts):
    posts = posts.annotate(comment_count=Count('comments'))
    posts = posts.order_by('-pub_date')
    paginator = Paginator(posts, POSTS_BY_PAGE)

    page_number = request.GET.get('page')
    return paginator.get_page(page_number)


@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)

    if request.method == 'POST':
        post.delete()
        return redirect('blog:index')

    return render(request, 'blog/create.html', {'post': post})


@login_required
def delete_comment(request, comment_id, post_id):
    comment = get_object_or_404(Comment, id=comment_id, post_id=post_id)

    if comment.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)

    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)

    return render(request, 'blog/comment.html', {'comment': comment})


class RegistrationView(CreateView):
    form_class = UserCreationForm
    template_name = 'registration/registration_form.html'
    success_url = reverse_lazy('blog:index')


class UpdateProfile(LoginRequiredMixin, UpdateView):
    model = User
    fields = ('first_name', 'last_name', 'username', 'email')
    template_name = 'blog/user.html'

    def get_object(self):
        return self.request.user

    def get_success_url(self):
        return reverse(
            'blog:profile',
            kwargs={'username': self.object.username}
        )


class PostCreateView(LoginRequiredMixin, CreateView):
    form_class = PostForm
    template_name = 'blog/create.html'

    def get_success_url(self):
        return reverse(
            'blog:profile',
            kwargs={'username': self.object.author.username}
        )

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)


class UpdatePost(LoginRequiredMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/create.html'
    pk_url_kwarg = 'post_id'

    def dispatch(self, request, *args, **kwargs):
        post = self.get_object()

        if request.user != post.author:
            return redirect('blog:post_detail', post_id=post.pk)

        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        return reverse('blog:post_detail', kwargs={'post_id': self.object.pk})


class CreateComment(LoginRequiredMixin, CreateView):
    form_class = CommentForm
    template_name = 'blog/detail.html'

    def get_success_url(self):
        return reverse(
            'blog:post_detail',
            kwargs={'post_id': self.object.post.id}
        )

    def form_valid(self, form):
        post = get_object_or_404(Post, pk=self.kwargs['post_id'])
        if self.request.user != post.author:
            post = get_object_or_404(
                filtered_select_posts(Post.objects),
                pk=self.kwargs['post_id']
            )

        form.instance.post = post
        form.instance.author = self.request.user
        return super().form_valid(form)


class UpdateComment(LoginRequiredMixin, UpdateView):
    model = Comment
    form_class = CommentForm
    template_name = 'blog/comment.html'
    pk_url_kwarg = 'comment_id'

    def dispatch(self, request, *args, **kwargs):
        comment = self.get_object()

        if request.user != comment.author:
            return redirect('blog:post_detail', post_id=comment.post_id)

        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        return reverse(
            'blog:post_detail',
            kwargs={'post_id': self.object.post_id}
        )

    def get_queryset(self):
        return super().get_queryset().filter(post_id=self.kwargs['post_id'])
