
# ============== views.py ==============
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.http import HttpResponse
from .models import Donor, CampOrganization
from .forms import DonorForm, CampOrgForm
import csv
from io import BytesIO
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

def home(request):
    return render(request, 'camp/home.html')

def services(request):
    return render(request, 'camp/services.html')

def register_donor(request):
    if request.method == 'POST':
        form = DonorForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Registration successful! Thank you for registering as a donor.')
            return redirect('home')
    else:
        form = DonorForm()
    return render(request, 'camp/register.html', {'form': form})

def camp_organization(request):
    if request.method == 'POST':
        form = CampOrgForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Camp request submitted successfully! We will contact you soon.')
            return redirect('home')
    else:
        form = CampOrgForm()
    return render(request, 'camp/camp_org.html', {'form': form})

def admin_login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_staff:
            login(request, user)
            return redirect('admin_dashboard')
        else:
            messages.error(request, 'Invalid credentials or not authorized')
    return render(request, 'camp/admin_login.html')

@login_required
def admin_dashboard(request):
    donors = Donor.objects.all()
    camps = CampOrganization.objects.all()
    
    # Handle donor edit
    if request.method == 'POST' and 'edit_donor' in request.POST:
        donor_id = request.POST.get('donor_id')
        donor = get_object_or_404(Donor, id=donor_id)
        form = DonorForm(request.POST, instance=donor)
        if form.is_valid():
            form.save()
            messages.success(request, 'Donor information updated successfully!')
            return redirect('admin_dashboard')
    
    # Handle donor delete
    if request.method == 'POST' and 'delete_donor' in request.POST:
        donor_id = request.POST.get('donor_id')
        donor = get_object_or_404(Donor, id=donor_id)
        donor.delete()
        messages.success(request, 'Donor deleted successfully!')
        return redirect('admin_dashboard')
    














     
    # Handle camp accept
    if request.method == 'POST' and 'accept_camp' in request.POST:
        camp_id = request.POST.get('camp_id')
        camp = get_object_or_404(CampOrganization, id=camp_id)
        # Try common approval fields; adjust to your model if different
        if hasattr(camp, 'is_approved'):
            setattr(camp, 'is_approved', True)
            camp.save()
            messages.success(request, 'Camp request accepted.')
        elif hasattr(camp, 'approved'):
            setattr(camp, 'approved', True)
            camp.save()
            messages.success(request, 'Camp request accepted.')
        elif hasattr(camp, 'accepted'):
            setattr(camp, 'accepted', True)
            camp.save()
            messages.success(request, 'Camp request accepted.')
        elif hasattr(camp, 'status'):
            setattr(camp, 'status', 'Accepted')
            camp.save()
            messages.success(request, 'Camp request accepted.')
        else:
            messages.error(request, 'No approval field found on CampOrganization model. Add a boolean (e.g., "is_approved") or a status field.')
        return redirect('admin_dashboard')
    
    # Handle camp delete
    if request.method == 'POST' and 'delete_camp' in request.POST:
        camp_id = request.POST.get('camp_id')
        camp = get_object_or_404(CampOrganization, id=camp_id)
        camp.delete()
        messages.success(request, 'Camp request deleted successfully!')
        return redirect('admin_dashboard')
    






    
    
    context = {
        'donors': donors,
        'camps': camps,
        'total_donors': donors.count(),
        'total_camps': camps.count(),
    }
    return render(request, 'camp/admin_dashboard.html', context)

@login_required
def download_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="donors_list.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Name', 'Email', 'Phone', 'Blood Group', 'Age', 'City', 'State', 'Registered Date'])
    
    donors = Donor.objects.all()
    for donor in donors:
        writer.writerow([
            donor.full_name, donor.email, donor.phone, donor.blood_group,
            donor.age, donor.city, donor.state, donor.registered_date.strftime('%Y-%m-%d')
        ])
    
    return response

@login_required
def download_excel(request):
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill
        
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Donors List"
        
        # Header
        headers = ['Name', 'Email', 'Phone', 'Blood Group', 'Age', 'City', 'State', 'Registered Date']
        ws.append(headers)
        
        # Style header
        for cell in ws[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="CC0000", end_color="CC0000", fill_type="solid")
        
        # Data
        donors = Donor.objects.all()
        for donor in donors:
            ws.append([
                donor.full_name, donor.email, donor.phone, donor.blood_group,
                donor.age, donor.city, donor.state, donor.registered_date.strftime('%Y-%m-%d')
            ])
        
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename="donors_list.xlsx"'
        wb.save(response)
        return response
    except ImportError:
        messages.error(request, 'Excel export requires openpyxl. Install it with: pip install openpyxl')
        return redirect('admin_dashboard')

@login_required
def download_pdf(request):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    
    styles = getSampleStyleSheet()
    title = Paragraph("<b>Blood Donors List</b>", styles['Title'])
    elements.append(title)
    
    # Table data
    data = [['Name', 'Email', 'Phone', 'Blood Group', 'Age', 'City']]
    donors = Donor.objects.all()
    for donor in donors:
        data.append([
            donor.full_name[:20], donor.email[:25], donor.phone,
            donor.blood_group, str(donor.age), donor.city[:15]
        ])
    
    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.red),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    elements.append(table)
    doc.build(elements)
    
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="donors_list.pdf"'
    return response

