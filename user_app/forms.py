from django import forms

from user_app.models import CustomUserModel

class UserRegistractionForm(forms.ModelForm):

    class Meta:

        model = CustomUserModel

        fields =['username','password','email','phone_number','gender','address']

        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. john_doe'}),
            'password': forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': '••••••••'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'you@example.com'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 9876543210'}),
            'gender': forms.Select(attrs={'class': 'form-select form-control'}),
            'address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Flat, Street, City, State, Pincode'}),
        }

class OtpVerifyForm(forms.Form):

    otp = forms.CharField(
        max_length=50,
        label="OTP",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Enter OTP",
            "autocomplete": "one-time-code"
        })
    )

class ForgotEmailForm(forms.Form):

    email = forms.CharField(max_length=100)

class ResetpasswordForm(forms.Form):

    password = forms.CharField(max_length=50)

    confirm_passwoord = forms.CharField(max_length=50)

class Loginform(forms.Form):

    email = forms.CharField(
        max_length=100,
        label="Email or Username",
        widget=forms.TextInput(attrs={
            "class":"form-control w-100",
            "placeholder":"you@example.com or username"
        })
        )

    password = forms.CharField(
        max_length=100,
        label="Password",
        widget=forms.PasswordInput(attrs={
            "class":"form-control w-100",
            "placeholder":"••••••••" 
        })
        )

class ForgetForm(forms.Form):

    email = forms.EmailField(
        max_length=100,
        label="Account Email",
        widget=forms.EmailInput(attrs={
            "class": "form-control",
            "placeholder": "you@example.com"
        })
    )

class ResetForm(forms.Form):

    New_Password = forms.CharField(
        max_length=100,
        label="New Password",
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Enter new password"
        })
    )

    confirm_password = forms.CharField(
        max_length=100,
        label="Confirm Password",
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Repeat new password"
        })
    )

class LoginPhone(forms.Form):

    phone_number = forms.IntegerField()