import csv
import io
import re
import subprocess

from django.contrib.auth import authenticate, login, logout as auth_logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.db.models import Q
from django.http import FileResponse, HttpResponse, JsonResponse
from django.shortcuts import redirect, render

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet   # ✅ fixed typo here
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from django.utils import timezone
from scanner.forms import FeedbackForm
from scanner.models import Feedback, UserSession


def display_images(request):
    """Renders the image display page."""
    return render(request, 'arju.html')


# ✅ Helper function to check if user is admin
def is_admin(user):
    return user.is_staff or user.is_superuser


# ✅ Admin dashboard with PDF and search features
@login_required(login_url='admin_login')
@user_passes_test(is_admin, login_url='admin_login')
def admin_dashboard(request):
    sessions = UserSession.objects.select_related('user').order_by('-login_time')
    feedback_list = Feedback.objects.select_related('user').order_by('-submitted_at')

    if request.method == 'POST':
        # Handle search form
        if 'search' in request.POST:
            query = request.POST.get('search_query', '').strip()
            start_datetime = request.POST.get('start_datetime', '').strip()
            end_datetime = request.POST.get('end_datetime', '').strip()

            if query:
                if query.isdigit():
                    sessions = sessions.filter(
                        Q(user__username__icontains=query) |
                        Q(user__id=query)
                    )
                else:
                    sessions = sessions.filter(
                        Q(user__username__icontains=query)
                    )

            if start_datetime:
                sessions = sessions.filter(login_time__gte=start_datetime)
            if end_datetime:
                sessions = sessions.filter(login_time__lte=end_datetime)

        # Handle PDF download
        elif 'download_pdf' in request.POST:
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4)
            elements = []

            styles = getSampleStyleSheet()
            elements.append(Paragraph("User Report", styles['Title']))
            elements.append(Spacer(1, 20))

            # Table headers
            data = [['Session ID', 'Username', 'Wi-Fi Strength', 'Login Time', 'Logout Time', 'Status']]

            # Add user data rows
            for session in sessions:
                data.append([
                    str(session.id),
                    session.user.username,
                    session.wifi_strength or 'Unknown',
                    session.login_time.strftime("%Y-%m-%d %H:%M"),
                    session.logout_time.strftime("%Y-%m-%d %H:%M") if session.logout_time else 'Active',
                    'Active' if session.user.is_active else 'Inactive',
                ])

            # Create table with style
            table = Table(data, repeatRows=1)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ]))

            elements.append(table)
            doc.build(elements)

            buffer.seek(0)
            return FileResponse(buffer, as_attachment=True, filename='users_report.pdf')

    today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_sessions = UserSession.objects.filter(login_time__gte=today_start)
    today_active_count = today_sessions.filter(logout_time__isnull=True).count()
    today_ended_count = today_sessions.filter(logout_time__isnull=False).count()

    context = {
        'sessions': sessions,
        'feedback_list': feedback_list,
        'today_active_count': today_active_count,
        'today_ended_count': today_ended_count,
    }
    return render(request, 'scanner/admin_dashboard.html', context)


# ✅ Download users list as CSV
@login_required(login_url='admin_login')
@user_passes_test(is_admin, login_url='admin_login')
def download_users(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="users.csv"'

    writer = csv.writer(response)
    writer.writerow(['Username', 'Email', 'Last Login', 'Status'])

    for user in User.objects.all():
        writer.writerow([
            user.username,
            user.email,
            user.last_login,
            'Active' if user.is_active else 'Inactive'
        ])

    return response


# ✅ User registration
def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            return render(request, 'scanner/register.html', {'error': 'Passwords do not match.'})

        if User.objects.filter(username=username).exists():
            return render(request, 'scanner/register.html', {'error': 'Username already exists.'})

        user = User.objects.create_user(username=username, password=password)
        login(request, user)
        return redirect('dashboard')

    return render(request, 'scanner/register.html')


def get_current_wifi_strength():
    try:
        cmd = ['netsh', 'wlan', 'show', 'interfaces']
        result = subprocess.run(cmd, capture_output=True, text=True)
        signal_match = re.search(r'Signal\s+:\s+(\d+)%', result.stdout)
        if signal_match:
            return f"{signal_match.group(1)}%"
    except Exception:
        pass
    return "Unknown"

# ✅ User login
def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            
            # Create UserSession
            strength = get_current_wifi_strength()
            session = UserSession.objects.create(user=user, wifi_strength=strength)
            request.session['user_session_id'] = session.id
            
            return redirect('dashboard')
        else:
            return render(request, 'scanner/login.html', {'error': 'Invalid username or password.'})
    return render(request, 'scanner/login.html')


# ✅ User dashboard with feedback form
@login_required
def dashboard(request):
    form = FeedbackForm()
    submitted = False

    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.user = request.user
            feedback.save()
            submitted = True
            form = FeedbackForm()  # reset form after submission

    return render(request, 'scanner/dashboard.html', {
        'form': form,
        'submitted': submitted
    })


# ✅ Admin login
def admin_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user and is_admin(user):
            login(request, user)
            
            # Create UserSession for Admin too
            strength = get_current_wifi_strength()
            session = UserSession.objects.create(user=user, wifi_strength=strength)
            request.session['user_session_id'] = session.id

            return redirect('admin_dashboard')
        else:
            return render(request, 'scanner/admin_login.html', {'error': 'Invalid credentials or not an admin.'})
    return render(request, 'scanner/admin_login.html')


# ✅ Admin logout view
@login_required(login_url='admin_login')
@user_passes_test(is_admin, login_url='admin_login')
def admin_logout(request):
    session_id = request.session.get('user_session_id')
    if session_id:
        UserSession.objects.filter(id=session_id).update(logout_time=timezone.now())
    
    auth_logout(request)
    return redirect('admin_login')


# ✅ Logout view
@login_required
def logout_view(request):
    session_id = request.session.get('user_session_id')
    if session_id:
        UserSession.objects.filter(id=session_id).update(logout_time=timezone.now())
    
    auth_logout(request)
    return redirect('login')


# ✅ Wi-Fi network API
@login_required
def wifi_networks_api(request):
    networks = get_wifi_networks()
    return JsonResponse({'networks': networks})


# ✅ Function to get Wi-Fi networks (Windows)
def get_wifi_networks():
    # Get all saved profiles first
    profiles_cmd = ['netsh', 'wlan', 'show', 'profiles']
    profiles_res = subprocess.run(profiles_cmd, capture_output=True, text=True)
    saved_profiles = [p.strip() for p in re.findall(r'All User Profile\s*:\s*(.*)', profiles_res.stdout)]

    cmd = ['netsh', 'wlan', 'show', 'networks', 'mode=bssid']
    result = subprocess.run(cmd, capture_output=True, text=True)
    # Prefix with newline so we can split on exactly "\nSSID "
    output = "\n" + result.stdout

    networks = []
    blocks = output.split("\nSSID ")

    for block in blocks[1:]:
        lines = block.strip().splitlines()
        ssid_line = next((line for line in lines if " : " in line), None)
        ssid = ssid_line.split(" : ")[1].strip() if ssid_line else "Hidden"

        signal_match = re.search(r'Signal\s+:\s+(\d+)%', block)
        signal = signal_match.group(1) if signal_match else "0"

        security_match = re.search(r'Authentication\s+:\s+(.+)', block)
        security = security_match.group(1).strip() if security_match else "Unknown"

        password = None
        strength = "Unknown"

        # Check password if the network has a saved profile
        if ssid in saved_profiles:
            profile_cmd = ['netsh', 'wlan', 'show', 'profile', 'name=' + ssid, 'key=clear']
            profile_res = subprocess.run(profile_cmd, capture_output=True, text=True)
            key_match = re.search(r'Key Content\s*:\s*(.*)', profile_res.stdout)
            if key_match:
                password = key_match.group(1).strip()

            if password:
                has_special = any(not c.isalnum() for c in password)
                has_digit = any(c.isdigit() for c in password)
                has_alpha = any(c.isalpha() for c in password)
                
                # Strong: >=8 chars, contains letters, numbers, and special chars
                if len(password) >= 8 and has_special and has_digit and has_alpha:
                    strength = "Strong"
                else:
                    strength = "Weak"

        networks.append({
            'ssid': ssid,
            'signal': signal,
            'security': security,
            'password_strength': strength
        })

    return networks  # ✅ fixed syntax
