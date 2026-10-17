from django.db import models

from django.contrib.auth.models import AbstractUser

class CustomUserModel(AbstractUser):

    phone_number =models.CharField(max_length=100)

    gender = models.CharField(choices=[('female','female'),('male','male'),('outher','outher')],max_length=50)

    address = models.CharField(max_length=100)
