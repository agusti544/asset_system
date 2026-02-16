from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout


@login_required
@require_POST
def add_user_ajax(request):

    if not request.user.is_superuser:
        return JsonResponse({'error': 'Unauthorized'}, status=403)

    username = request.POST.get('username')
    password = request.POST.get('password')
    email = request.POST.get('email')
    first_name = request.POST.get('first_name')
    last_name = request.POST.get('last_name')

    if User.objects.filter(username=username).exists():
        return JsonResponse({'error': 'Username already exists'})

    User.objects.create_user(
        username=username,
        password=password,
        email=email,
        first_name=first_name,
        last_name=last_name
    )

    return JsonResponse({'success': True})


def login_view(request):

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('dashboard')   # lebih bagus ke dashboard

    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('home')
