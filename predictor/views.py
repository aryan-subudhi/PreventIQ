import json

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.http import HttpResponse
from django.db.models import Avg

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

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
    return render(request, 'history.html', {'records': records})


@login_required
def delete_record(request, pk):
    record = get_object_or_404(HealthRecord, id=pk, user=request.user)
    record.delete()
    return redirect('history')


@login_required
def download_pdf(request, pk):
    record = get_object_or_404(HealthRecord, id=pk, user=request.user)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="PreventIQ_Report.pdf"'

    p = canvas.Canvas(response, pagesize=A4)
    p.drawString(100, 800, "PreventIQ Report")
    p.drawString(100, 770, f"Name: {record.name}")
    p.drawString(100, 740, f"BMI: {record.bmi}")
    p.drawString(100, 710, f"Diabetes Risk: {record.diabetes}%")
    p.save()
    return response


def is_admin(user):
    return user.is_staff or user.is_superuser


@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    total_users = User.objects.count()
    total_assessments = HealthRecord.objects.count()
    avg_bmi = HealthRecord.objects.aggregate(Avg('bmi'))['bmi__avg'] or 0
    high_risk = HealthRecord.objects.filter(diabetes__gte=60).count()

    low = HealthRecord.objects.filter(diabetes__lt=40).count()
    medium = HealthRecord.objects.filter(diabetes__gte=40, diabetes__lt=60).count()
    high = HealthRecord.objects.filter(diabetes__gte=60).count()

    avg_diabetes = HealthRecord.objects.aggregate(Avg('diabetes'))['diabetes__avg'] or 0
    avg_bp = HealthRecord.objects.aggregate(Avg('bp'))['bp__avg'] or 0
    avg_obesity = HealthRecord.objects.aggregate(Avg('obesity'))['obesity__avg'] or 0

    context = {
        'total_users': total_users,
        'total_assessments': total_assessments,
        'avg_bmi': round(avg_bmi, 2),
        'high_risk': high_risk,

        'risk_data': json.dumps([low, medium, high]),
        'avg_risk_data': json.dumps([
            round(avg_diabetes, 1),
            round(avg_bp, 1),
            round(avg_obesity, 1)
        ]),
    }

    return render(request, 'admin_dashboard.html', context)


def logout_view(request):
    logout(request)
    return redirect('login')