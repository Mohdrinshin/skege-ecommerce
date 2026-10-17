from django.shortcuts import render,redirect
from django.contrib.auth import authenticate,login,logout
from django.views.generic import View
from django.db.models import Q
from twilio.rest import Client
from user_app.models import CustomUserModel
from product_app.models import *
from user_app.forms import *
from django.conf import settings

import random
import socket

from django.core.mail import send_mail


class Userregistration(View):

    def get(self,request):

        form = UserRegistractionForm()

        return render(request,"signup.html",{"form":form})
    
    def post(self,request):

        form = UserRegistractionForm(request.POST)

        if form.is_valid():

            email = form.cleaned_data.get('email')
            phone_number = form.cleaned_data.get('phone_number')

            otp = random.randint(1000,9999)

            request.session['otp'] = otp
            request.session['username'] = form.cleaned_data.get('username')
            request.session['password'] = form.cleaned_data.get('password')
            request.session['email'] = email
            request.session['phone_number'] = str(phone_number) if phone_number else ''
            request.session['address'] = form.cleaned_data.get('address')
            request.session['gender'] = form.cleaned_data.get('gender')
            request.session['is_phone_login'] = False

            # Send OTP only to email
            try:
                send_mail(
                    subject="OTP Verification",
                    message=f"Your OTP verification code is {otp}",
                    from_email=settings.EMAIL_HOST_USER,
                    recipient_list=[email],
                    fail_silently=False
                )
                print("OTP email sent successfully to", email)
            except Exception as e:
                print("OTP email failed:", e)

            print("Your OTP is:", otp)

            return redirect('otp')

        return render(request,"signup.html",{"form":form})

class OtpVerify(View):

    def get(self,request):

        form = OtpVerifyForm()
        email = request.session.get('email')
        debug_otp = request.session.get('otp') if settings.DEBUG else None

        return render(request, "otp.html", {
            "form": form,
            "email": email,
            "debug_otp": debug_otp,
        })
          
    def post(self,request):

        form = OtpVerifyForm(request.POST)

        if form.is_valid():

            entered_otp = form.cleaned_data.get('otp')
            generated_otp = request.session.get('otp')

            if generated_otp is not None and str(entered_otp).strip() == str(generated_otp).strip():

                if request.session.get('is_phone_login'):
                    username = request.session.get('username')
                    user = CustomUserModel.objects.get(username=username)
                    login(request, user)
                    return render(request, "complte.html")

                username = request.session.get('username')
                password = request.session.get('password')
                address = request.session.get('address')
                phone_number = request.session.get('phone_number')
                gender = request.session.get('gender')
                email = request.session.get('email')

                User = CustomUserModel.objects.create_user(
                    username=username,
                    password=password,
                    gender=gender,
                    email=email,
                    address=address,
                    phone_number=phone_number
                )

                Cart.objects.create(cart_id=User)
                Wishlist.objects.get_or_create(user=User)

                return redirect('login')

        email = request.session.get('email')
        debug_otp = request.session.get('otp') if settings.DEBUG else None

        return render(request, "otp.html", {
            "form": form,
            "email": email,
            "debug_otp": debug_otp,
            "error": "Invalid OTP. Please check your email and try again.",
        })
        
class Loginuser(View):

    def get(self,request):

        form = Loginform()

        return render(request,"login.html",{'form':form})
    
    def post(self,request):

        form = Loginform(request.POST)

        if form.is_valid():

            print(form.cleaned_data)

            email_or_user = form.cleaned_data.get('email', '').strip()
            password = form.cleaned_data.get('password')

            user = CustomUserModel.objects.filter(
                Q(email__iexact=email_or_user) | Q(username__iexact=email_or_user)
            ).first()

            if user is not None:
                user_login = authenticate(request, username=user.username, password=password)

                if user_login:
                    login(request, user_login)
                    return render(request, "complte.html")
                else:
                    return render(request, "login.html", {
                        'form': form,
                        'error': 'Incorrect password. Please try again.'
                    })
            else:
                return render(request, "login.html", {
                    'form': form,
                    'error': 'No account found with this email or username.'
                })

        return render(request,"login.html",{'form':form})
            
class Logoutview(View):

    def get(self,request):

        logout(request)

        return redirect("login")
    
class ForgetView(View):

    def get(self,request):

        form = ForgetForm()

        return render(request,'forget.html',{'form':form})
    
    def post(self,request):

        form = ForgetForm(request.POST)

        if form.is_valid():

            print(form.cleaned_data)

            email = form.cleaned_data.get('email')

            try:

                user = CustomUserModel.objects.get(email=email)

            except CustomUserModel.DoesNotExist:

                return render(request,'forget.html',{'form':form})
            
            otp = random.randint(1000,9999)

            request.session["otp"] = otp

            request.session['user'] = user.id

            try:
                send_mail(subject="otp for password reset",message=str(otp),from_email=settings.EMAIL_HOST_USER,recipient_list=[email])
            except Exception as e:
                print("OTP email failed:", e)
                print("Your OTP is:", otp)

            return  redirect('otpc')

        return render(request,'forget.html',{'form':form})
        
class OtpChk(View):

    def get(self,request):

        form = OtpVerifyForm()

        return render(request,"checkOtp.html",{'form':form})
    
    def post(self,request):

        form = OtpVerifyForm(request.POST)

        if form.is_valid():

            print(form.cleaned_data)

            entered_otp = form.cleaned_data.get('otp')

            generate_otp = request.session.get('otp')

            if generate_otp is not None and str(entered_otp).strip() == str(generate_otp).strip():

                return redirect('reset')
            
            else :

                return redirect('forget')

        return render(request,"checkOtp.html",{'form':form})
            
class ResetView(View):

    def get(self,request):

        form = ResetForm()

        return render(request,'reset.html',{'form':form})
    
    def post(self,request):

        form = ResetForm(request.POST)

        if form.is_valid():

            password = form.cleaned_data.get('New_Password')

            confirm_password = form.cleaned_data.get('confirm_password')

            print(password,confirm_password)

            if password == confirm_password:

                user_id = request.session.get('user')

                user = CustomUserModel.objects.get(id=user_id)

                user.set_password(password)

                user.save()

                del request.session['user']

                return redirect('login')
                        
        return render(request,'reset.html',{'form':form})




class Phone_number(View):

    def get(self,request):

        form = LoginPhone()

        return render(request,"otPphone.html",{'form':form})
    
    def post(self,request):

        form = LoginPhone(request.POST)

        if form.is_valid():

            Phone_number = form.cleaned_data.get('phone_number')

            try:

                otpPhone= CustomUserModel.objects.get(phone_number=Phone_number)

            except CustomUserModel.DoesNotExist:

                return render(request,"otPphone.html",{'form':form})

            otp = random.randint(1000,9999)

            request.session['otp'] = otp
            request.session['username'] = otpPhone.username
            request.session['phone_number'] = str(otpPhone.phone_number)
            request.session['email'] = str(otpPhone.email)
            request.session['is_phone_login'] = True

            to_number = str(otpPhone.phone_number)

            if not to_number.startswith('+'):
                to_number = '+91' + to_number

            try:
                account_sid = settings.TWILIO_ACCOUNT_SID
                auth_token = settings.TWILIO_AUTH_TOKEN
                client = Client(account_sid, auth_token)
                from_number = getattr(settings, 'TWILIO_PHONE_NUMBER', '+15072600494')
                message = client.messages.create(
                    from_=from_number,
                    body=f"Your OTP is {otp}",
                    to=to_number
                )
                print("Phone login OTP sent, SID:", message.sid)
            except Exception as e:
                print("Twilio SMS failed:", e)

            print("Your OTP is:", otp)

            return redirect('otp')

        return render(request,"otPphone.html",{'form':form})
        
class Base(View):

    def get(self, request):
        featured_products = ProductModel.objects.all().order_by('-created_date')[:5]
        return render(request, "base.html", {"featured_products": featured_products})
                
