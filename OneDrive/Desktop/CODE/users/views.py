from django.shortcuts import render, redirect
from django.contrib import messages
import os
from users.forms import UserRegistrationForm
from .models import UserRegistrationModel
import google.generativeai as genai
import re
import pandas as pd
from django.conf import settings
import os

def view_dataset(request):
    dataset_path = os.path.join(settings.BASE_DIR, 'media', 'renewable_energy_dataset.csv')

    if not os.path.exists(dataset_path):
        return render(request, 'users/view_dataset.html', {'error': 'Dataset file not found.'})

    try:
        df = pd.read_csv(dataset_path)
        data_html = df.head(100).to_html(classes='table table-striped', index=False)
        return render(request, 'users/view_dataset.html', {'data_html': data_html})
    except Exception as e:
        return render(request, 'users/view_dataset.html', {'error': str(e)})


# -------------------------
# API Key
# -------------------------


# Configure Gemini

genai.configure(api_key=settings.GEMINI_API_KEY)
# -------------------------
# Base Page
# -------------------------
def base(request):
    return render(request, 'base.html')

# -------------------------
# User Registration
# -------------------------
def UserRegisterActions(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ You have been successfully registered')
            return render(request, 'UserRegistration.html')
        else:
            messages.error(request, '❌ Email or Mobile Already Exists')
    else:
        form = UserRegistrationForm()
    return render(request, 'UserRegistration.html', {'form': form})

# -------------------------
# User Login
# -------------------------
def UserLoginCheck(request):
    if request.method == "POST":
        loginid = request.POST.get('loginid')
        pswd = request.POST.get('password')
        try:
            user = UserRegistrationModel.objects.get(loginid=loginid, password=pswd)
            if user.status == "activated":
                request.session['id'] = user.id
                request.session['loggeduser'] = user.name
                return redirect('UserHome')
            else:
                messages.error(request, '⚠️ Your account is not activated.')
        except UserRegistrationModel.DoesNotExist:
            messages.error(request, '❌ Invalid Login ID or Password')
    return render(request, 'UserLogin.html')

# -------------------------
# User Home
# -------------------------
def UserHome(request):
    return render(request, 'users/UserHome.html')

# -------------------------
# Renewable Energy Prediction View
# -------------------------
# -------------------------
# Code Error Explainer View
# -------------------------
def explain_code_error(request):
    error_message = explanation = corrected_code = raw_response = None

    if request.method == 'POST':
        code_snippet = request.POST.get('code_snippet', '').strip()
        language = request.POST.get('language', '').strip()  # Python / C / Java / Go

        if not code_snippet or not language:
            messages.error(request, "⚠️ Please enter code and select a language.")
        else:
            try:
                # Build prompt for Gemini
                prompt = f"""
You are an intelligent code error explainer tool.

Task:
1. Analyze the following {language} code.
2. Detect errors (syntax/logic).
3. Provide a clear explanation of the error.
4. Suggest corrected code.

Code Snippet:
{code_snippet}
"""

                model = genai.GenerativeModel("models/gemini-2.5-flash")
                response = model.generate_content(prompt)
                raw_response = response.text.strip() if hasattr(response, 'text') else str(response)

                # Extract explanation & corrected code
                # Simple heuristic split
                if "Corrected Code:" in raw_response:
                    parts = raw_response.split("Corrected Code:")
                    explanation = parts[0].strip()
                    corrected_code = parts[1].strip()
                else:
                    explanation = raw_response
                    corrected_code = "⚠️ Could not extract corrected code."

            except Exception as e:
                raw_response = f"❌ Error: {str(e)}"
                explanation = "⚠️ Could not process AI response."
                corrected_code = ""

    return render(request, 'users/explain_code_error.html', {
        'explanation': explanation,
        'corrected_code': corrected_code,
        'raw_response': raw_response
    })
