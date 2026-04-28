import datetime
from django.contrib.auth.models import AbstractUser, AbstractBaseUser
from django.db import models
from django.contrib.auth.base_user import BaseUserManager
from django.core.cache import cache
import requests
from decimal import Decimal
# Create your models here.

from django.contrib import admin



""" Оставил на всякий случай """
class CustomUserManager(BaseUserManager):
    def create_user(self, email, phoneNumber, password=None, **extra_fields):
        if not email and not phoneNumber:
            raise ValueError('Данные обязательны')
        if email:
            user = self.model(email=self.normalize_email(email), **extra_fields)
        else:
            user = self.model(phoneNumber=phoneNumber, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)

class Role(models.Model):
    name=models.CharField(max_length=100)

""" Модель использует абстрактного пользователя, базовые поля не удалял чтобы что-то например allauth не сломалось """
class User(AbstractUser):
    objects=CustomUserManager()

    name=models.CharField(max_length=100)
    surname=models.CharField(max_length=100)
    email=models.EmailField(blank=True, null=True)
    phoneNumber=models.CharField(max_length=100, blank=True, null=True)
    password=models.CharField(max_length=200)
    role=models.ForeignKey(Role,on_delete=models.SET_NULL, null=True)
    image=models.URLField(null=True)


    def save(self, *args, **kwargs):
        if not self.username:
            if self.email:
                self.username = self.email
            elif self.phoneNumber:
                self.username = self.phoneNumber
        
        super().save(*args, **kwargs)

    @property
    def numberFDigits(self):
        if self.phoneNumber:
            return self.phoneNumber[2:5]
        else:
            return ""

    @property
    def getDate(self):
        return str(self.date_joined.date())

    def __str__(self):
        return self.name

    @property
    def isAdmin(self):
        return self.role.name=="admin" or self.role.name=="superadmin"




class Brand(models.Model):
    name=models.CharField(max_length=100)
    icon=models.URLField(default="")
    country=models.CharField(max_length=50, default="")

class Vehicle_Type(models.Model):
    name=models.CharField(max_length=100)

class Fuel_Type(models.Model):
    name=models.CharField(max_length=100)

class Transmission_Type(models.Model):
    name=models.CharField(max_length=100)

class Car(models.Model):
    typeId=models.IntegerField(default=0)
    brand=models.ForeignKey(Brand,on_delete=models.SET_NULL, null=True)
    model = models.CharField(max_length=100)
    description = models.TextField(max_length=500,default="", blank=True)
    price = models.IntegerField(default=0)
    year = models.IntegerField(default=0)

    fuel=models.ForeignKey(Fuel_Type,on_delete=models.SET_NULL, null=True)
    engine_volume=models.FloatField()
    consumption=models.FloatField(null=True)
    mileage = models.IntegerField(default=0)
    transmission = models.ForeignKey(Transmission_Type,on_delete=models.SET_NULL, null=True)
    drive=models.CharField(max_length=100, default="")

    color=models.CharField(max_length=50,default="",blank=True)
    interiorColor=models.CharField(max_length=50,default="",blank=True)
    lights=models.CharField(max_length=50,default="",blank=True)
    powerSteering=models.CharField(max_length=50,default="",blank=True)
    extraWheel=models.CharField(max_length=50,default="",blank=True)
    condition=models.TextField(max_length=250,default="",blank=True)
    technicalCondition=models.TextField(max_length=250,default="",blank=True)
    status=models.CharField(max_length=100, default="Created")
    generation=models.CharField(max_length=100,default="",blank=True)
    equipment=models.TextField(max_length=1000,default="",blank=True)
    security=models.TextField(max_length=1000,default="",blank=True)
    comfort=models.TextField(max_length=1000,default="",blank=True)
    modification=models.CharField(max_length=100, default="",blank=True)


    region=models.CharField(max_length=100, default="")
    area=models.CharField(max_length=50, default="")
    postIndex=models.CharField(max_length=50, null=True)

    image=models.URLField()
    owner=models.ForeignKey(User,on_delete=models.SET_NULL, null=True)
    posted=models.DateTimeField(default=datetime.datetime.now)
    sold=models.DateTimeField(null=True)

    @property
    def posted_ago(self):
        today=datetime.datetime.now()
        passed=today-self.posted.replace(tzinfo=None)
        passed=passed.days
        if passed==0:
            return "Сегодня"
        elif passed<7:
            return f"{passed} дней назад"
        elif passed<31:
            return f"{int(passed/7)} недель назад"
        elif passed<360:
            return f"{int(passed/30)} месяц назад"
        else:
            return f"{int(passed/360)} год назад"

    @property
    def city(self):
        return self.location.split(",")[2]
    
    @property
    def getGrivna(self):
        dollarRatio = cache.get('usdGrivna')
        if not dollarRatio:
            try:
                url = "https://open.er-api.com/v6/latest/USD"
                response = requests.get(url, timeout=5)
                data = response.json()
                dollarRatio = Decimal(str(data['rates']['UAH']))
                
                cache.set('usdGrivna', dollarRatio, 3600)
            except Exception as e:
                print(e)
                dollarRatio=40
        return int(self.price*dollarRatio)

    def getGeneration(self):
        info=[self.generation, self.modification, self.equipment]
        return list(filter(None, info))
    @property
    def getGenerationInfo(self):
        info=[self.generation, self.modification, self.equipment]
        text=", ".join(filter(None, info))
        return text
    @property
    def getEngine(self):
        text=str(self.fuel.name)
        if self.fuel.name == "Бензин":
            text+=f", {self.engine_volume} л"
        elif self.fuel.name == "Электрический":
            text+=f", {self.engine_volume} кВт-ч"
        else:
            text+=f", {self.engine_volume} л"
        return text

    @property
    def getSecurity(self):
        return self.security.split(",")

    @property
    def getComfort(self):
        return self.comfort.split(",")
    
    @property
    def getTechnical(self):
        return self.technicalCondition.split(",")

    @property
    def getCondition(self):
        return self.condition.split(",")

    @property
    def getDate(self):
        return str(self.posted.date())
    
    @property
    def getSellDate(self):
        if self.sold:
            return str(self.sold.date())
        return 0


class CarImages(models.Model):
    car=models.ForeignKey(Car,on_delete=models.SET_NULL, null=True)
    image=models.URLField()


class Regions(models.Model):
    name=models.CharField(max_length=100)

class Area(models.Model):
    region=models.ForeignKey(Regions,on_delete=models.SET_NULL, null=True)
    name=models.CharField(max_length=100)

class SecurityOptions(models.Model):
    name=models.CharField(max_length=100)

class ComfortOptions(models.Model):
    name=models.CharField(max_length=100)

class ConditionOptions(models.Model):
    name=models.CharField(max_length=100)

class TechnicalOptions(models.Model):
    name=models.CharField(max_length=100)