from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.core.paginator import Paginator
from django.db.models import Q
import json
from .models import Employee
from .forms import EmployeeForm, SignUpForm

# Welcome Page
def welcome(request):
    return render(request, 'welcome.html')

# Authentication Views
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('employee_list')
        else:
            return render(request, 'login.html', {'error': 'Invalid credentials'})
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('employee_list')
    
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('employee_list')
    else:
        form = SignUpForm()
    return render(request, 'signup.html', {'form': form})

# CRUD Views
@login_required
def employee_list(request):
    sort_by = request.GET.get('sort', '-created_at')
    valid_sorts = ['full_name', '-full_name', 'salary', '-salary', 'department', '-department', '-created_at']
    if sort_by not in valid_sorts:
        sort_by = '-created_at'
    
    employees = Employee.objects.all().order_by(sort_by)
    paginator = Paginator(employees, 10)
    page_number = request.GET.get('page')
    employees = paginator.get_page(page_number)
    
    return render(request, 'employees/list.html', {'employees': employees, 'sort_by': sort_by})

@login_required
def add_employee(request):
    if request.method == 'POST':
        form = EmployeeForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('employee_list')
    else:
        form = EmployeeForm()
    return render(request, 'employees/form.html', {'form': form, 'title': 'Add Employee'})

@login_required
def edit_employee(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee)
        if form.is_valid():
            form.save()
            return redirect('employee_list')
    else:
        form = EmployeeForm(instance=employee)
    return render(request, 'employees/form.html', {'form': form, 'title': 'Edit Employee', 'employee': employee})

@login_required
@require_http_methods(["POST"])
def delete_employee(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    employee.delete()
    return redirect('employee_list')

# REST API Views
def api_employee_list(request):
    employees = Employee.objects.all()
    page = request.GET.get('page', 1)
    paginator = Paginator(employees, 10)
    page_obj = paginator.get_page(page)
    
    data = {
        'count': paginator.count,
        'next': page_obj.has_next(),
        'previous': page_obj.has_previous(),
        'results': [
            {
                'id': emp.id,
                'full_name': emp.full_name,
                'email': emp.email,
                'department': emp.department,
                'salary': str(emp.salary),
                'joining_date': emp.joining_date.isoformat()
            } for emp in page_obj
        ]
    }
    return JsonResponse(data)

def api_employee_detail(request, pk):
    try:
        employee = Employee.objects.get(pk=pk)
        data = {
            'id': employee.id,
            'full_name': employee.full_name,
            'email': employee.email,
            'department': employee.department,
            'salary': str(employee.salary),
            'joining_date': employee.joining_date.isoformat()
        }
        return JsonResponse(data)
    except Employee.DoesNotExist:
        return JsonResponse({'error': 'Employee not found'}, status=404)

@require_http_methods(["POST"])
def api_add_employee(request):
    try:
        data = json.loads(request.body)
        
        if Employee.objects.filter(email=data.get('email')).exists():
            return JsonResponse({'error': 'Email already exists'}, status=400)
        
        employee = Employee.objects.create(
            full_name=data.get('full_name'),
            email=data.get('email'),
            department=data.get('department'),
            salary=data.get('salary'),
            joining_date=data.get('joining_date')
        )
        
        return JsonResponse({
            'success': True,
            'message': 'Employee added successfully',
            'employee': {
                'id': employee.id,
                'full_name': employee.full_name,
                'email': employee.email,
                'department': employee.department,
                'salary': str(employee.salary),
                'joining_date': employee.joining_date.isoformat()
            }
        }, status=201)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

def api_search_employee(request):
    query = request.GET.get('query', '')
    if not query:
        return JsonResponse({'error': 'Query parameter required'}, status=400)
    
    employees = Employee.objects.filter(
        Q(full_name__icontains=query) | Q(department__icontains=query)
    )
    
    data = {
        'count': employees.count(),
        'results': [
            {
                'id': emp.id,
                'full_name': emp.full_name,
                'email': emp.email,
                'department': emp.department,
                'salary': str(emp.salary),
                'joining_date': emp.joining_date.isoformat()
            } for emp in employees
        ]
    }
    return JsonResponse(data)
