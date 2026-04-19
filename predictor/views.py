from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required

from .forms import HealthForm, RegisterForm
from .logic import predict_risk
from .models import HealthRecord


def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'register.html', {'form': form})


@login_required
def home(request):
    if request.method == "POST":
        form = HealthForm(request.POST)

        if form.is_valid():
            record = form.save(commit=False)
            record.user = request.user

            result = predict_risk(record)

            record.bmi = result["bmi"]
            record.diabetes = result["diabetes"]
            record.bp = result["bp"]
            record.obesity = result["obesity"]

            record.save()

            return render(request, "result.html", {
                "user": record,
                "result": result
            })

    else:
        form = HealthForm()

    return render(request, "home.html", {"form": form})


@login_required
def history_view(request):
    records = HealthRecord.objects.filter(user=request.user).order_by('-created_at')

    return render(request, 'history.html', {
        'records': records
    })


def logout_view(request):
    logout(request)
    return redirect('login')