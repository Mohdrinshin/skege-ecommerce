from django import forms

from product_app.models import *

class OrderForm(forms.ModelForm):

    class Meta:

        model = OrederModel

        fields = ['address', 'phoneNumber', 'payment_option']

        widgets = {
            'address': forms.Textarea(attrs={
                'class': 'form-control w-full rounded-xl border border-gray-200 p-3 text-sm focus:border-indigo-600 focus:outline-none focus:ring-1 focus:ring-indigo-600',
                'rows': 3,
                'placeholder': 'House / Flat no., Street, Landmark, City, State, PIN Code'
            }),
            'phoneNumber': forms.TextInput(attrs={
                'class': 'form-control w-full rounded-xl border border-gray-200 p-3 text-sm focus:border-indigo-600 focus:outline-none focus:ring-1 focus:ring-indigo-600',
                'placeholder': '10-digit mobile number'
            }),
            'payment_option': forms.Select(attrs={
                'class': 'form-control w-full rounded-xl border border-gray-200 p-3 text-sm focus:border-indigo-600 focus:outline-none focus:ring-1 focus:ring-indigo-600'
            })
        }

