from django.contrib import admin
from django.urls import path, include
from accounts import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.welcome, name='welcome'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('employees/', views.employee_list, name='employee_list'),
    path('employees/add/', views.add_employee, name='add_employee'),
    path('employees/<int:pk>/edit/', views.edit_employee, name='edit_employee'),
    path('employees/<int:pk>/delete/', views.delete_employee, name='delete_employee'),
    path('api/employees/', views.api_employee_list, name='api_employee_list'),
    path('api/employees/<int:pk>/', views.api_employee_detail, name='api_employee_detail'),
    path('api/add-employee/', views.api_add_employee, name='api_add_employee'),
    path('api/search/employee/', views.api_search_employee, name='api_search_employee'),
]
