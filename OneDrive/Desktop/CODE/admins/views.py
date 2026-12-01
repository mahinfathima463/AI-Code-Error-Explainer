from django.shortcuts import render
import traceback
import os
from django.shortcuts import render
from django.contrib import messages
from users.models import UserRegistrationModel

from django.shortcuts import render
from django.contrib import messages

def adminLoginCheck(request):
    try:
        if request.method == 'POST':
            usrid = request.POST.get('loginid')
            pswd = request.POST.get('password')

            if usrid == 'admin' and pswd == 'admin':
                # request.session['loggeduser'] = usrid
                return render(request, 'admins/Adminhome.html')
            else:
                messages.error(request, 'Invalid login ID or password')
                return render(request, 'AdminLogin.html')

        return render(request, 'AdminLogin.html')

    except Exception:
        traceback.print_exc()
        raise
def adminHome(request):
    return render(request, 'admins/Adminhome.html')

def RegisterUsersView(request):
    try:
        data = UserRegistrationModel.objects.all()
        return render(request, 'admins/viewregisters.html', {'data': data})
    except Exception:
        traceback.print_exc()
        raise

def activateUser(request):
    if request.method == 'GET':
        id = request.GET.get('uid')
        status = 'activated'
        print("PID = ", id, status)
        UserRegistrationModel.objects.filter(id=id).update(status=status)
        data = UserRegistrationModel.objects.all()
        return render(request,'admins/viewregisters.html',{'data':data})



def DeactivateUsers(request):
    if request.method == 'GET':
        uid = request.GET.get('uid')
        if uid:
            print("Deactivating user ID = ", uid)
            UserRegistrationModel.objects.filter(id=uid).update(status='deactivated')
        else:
            print("No user ID provided for deactivation.")

        data = UserRegistrationModel.objects.all()
        return render(request, 'admins/viewregisters.html', {'data': data})
    



def deleteUser(request):
    if request.method == 'GET':
        id = request.GET.get('uid')
        
        #print("PID = ", id, status)
        UserRegistrationModel.objects.filter(id=id).delete()
        data = UserRegistrationModel.objects.all()
        return render(request,'admins/viewregisters.html',{'data':data})
    
