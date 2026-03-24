from django.contrib.admin import AdminSite
from django.urls import path
from portfolio import views

class CustomAdminSite(AdminSite):
    site_header = 'Excellent Munene Kyalo - Admin'
    site_title = 'EMK Admin'
    index_title = 'Dashboard Overview'
    
    def get_urls(self):
        """Add custom URLs to admin"""
        urls = super().get_urls()
        custom_urls = [
            # ✅ Dashboard route: /admin/dashboard/
            path('dashboard/', self.admin_view(views.admin_dashboard), name='dashboard'),
        ]
        return custom_urls + urls

# Create instance
custom_admin_site = CustomAdminSite(name='custom_admin')