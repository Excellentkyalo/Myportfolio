from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils import timezone
from .models import (Profile, Skill, Project, Service, Testimonial, 
                     ContactMessage, BlogPost, Payment, SiteAnalytics)

# Inline Admin for better organization
class SkillInline(admin.TabularInline):
    model = Skill
    extra = 1
    fields = ['name', 'category', 'percentage', 'is_featured', 'order']

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'email', 'phone', 'location', 'is_active', 'updated_at']
    list_editable = ['is_active']
    search_fields = ['full_name', 'email', 'location']
    readonly_fields = ['updated_at']
    fieldsets = (
        ('Personal Information', {
            'fields': ('user', 'full_name', 'title', 'bio', 'email', 'phone', 'location')
        }),
        ('Files & Images', {
            'fields': ('cv_file', 'profile_image')
        }),
        ('Social Links', {
            'fields': ('github_url', 'linkedin_url', 'twitter_url', 'facebook_url')
        }),
        ('Statistics', {
            'fields': ('years_experience', 'projects_completed', 'clients_served')
        }),
        ('Status', {
            'fields': ('is_active', 'updated_at')
        }),
    )
    
    def has_add_permission(self, request):
        # Only allow one profile
        return not Profile.objects.exists()

@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'percentage_bar', 'is_featured', 'order']
    list_filter = ['category', 'is_featured']
    search_fields = ['name']
    list_editable = ['order', 'is_featured']
    
    def percentage_bar(self, obj):
        width = obj.percentage
        color = 'success' if width >= 80 else 'warning' if width >= 50 else 'danger'
        return format_html(
            '<div class="progress" style="width: 200px;"><div class="progress-bar bg-{}" '
            'role="progressbar" style="width: {}%;">{}%</div></div>',
            color, width, width
        )
    percentage_bar.short_description = 'Proficiency'

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'status', 'is_featured', 'views', 'completion_date', 'created_at']
    list_filter = ['category', 'status', 'is_featured', 'completion_date']
    search_fields = ['title', 'description', 'client_name', 'tech_stack']
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ['slug', 'views', 'created_at', 'updated_at']
    date_hierarchy = 'completion_date'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'category', 'status', 'is_featured')
        }),
        ('Description', {
            'fields': ('short_description', 'description')
        }),
        ('Media', {
            'fields': ('image', 'gallery')
        }),
        ('Links', {
            'fields': ('live_link', 'github_link')
        }),
        ('Technical Details', {
            'fields': ('tech_stack', 'client_name', 'completion_date')
        }),
        ('Analytics', {
            'fields': ('views', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'duration', 'is_active', 'order']
    list_editable = ['is_active', 'order']
    search_fields = ['name', 'description']

@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ['client_name', 'client_company', 'rating_stars', 'is_featured', 'created_at']
    list_filter = ['rating', 'is_featured']
    search_fields = ['client_name', 'testimonial_text']
    
    def rating_stars(self, obj):
        return '★' * obj.rating + '☆' * (5 - obj.rating)
    rating_stars.short_description = 'Rating'

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'is_read', 'is_replied', 'created_at']
    list_filter = ['is_read', 'is_replied', 'created_at']
    search_fields = ['name', 'email', 'subject', 'message']
    readonly_fields = ['created_at', 'replied_at']
    actions = ['mark_as_read', 'mark_as_replied']
    
    def mark_as_read(self, request, queryset):
        queryset.update(is_read=True)
        self.message_user(request, f"{queryset.count()} messages marked as read")
    mark_as_read.short_description = "Mark selected as read"
    
    def mark_as_replied(self, request, queryset):
        queryset.update(is_replied=True, replied_at=timezone.now())
        self.message_user(request, f"{queryset.count()} messages marked as replied")
    mark_as_replied.short_description = "Mark selected as replied"

@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'is_published', 'views', 'published_at']
    list_filter = ['is_published', 'author', 'published_at']
    search_fields = ['title', 'content', 'tags']
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ['slug', 'views', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Content', {
            'fields': ('title', 'slug', 'excerpt', 'content')
        }),
        ('Media', {
            'fields': ('featured_image',)
        }),
        ('Publishing', {
            'fields': ('author', 'tags', 'is_published', 'published_at')
        }),
        ('Analytics', {
            'fields': ('views', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['client_name', 'service', 'amount', 'status', 'payment_date']
    list_filter = ['status', 'payment_date']
    search_fields = ['client_name', 'client_email', 'mpesa_receipt']
    readonly_fields = ['created_at']
    actions = ['mark_completed', 'mark_failed']
    
    def mark_completed(self, request, queryset):
        queryset.update(status='completed', payment_date=timezone.now())
        self.message_user(request, f"{queryset.count()} payments marked as completed")
    mark_completed.short_description = "Mark as completed"
    
    def mark_failed(self, request, queryset):
        queryset.update(status='failed')
        self.message_user(request, f"{queryset.count()} payments marked as failed")
    mark_failed.short_description = "Mark as failed"

@admin.register(SiteAnalytics)
class SiteAnalyticsAdmin(admin.ModelAdmin):
    list_display = ['date', 'page_views', 'unique_visitors', 'contact_form_submissions', 'cv_downloads']
    readonly_fields = ['date', 'page_views', 'unique_visitors', 'contact_form_submissions', 
                       'project_views', 'cv_downloads']
    date_hierarchy = 'date'

# ⚠️ REMOVED: User admin registration (already registered by Django)
# If you want to customize User admin, do it in config/admin.py instead