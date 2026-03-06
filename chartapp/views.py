from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import UserProfile, Chart

# --- PUBLIC PAGES ---

def landing_page(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'landing.html')


# --- AUTHENTICATION ---

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    if request.method == 'POST':
        # Manually pulling data from the HTML form (no forms.py)
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        watermark_name = request.POST.get('watermark_name', '') # Optional

        # Basic Validation
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username is already taken.')
        elif password != confirm_password:
            messages.error(request, 'Passwords do not match.')
        else:
            # Create the User
            user = User.objects.create_user(username=username, email=email, password=password)
            # Create the linked Profile
            UserProfile.objects.create(user=user, watermark_name=watermark_name)
            
            # Log them in immediately
            login(request, user)
            return redirect('dashboard')

    return render(request, 'signup.html')

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'login.html')

def logout_user(request):
    logout(request)
    return redirect('landing_page')


# --- LOGGED IN USER PAGES ---

@login_required(login_url='login')
def dashboard(request):
    # Fetch only the charts belonging to the logged-in user
    user_charts = Chart.objects.filter(user=request.user).order_by('-updated_at')
    
    # Safely get or create user profile just in case it's missing
    profile, created = UserProfile.objects.get_or_create(user=request.user)

    context = {
        'charts': user_charts,
        'profile': profile
    }
    return render(request, 'dashboard.html', context)

@login_required(login_url='login')
def editor(request, chart_id=None):
    chart = None
    profile = UserProfile.objects.get(user=request.user)
    
    # If a chart_id is provided, we are editing an existing chart
    if chart_id:
        chart = get_object_or_404(Chart, id=chart_id, user=request.user)
        
    if request.method == 'POST':
        title = request.POST.get('title', 'Untitled Chart')
        algorithm_text = request.POST.get('algorithm_text', '')
        node_color = request.POST.get('node_color', '#c8e6c9')

        if chart:
            # Update existing
            chart.title = title
            chart.algorithm_text = algorithm_text
            chart.node_color = node_color
            chart.save()
            messages.success(request, 'Chart updated successfully!')
        else:
            # Create new
            chart = Chart.objects.create(
                user=request.user,
                title=title,
                algorithm_text=algorithm_text,
                node_color=node_color
            )
            messages.success(request, 'New chart saved successfully!')
            return redirect('editor', chart_id=chart.id)

    context = {
        'chart': chart,
        'profile': profile
    }
    return render(request, 'editor.html', context)

@login_required(login_url='login')
def delete_chart(request, chart_id):
    chart = get_object_or_404(Chart, id=chart_id, user=request.user)
    chart.delete()
    messages.success(request, 'Chart deleted.')
    return redirect('dashboard')