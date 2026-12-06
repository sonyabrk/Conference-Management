from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.decorators import login_required

from .forms import AuthorForm
from .models import Author


def author_list(request):
    authors = Author.objects.with_talk_counts().order_by("name")
    return render(request, "authors/author_list.html", {"authors": authors})


def author_detail(request, author_id):
    author = get_object_or_404(Author, pk=author_id)
    talks = author.talks.active().select_related("section").order_by("time_slot")
    context = {"author": author, "talks": talks}
    return render(request, "authors/author_detail.html", context)


@login_required
def author_create(request):
    if request.method == "POST":
        form = AuthorForm(request.POST)
        if form.is_valid():
            author = form.save()
            messages.success(request, "Автор добавлен.")
            return redirect(author)
    else:
        form = AuthorForm()
    return render(request, "authors/author_form.html", {"form": form})
