from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing_page, name='landing_page'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_user, name='logout'),
    
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # We use two routes for the editor: one for creating new, one for editing existing
    path('editor/', views.editor, name='new_editor'),
    path('editor/<int:chart_id>/', views.editor, name='editor'),
    
    path('delete/<int:chart_id>/', views.delete_chart, name='delete_chart'),
]