from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme


def signup_view(request):
    next_url = request.POST.get(
        "next",
        request.GET.get("next", ""),
    )

    # Validate the redirect destination
    if not url_has_allowed_host_and_scheme(
        url=next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        next_url = ""

    if request.method == "POST":
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()

            # Automatically log in after signup
            login(request, user)

            # Return to invitation or default to index
            return redirect(next_url or "index")

    else:
        form = UserCreationForm()

    return render(
        request,
        "registration/signup.html",
        {
            "form": form,
            "next": next_url,
        },
    )
