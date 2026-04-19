import json
from io import BytesIO

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.http import HttpResponse
from django.db.models import Avg

from reportlab.pdfgen import canvas
from openpyxl import Workbook
from openpyxl.styles import Font

from .forms import HealthForm, RegisterForm
from .logic import predict_risk
from .models import HealthRecord


def is_admin(user):
    return user.is_staff or user.is_superuser


def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            if is_admin(user):
                return redirect("admin_dashboard")
            return redirect("user_dashboard")
    else:
        form = RegisterForm()
    return render(request, "register.html", {"form": form})


@login_required
def home(request):
    if is_admin(request.user):
        return redirect("admin_dashboard")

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
                "record": record,
                "result": result
            })

    else:
        form = HealthForm()

    return render(request, "home.html", {"form": form})


@login_required
def user_dashboard(request):
    if is_admin(request.user):
        return redirect("admin_dashboard")

    records = HealthRecord.objects.filter(user=request.user).order_by("-created_at")

    total_assessments = records.count()
    latest = records.first()

    latest_bmi = latest.bmi if latest else 0

    avg_diabetes = records.aggregate(avg=Avg("diabetes"))["avg"] or 0
    avg_bp = records.aggregate(avg=Avg("bp"))["avg"] or 0
    avg_obesity = records.aggregate(avg=Avg("obesity"))["avg"] or 0

    avg_risk = round((avg_diabetes + avg_bp + avg_obesity) / 3, 1)

    high_risk = "Yes" if records.filter(diabetes__gte=60).exists() else "No"

    trend_labels = []
    diabetes_values = []
    bp_values = []
    obesity_values = []

    trend_records = records.order_by("created_at")[:7]

    for r in trend_records:
        trend_labels.append(r.created_at.strftime("%d %b"))
        diabetes_values.append(float(r.diabetes))
        bp_values.append(float(r.bp))
        obesity_values.append(float(r.obesity))

    context = {
        "total_assessments": total_assessments,
        "latest_bmi": latest_bmi,
        "avg_risk": avg_risk,
        "high_risk": high_risk,
        "recent_records": records[:5],

        "trend_labels": json.dumps(trend_labels),
        "diabetes_values": json.dumps(diabetes_values),
        "bp_values": json.dumps(bp_values),
        "obesity_values": json.dumps(obesity_values),
    }

    return render(request, "user_dashboard.html", context)


@login_required
def history_view(request):
    records = HealthRecord.objects.filter(user=request.user)

    search = request.GET.get("search", "")
    risk = request.GET.get("risk", "")

    if search:
        records = records.filter(name__icontains=search)

    if risk == "high":
        records = records.filter(diabetes__gte=60)
    elif risk == "medium":
        records = records.filter(diabetes__gte=40, diabetes__lt=60)
    elif risk == "low":
        records = records.filter(diabetes__lt=40)

    records = records.order_by("-created_at")

    return render(request, "history.html", {
        "records": records,
        "search": search,
        "risk": risk,
    })


@login_required
def export_excel(request):
    records = HealthRecord.objects.filter(user=request.user).order_by("-created_at")

    wb = Workbook()
    ws = wb.active
    ws.title = "PreventIQ History"

    headers = ["Date", "Name", "Age", "Weight", "Height", "BMI", "Diabetes", "BP", "Obesity"]
    ws.append(headers)

    for cell in ws[1]:
        cell.font = Font(bold=True)

    for r in records:
        ws.append([
            r.created_at.strftime("%d-%m-%Y %H:%M"),
            r.name, r.age, r.weight, r.height,
            r.bmi, r.diabetes, r.bp, r.obesity
        ])

    for column in ws.columns:
        max_len = max(len(str(cell.value)) if cell.value else 0 for cell in column)
        ws.column_dimensions[column[0].column_letter].width = max_len + 2

    output = BytesIO()
    wb.save(output)
    output.seek(0)

    response = HttpResponse(
        output.read(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="preventiq_history.xlsx"'
    return response


@login_required
def detail_record(request, pk):
    if is_admin(request.user):
        record = get_object_or_404(HealthRecord, id=pk)
    else:
        record = get_object_or_404(HealthRecord, id=pk, user=request.user)
    return render(request, "detail_record.html", {"record": record})


@login_required
def edit_record(request, pk):
    if is_admin(request.user):
        record = get_object_or_404(HealthRecord, id=pk)
    else:
        record = get_object_or_404(HealthRecord, id=pk, user=request.user)

    if request.method == "POST":
        form = HealthForm(request.POST, instance=record)
        if form.is_valid():
            updated = form.save(commit=False)

            result = predict_risk(updated)
            updated.bmi = result["bmi"]
            updated.diabetes = result["diabetes"]
            updated.bp = result["bp"]
            updated.obesity = result["obesity"]
            updated.save()

            if is_admin(request.user):
                return redirect("admin_records")
            return redirect("history")
    else:
        form = HealthForm(instance=record)

    return render(request, "edit_record.html", {"form": form})


@login_required
def delete_record(request, pk):
    if is_admin(request.user):
        record = get_object_or_404(HealthRecord, id=pk)
        record.delete()
        return redirect("admin_records")

    record = get_object_or_404(HealthRecord, id=pk, user=request.user)
    record.delete()
    return redirect("history")


@login_required
def download_pdf(request, pk):
    if is_admin(request.user):
        record = get_object_or_404(HealthRecord, id=pk)
    else:
        record = get_object_or_404(HealthRecord, id=pk, user=request.user)

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="report.pdf"'

    p = canvas.Canvas(response)
    p.drawString(100, 800, "PreventIQ Report")
    p.drawString(100, 770, f"Name: {record.name}")
    p.drawString(100, 740, f"BMI: {record.bmi}")
    p.drawString(100, 710, f"Diabetes: {record.diabetes}%")
    p.drawString(100, 680, f"BP: {record.bp}%")
    p.drawString(100, 650, f"Obesity: {record.obesity}%")
    p.save()

    return response


@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    records = HealthRecord.objects.filter(
        user__is_staff=False,
        user__is_superuser=False
    )

    total_users = User.objects.filter(
        is_staff=False,
        is_superuser=False
    ).count()

    total_assessments = records.count()
    avg_bmi = records.aggregate(avg=Avg("bmi"))["avg"] or 0
    high_risk = records.filter(diabetes__gte=60).values("user").distinct().count()

    low = records.filter(diabetes__lt=40).count()
    medium = records.filter(diabetes__gte=40, diabetes__lt=60).count()
    high = records.filter(diabetes__gte=60).count()

    avg_diabetes = records.aggregate(avg=Avg("diabetes"))["avg"] or 0
    avg_bp = records.aggregate(avg=Avg("bp"))["avg"] or 0
    avg_obesity = records.aggregate(avg=Avg("obesity"))["avg"] or 0

    context = {
        "total_users": total_users,
        "total_assessments": total_assessments,
        "avg_bmi": round(avg_bmi, 2),
        "high_risk": high_risk,
        "risk_data": json.dumps([low, medium, high]),
        "avg_risk_data": json.dumps([
            round(avg_diabetes, 1),
            round(avg_bp, 1),
            round(avg_obesity, 1),
        ]),
    }

    return render(request, "admin_dashboard.html", context)


@login_required
@user_passes_test(is_admin)
def admin_records(request):
    records = HealthRecord.objects.select_related("user").order_by("-created_at")

    search = request.GET.get("search", "")
    if search:
        records = records.filter(name__icontains=search)

    return render(request, "admin_records.html", {
        "records": records,
        "search": search,
    })


def logout_view(request):
    logout(request)
    return redirect("login")