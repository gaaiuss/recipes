from typing import TYPE_CHECKING

from django.contrib import messages
from django.contrib.auth import authenticate
from django.contrib.auth import login as django_login
from django.contrib.auth import logout as django_logout
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponseRedirect
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.text import slugify

from authors.forms import LoginForm, RegisterForm
from authors.forms.recipe_form import AuthorRecipeForm
from recipes.models import Recipe

if TYPE_CHECKING:
    from django.http import HttpRequest, HttpResponse


def register(request: HttpRequest) -> HttpResponse:
    """
    This is the view responsible to render the form.
    """
    template_name = "authors/pages/register.html"
    register_form_data = request.session.get("register_form_data")
    form = RegisterForm(register_form_data)

    return render(
        request=request,
        template_name=template_name,
        context={
            "form": form,
            "form_action": reverse("authors:register_create"),
        },
    )


def register_create(request: HttpRequest) -> HttpResponseRedirect:
    """
    This view is responsible to redirect back to the form if the page is reloaded.
    """
    if not request.POST:
        raise Http404

    request.session["register_form_data"] = request.POST
    form = RegisterForm(request.POST)

    if form.is_valid():
        # Before we save the form we must criptograph the user password.
        user = form.save(commit=False)
        user.set_password(user.password)
        user.save()

        msg = "Your user was created successfully, please log in."
        messages.success(request=request, message=msg)

        del request.session["register_form_data"]

        # Redirecting to authors login as the form is valid.
        return redirect(reverse("authors:login"))

        # You can edit data after validating your form as shown bellow.
        # data = form.save(commit=False)
        # data.another_field = "another value"

    return redirect("authors:register")


def login(request: HttpRequest) -> HttpResponse:
    template_name = "authors/pages/login.html"
    form = LoginForm()
    context = {
        "form": form,
        "form_action": reverse("authors:login_create"),
    }

    return render(request=request, template_name=template_name, context=context)


def login_create(request: HttpRequest) -> HttpResponseRedirect:
    if not request.POST:
        raise Http404

    form = LoginForm(request.POST)

    if form.is_valid():
        authenticated_user = authenticate(
            request=request,
            username=form.cleaned_data.get("username", ""),
            password=form.cleaned_data.get("password", ""),
        )

        if authenticated_user is not None:
            msg = "Success! You are now logged in."
            messages.success(request=request, message=msg)
            django_login(request=request, user=authenticated_user)
        else:
            msg = "Invalid credentials."
            messages.error(request=request, message=msg)

    else:
        msg = "Invalid username or password."
        messages.error(request=request, message=msg)

    return redirect(reverse("authors:dashboard"))


# This is a restricted view as you need to be logged in to logout.
@login_required(
    login_url="authors:login",
    # This is the location that you will be redirected after you login.
    # The next word redirects the user to the location that he tried to access
    # before, when it was not logged in.
    redirect_field_name="next",
)
def logout(request: HttpRequest) -> HttpResponseRedirect:
    if not request.POST:
        msg = "Invalid logout method"
        messages.error(request=request, message=msg)
        return redirect(reverse("authors:login"))

    if request.POST.get("username") != request.user.username:
        msg = "User trying to logout is not the current user logged in"
        messages.error(request=request, message=msg)
        return redirect(reverse("authors:login"))

    msg = "Successfully logged out"
    messages.success(request=request, message=msg)
    django_logout(request=request)
    return redirect(reverse("authors:login"))


@login_required(
    login_url="authors:login",
    redirect_field_name="next",
)
def dashboard(request: HttpRequest) -> HttpResponse:
    template_name = "authors/pages/dashboard.html"
    recipes = Recipe.objects.filter(is_published=False, author=request.user)

    context = {
        "recipes": recipes,
    }

    return render(request=request, template_name=template_name, context=context)


@login_required(
    login_url="authors:login",
    redirect_field_name="next",
)
def dashboard_recipe_create(request: HttpRequest) -> HttpResponse:
    template_name = "authors/pages/dashboard_recipe.html"
    title = "Create Recipe"

    form = AuthorRecipeForm(
        data=request.POST or None,
        files=request.FILES or None,
    )

    if form.is_valid():
        # Here we guarantee that the form is valid and we can try to save it.

        # We say try because there are some required fields that need to be
        # filled before saving, so we will do it in the following way
        recipe = form.save(commit=False)

        recipe.author = request.user
        recipe.preparation_steps_is_html = False
        recipe.is_published = False
        recipe.slug = slugify(recipe.title)

        recipe.save()  # Now we can safelly save the data on our database.

        msg = "Recipe saved successfully!"
        messages.success(request=request, message=msg)

        return redirect(reverse("authors:dashboard_recipe_edit", args=(recipe.id,)))

    context = {
        "form": form,
        "title": title,
        "form_action": reverse("authors:dashboard_recipe_create"),
    }

    return render(request=request, template_name=template_name, context=context)


@login_required(
    login_url="authors:login",
    redirect_field_name="next",
)
def dashboard_recipe_edit(request: HttpRequest, recipe_id: int) -> HttpResponse:
    template_name = "authors/pages/dashboard_recipe.html"
    title = "Edit Recipe"

    recipe = Recipe.objects.filter(
        is_published=False,
        author=request.user,
        pk=recipe_id,
    ).first()

    if not recipe:
        raise Http404

    form = AuthorRecipeForm(
        data=request.POST or None,
        files=request.FILES or None,
        instance=recipe,
    )

    if form.is_valid():
        # Here we guarantee that the form is valid and we can try to save it.

        # We say try because there are some required fields that need to be
        # filled before saving, so we will do it in the following way
        recipe = form.save(commit=False)

        recipe.author = request.user
        recipe.preparation_steps_is_html = False
        recipe.is_published = False

        recipe.save()  # Now we can safelly save the data on our database.

        msg = "Recipe saved successfully!"
        messages.success(request=request, message=msg)

        return redirect(reverse("authors:dashboard_recipe_edit", args=(recipe_id,)))

    context = {
        "form": form,
        "title": title,
    }

    return render(request=request, template_name=template_name, context=context)


@login_required(
    login_url="authors:login",
    redirect_field_name="next",
)
def dashboard_recipe_delete(request: HttpRequest) -> HttpResponse:
    if not request.POST:
        raise Http404

    recipe_id = request.POST.get("id")

    recipe = Recipe.objects.filter(
        is_published=False,
        author=request.user,
        pk=recipe_id,
    ).first()

    if not recipe:
        raise Http404

    recipe.delete()
    messages.success(request=request, message="Recipe deleted successfully!")

    return redirect(reverse("authors:dashboard"))
