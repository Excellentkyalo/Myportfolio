# ========================================
# COMPLETE IMPORTS FOR VIEWS.PY
# ========================================
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta
from django.db.models import Count, Sum, Q  # ✅ CRITICAL: Required for statistics
import json

# ✅ Import ALL models used in the dashboard
from .models import (
    Profile, 
    Project, 
    ContactMessage, 
    Payment, 
    SiteAnalytics, 
    Testimonial, 
    Skill, 
    BlogPost,
    Service
)

# ========================================
# PUBLIC VIEWS
# ========================================

def home(request):
    """Public homepage"""
    profile = Profile.objects.filter(is_active=True).first()
    projects = Project.objects.filter(is_featured=True, status='completed')[:6]
    skills = Skill.objects.filter(is_featured=True)[:8]
    services = Service.objects.filter(is_active=True)[:3]
    testimonials = Testimonial.objects.filter(is_featured=True)[:3]
    blog_posts = BlogPost.objects.filter(is_published=True)[:3]
    
    # Track page view analytics
    today = timezone.now().date()
    analytics, created = SiteAnalytics.objects.get_or_create(date=today)
    analytics.page_views += 1
    analytics.save()
    
    context = {
        'profile': profile,
        'projects': projects,
        'skills': skills,
        'services': services,
        'testimonials': testimonials,
        'blog_posts': blog_posts,
        'my_name': profile.full_name if profile else 'Excellent Munene Kyalo'
    }
    return render(request, 'index.html', context)

@login_required
def download_cv(request):
    """Download CV with tracking"""
    profile = Profile.objects.filter(is_active=True).first()
    if profile and profile.cv_file:
        today = timezone.now().date()
        analytics, created = SiteAnalytics.objects.get_or_create(date=today)
        analytics.cv_downloads += 1
        analytics.save()
        
        response = HttpResponse(profile.cv_file.read(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{profile.full_name}_CV.pdf"'
        return response
    return redirect('home')

def contact_submit(request):
    """Handle contact form submission via AJAX"""
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone', '')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        ContactMessage.objects.create(
            name=name, email=email, phone=phone, subject=subject, message=message
        )
        
        today = timezone.now().date()
        analytics, created = SiteAnalytics.objects.get_or_create(date=today)
        analytics.contact_form_submissions += 1
        analytics.save()
        
        return JsonResponse({'status': 'success', 'message': 'Message sent successfully!'})
    return JsonResponse({'status': 'error'}, status=400)

# ========================================
# API ENDPOINTS
# ========================================

@staff_member_required
def update_analytics(request):
    """Manual analytics update endpoint (AJAX)"""
    if request.method == 'POST':
        metric = request.POST.get('metric')
        value = request.POST.get('value', 1)
        today = timezone.now().date()
        analytics, created = SiteAnalytics.objects.get_or_create(date=today)
        
        if metric == 'project_views':
            analytics.project_views += int(value)
        elif metric == 'cv_downloads':
            analytics.cv_downloads += int(value)
        elif metric == 'contact_submissions':
            analytics.contact_form_submissions += int(value)
        
        analytics.save()
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'}, status=400)

def initiate_mpesa_payment(request):
    """Initiate M-Pesa payment via AJAX"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            phone = data.get('phone')
            amount = data.get('amount')
            service_id = data.get('service_id')
            client_name = data.get('client_name')
            client_email = data.get('client_email')
            
            service = Service.objects.get(id=service_id) if service_id else None
            
            payment = Payment.objects.create(
                service=service, client_name=client_name, client_email=client_email,
                client_phone=phone, amount=amount, status='pending'
            )
            
            return JsonResponse({
                'status': 'success',
                'message': f'STK Push sent to {phone}. Please enter your PIN.',
                'payment_id': payment.id
            })
        except Service.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Service not found'}, status=404)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
    
    return JsonResponse({'error': 'Invalid request'}, status=400)

# ========================================
# ADMIN DASHBOARD VIEW ⭐
# ========================================

@staff_member_required
def admin_dashboard(request):
    """
    Custom Admin Dashboard with Analytics
    Only accessible to staff/admin users
    URL: /admin/dashboard/
    """
    # === STATISTICS ===
    total_projects = Project.objects.count()
    completed_projects = Project.objects.filter(status='completed').count()
    ongoing_projects = Project.objects.filter(status='ongoing').count()
    
    total_messages = ContactMessage.objects.count()
    unread_messages = ContactMessage.objects.filter(is_read=False).count()
    replied_messages = ContactMessage.objects.filter(is_replied=True).count()
    
    total_payments = Payment.objects.count()
    pending_payments = Payment.objects.filter(status='pending').count()
    completed_payments_count = Payment.objects.filter(status='completed').count()
    
    revenue_result = Payment.objects.filter(status='completed').aggregate(total=Sum('amount'))
    total_revenue = revenue_result['total'] or 0
    
    total_skills = Skill.objects.count()
    featured_skills = Skill.objects.filter(is_featured=True).count()
    
    total_testimonials = Testimonial.objects.count()
    pending_testimonials = Testimonial.objects.filter(is_featured=False)[:5]
    
    total_blog_posts = BlogPost.objects.count()
    published_posts = BlogPost.objects.filter(is_published=True).count()
    
    # === RECENT ACTIVITY ===
    recent_messages = ContactMessage.objects.select_related().all()[:5]
    recent_payments = Payment.objects.select_related('service').all()[:5]
    recent_projects = Project.objects.all()[:5]
    recent_testimonials = Testimonial.objects.all()[:5]
    
    # === ANALYTICS CHART DATA (Last 7 Days) ===
    end_date = timezone.now().date()
    start_date = end_date - timedelta(days=6)
    
    daily_analytics = SiteAnalytics.objects.filter(
        date__range=[start_date, end_date]
    ).order_by('date')
    
    chart_labels = []
    chart_views = []
    chart_downloads = []
    chart_submissions = []
    
    for i in range(7):
        current_date = start_date + timedelta(days=i)
        chart_labels.append(current_date.strftime('%b %d'))
        
        day_data = daily_analytics.filter(date=current_date).first()
        if day_data:
            chart_views.append(day_data.page_views)
            chart_downloads.append(day_data.cv_downloads)
            chart_submissions.append(day_data.contact_form_submissions)
        else:
            chart_views.append(0)
            chart_downloads.append(0)
            chart_submissions.append(0)
    
    top_skills = Skill.objects.filter(is_featured=True).order_by('-percentage')[:6]
    
    project_categories = Project.objects.values('category').annotate(
        count=Count('id')
    ).order_by('-count')[:5]
    
    context = {
        'total_projects': total_projects,
        'completed_projects': completed_projects,
        'ongoing_projects': ongoing_projects,
        'total_messages': total_messages,
        'unread_messages': unread_messages,
        'replied_messages': replied_messages,
        'total_payments': total_payments,
        'pending_payments': pending_payments,
        'completed_payments_count': completed_payments_count,
        'total_revenue': total_revenue,
        'total_skills': total_skills,
        'featured_skills': featured_skills,
        'total_testimonials': total_testimonials,
        'total_blog_posts': total_blog_posts,
        'published_posts': published_posts,
        'recent_messages': recent_messages,
        'recent_payments': recent_payments,
        'recent_projects': recent_projects,
        'recent_testimonials': recent_testimonials,
        'analytics_labels': json.dumps(chart_labels),
        'analytics_views': json.dumps(chart_views),
        'analytics_downloads': json.dumps(chart_downloads),
        'analytics_submissions': json.dumps(chart_submissions),
        'top_skills': top_skills,
        'pending_testimonials': pending_testimonials,
        'project_categories': project_categories,
        'today': timezone.now().strftime('%B %d, %Y'),
    }
    
    return render(request, 'admin/dashboard.html', context)