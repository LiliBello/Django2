from django.shortcuts import render

def home(request):
    return render(request, 'design_requests/home.html')