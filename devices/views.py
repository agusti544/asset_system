from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.db.models import Q
from django.shortcuts import get_object_or_404
from .models import Device
from .forms import DeviceMasukForm
from masterdata.models import Lantai, Group
from django.template.loader import render_to_string


# ======================================================
# HOME (Public View)
# ======================================================
def home(request):
    search_query = request.GET.get('search', '')
    per_page = request.GET.get('per_page', '10')

    try:
        per_page = int(per_page)
    except:
        per_page = 10

    devices = Device.objects.all().order_by('-created_at')

    if search_query:
        devices = devices.filter(
            Q(nama_pengguna__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(hostname__icontains=search_query) |
            Q(mac_address__icontains=search_query) |
            Q(serial_number__icontains=search_query)
        )

    paginator = Paginator(devices, per_page)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'home.html', {
        'page_obj': page_obj,
        'search_query': search_query,
        'per_page': per_page
    })


# ======================================================
# DASHBOARD (Login Required)
# ======================================================
@login_required
def dashboard(request):

    search_query = request.GET.get('search', '')
    per_page = request.GET.get('per_page', '10')

    try:
        per_page = int(per_page)
    except:
        per_page = 10

    devices = Device.objects.all().order_by('-created_at')

    # 🔎 SEARCH MULTI FIELD
    if search_query:
        devices = devices.filter(
            Q(nama_pengguna__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(hostname__icontains=search_query) |
            Q(mac_address__icontains=search_query) |
            Q(serial_number__icontains=search_query)
        )

    paginator = Paginator(devices, per_page)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        # STATISTICS
        'total_device': Device.objects.count(),
        'pending': Device.objects.filter(status="Pending").count(),
        'proses': Device.objects.filter(status="Proses").count(),
        'selesai': Device.objects.filter(status="Selesai").count(),
        'diambil': Device.objects.filter(status="Telah Diambil").count(),

        # TABLE DATA
        'page_obj': page_obj,
        'search_query': search_query,
        'per_page': per_page,
    }

    return render(request, 'dashboard.html', context)

@login_required
def device_view(request, pk):
    device = get_object_or_404(Device, pk=pk)

    full_name = f"{request.user.first_name} {request.user.last_name}".strip()

    # Default kosong
    foto_pengantar = ""
    ttd_pengantar = ""
    foto_pengambil = ""
    ttd_pengambil = ""

    # =============================
    # CEK STATUS UNTUK AMBIL FILE
    # =============================
    if device.status == "Telah Diambil":
        # Folder Keluar
        if device.foto_id_user:
            foto_pengambil = device.foto_id_user.url

        if device.ttd_pengantar:
            ttd_pengambil = f"/media/{device.ttd_pengantar}"

    else:
        # Folder Masuk
        if device.foto_id_user:
            foto_pengantar = device.foto_id_user.url

        if device.ttd_pengantar:
            ttd_pengantar = f"/media/{device.ttd_pengantar}"

    return JsonResponse({

        # ======================
        # DATA PENGGUNA
        # ======================
        "nama_pengguna": device.nama_pengguna,
        "email": device.email,
        "nip": device.nip,

        # ======================
        # DATA DEVICE
        # ======================
        "nama_device": device.nama_device,
        "merek_device": device.merek_device,
        "type_device": device.type_device,
        "serial_number": device.serial_number,
        "mac_address": device.mac_address,
        "hostname": device.hostname,

        "lokasi": device.lokasi.nama_lokasi if device.lokasi else "",
        "lantai": device.lantai.nama_lantai if device.lantai else "",
        "group": device.group.nama_group if device.group else "",

        "status": device.status,
        "keterangan_status": device.keterangan_status,

        # ======================
        # DATA PENGANTAR
        # ======================
        "nama_pengantar": device.nama_pengantar,
        "no_hp_pengantar": device.no_hp_pengantar,
        "foto_id_pengantar": foto_pengantar,
        "ttd_pengantar": ttd_pengantar,
        "nama_penerima": full_name,

        # ======================
        # DATA PENGAMBILAN
        # ======================
        "nama_pengambil": device.nama_pengambil,
        "no_hp_pengambil": device.no_hp_pengantar,
        "foto_id_pengambil": foto_pengambil,
        "ttd_pengambil": ttd_pengambil,
        "nama_penyerah": full_name,
    })





@login_required
def edit_status(request, pk):
    device = Device.objects.get(pk=pk)

    if request.method == "POST":

        if device.status == "Pending":
            device.status = "Proses"
            device.keterangan_status = "Sedang dikerjakan"

        elif device.status == "Proses":
            device.status = "Selesai"
            device.keterangan_status = "Sudah bisa diambil"

        elif device.status == "Selesai":
            device.status = "Telah Diambil"
            device.keterangan_status = "Sudah diambil"
            device.nama_penyerah = request.user.username

        device.save()

        messages.success(request, "Status berhasil diperbarui.")
        return redirect('dashboard')

    return render(request, 'edit_status.html', {
        'device': device
    })


@login_required
def device_edit(request, pk):
    device = get_object_or_404(Device, pk=pk)

    # 🔒 BLOCK JIKA SUDAH TELAH DIAMBIL
    if device.status == "Telah Diambil":
        return JsonResponse({
            "error": "Device sudah diambil dan tidak bisa diedit lagi."
        })

    if request.method == "POST":

        if device.status == "Pending":
            device.status = "Proses"
            device.keterangan_status = "Sedang Dikerjakan"

        elif device.status == "Proses":
            device.status = "Selesai"
            device.keterangan_status = "Sudah Bisa Diambil"

        elif device.status == "Selesai":
            device.status = "Telah Diambil"
            device.keterangan_status = "Sudah Diambil"

            device.nama_pengambil = request.POST.get("nama_pengambil")
            device.no_hp_pengantar = request.POST.get("no_hp_pengambil")

            device.nama_penyerah = f"{request.user.first_name} {request.user.last_name}".strip()

            if request.FILES.get("foto_id_pengambil"):
                device.foto_id_user = request.FILES.get("foto_id_pengambil")

            if request.POST.get("ttd_pengambil"):
                device.ttd_pengantar = request.POST.get("ttd_pengambil")


        device.save()

        return JsonResponse({"success": True})

    html = render_to_string(
        "device_edit.html",
        {"device": device},
        request=request
    )

    return JsonResponse({"html": html})


# ======================================================
# ADD DEVICE (Perangkat Masuk)
# ======================================================
@login_required
def add_device(request):

    if request.method == 'POST':
        form = DeviceMasukForm(request.POST, request.FILES)

        if form.is_valid():
            device = form.save(commit=False)

            # AUTO SYSTEM FIELD
            device.created_by = request.user
            device.status = "Pending"
            device.keterangan_status = "Menunggu Antrian"

            device.save()

            messages.success(request, "✅ Data berhasil disimpan!")
            return redirect('dashboard')

        else:
            messages.error(request, "❌ Gagal menyimpan data. Periksa kembali inputan.")

    else:
        form = DeviceMasukForm()

    return render(request, 'add_device.html', {'form': form})


# ======================================================
# AJAX LOAD LANTAI
# ======================================================
def load_lantai(request):
    lokasi_id = request.GET.get('lokasi')
    lantai = Lantai.objects.filter(
        lokasi_id=lokasi_id
    ).order_by('nomor_urut').values('id', 'nama_lantai')

    return JsonResponse(list(lantai), safe=False)


# ======================================================
# AJAX LOAD GROUP
# ======================================================
def load_group(request):
    lantai_id = request.GET.get('lantai')
    group = Group.objects.filter(
        lantai_id=lantai_id
    ).values('id', 'nama_group')

    return JsonResponse(list(group), safe=False)
