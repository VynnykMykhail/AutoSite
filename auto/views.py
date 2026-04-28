import json, random
from django.utils import timezone
from django.shortcuts import render, redirect
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from .models import Car, User, Role, Brand, Transmission_Type, Fuel_Type, Vehicle_Type, CarImages, Regions, Area, SecurityOptions, ComfortOptions, ConditionOptions, TechnicalOptions
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.renderers import TemplateHTMLRenderer
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.authentication import TokenAuthentication
from rest_framework.exceptions import AuthenticationFailed
from django.template.loader import render_to_string
from django.template import Template

from django.shortcuts import get_object_or_404
from django.db.models import Q

import uuid

import jwt
import datetime
from django.conf import settings

from .auth import CookieJWTAuthentication, IsAdmin

from django.contrib.auth.hashers import make_password, check_password

from .supabase import supabase



from web3 import Web3
w3 = Web3(Web3.HTTPProvider('HTTP://127.0.0.1:7545'))
contract_address = '0x01bFe9d178579537993441ED520Eb516a9aE088a'
abi = [
  {
    "inputs": [],
    "stateMutability": "nonpayable",
    "type": "constructor"
  },
  {
    "inputs": [],
    "name": "withdraw",
    "outputs": [],
    "stateMutability": "nonpayable",
    "type": "function"
  },
  {
    "stateMutability": "payable",
    "type": "receive"
  },
  {
    "inputs": [],
    "name": "getBalance",
    "outputs": [
      {
        "internalType": "uint256",
        "name": "",
        "type": "uint256"
      }
    ],
    "stateMutability": "view",
    "type": "function"
  },
  {
    "inputs": [],
    "name": "owner",
    "outputs": [
      {
        "internalType": "address",
        "name": "",
        "type": "address"
      }
    ],
    "stateMutability": "view",
    "type": "function"
  }
]
contract = w3.eth.contract(address=contract_address, abi=abi)


@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def index(request):
    if request.method=="GET":
        cars=Car.objects.all()
        cars_ids=None
        if request.user.is_authenticated:
            cars_ids=list(Car.objects.exclude(owner=request.user).values_list('id', flat=True))
        else:
            cars_ids=list(Car.objects.values_list('id', flat=True))
        random_ids=random.sample(cars_ids, min(len(cars_ids), 9))
        recomended=Car.objects.filter(id__in=random_ids, status="Created")

        brands_inds=list(Brand.objects.values_list('id', flat=True))
        random_brands=random.sample(brands_inds, min(len(brands_inds), 11))
        brands=Brand.objects.filter(id__in=random_brands)

        years=list(range(1920, 2027))[::-1]
        types=Vehicle_Type.objects.all()
        fuels=Fuel_Type.objects.all()
        transmisisons=Transmission_Type.objects.all()
        regions=Regions.objects.all()
        recommended_brands=brands[0:15]
        context={'cars': recomended,  'brands': brands, 'recommended_brands': recommended_brands, 'types': types, 'years': years, 'fuels': fuels, 'transmissions': transmisisons, "regions": regions}
        return render(request, 'autohome.html',context)
    else:
        displayed_ids = request.GET.getlist('displayed_ids[]')
        displayed_ids=[int(i) for i in displayed_ids]
        cars_ids=None
        if request.user.is_authenticated:
            cars_ids=list(Car.objects.filter(status="Created").exclude(id__in=displayed_ids).exclude(owner=request.user).values_list('id', flat=True))
        else:
            cars_ids=list(Car.objects.filter(status="Created").exclude(id__in=displayed_ids).values_list('id', flat=True))
        random_ids=random.sample(cars_ids, min(len(cars_ids), 9))
        cars=None
        cars=Car.objects.filter(id__in=random_ids)
        html = render_to_string('car-display-list.html', {'cars': cars}, request=request)
        return JsonResponse({
            'html': html,
        })

    

@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def search_results(request):
    typeId=request.GET.get('type')
    vehicle_Type=request.GET.get('vehicle-type')
    brand=Brand.objects.filter(id=request.GET.get('brand')).first()
    year=request.GET.get('year')
    price=request.GET.get('price')
    region=request.GET.get('region')
    fuel=request.GET.get('fuel')
    gear=request.GET.get('gear')
    
    filters = {}
    excludes={}
    if typeId:
        if typeId=="2":
            excludes['mileage'] =0
        if typeId=="3":
            filters['mileage'] =0
    if brand:
        filters['brand']=brand
    if year:
        if ',' in year:
            year=list(map(int,year.split(',')))
            filters['year__gte']=year[0]
            filters['year__lte']=year[1]
        elif 'f' in year:
            year=int(year[1:])
            filters['year__gte']=year
        elif 't' in year:
            year=int(year[1:])
            filters['year__lte']=year
    if price:
        if ',' in price:
            price=list(map(int,price.split(',')))
            filters['price__gte']=price[0]
            filters['price__lte']=price[1]
        elif 'f' in price:
            price=int(price[1:])
            filters['price__gte']=price
        elif 't' in price:
            price=int(price[1:])
            filters['price__lte']=price
    if region:
        if ',' in region:
            region=region.split(',')
            filters['region__in']=region
        else:
            filters['region']=region
    if fuel:
        if ',' in fuel:
            fuel=list(map(int, fuel.split(',')))
            filters['fuel__in']=fuel
        else:
            fuel=int(fuel)
            filters['fuel']=get_object_or_404(Fuel_Type, id=fuel)
    if gear:
        if ',' in gear:
            gear=list(map(int, gear.split(',')))
            filters['transmission__in']=gear
        else:
            gear=int(gear)
            filters['transmission']=get_object_or_404(Transmission_Type, id=gear)
    
    filters['status']="Created"
    if request.user.is_authenticated:
        excludes['owner']=request.user

    displayed_ids = request.GET.getlist('displayed_ids[]')
    
    if displayed_ids:
        displayed_ids=[int(i) for i in displayed_ids]
        excludes['id__in']=displayed_ids
    

    query = Q()
    for key, value in excludes.items():
        query |= Q(**{key: value})
    cars_ids=list(Car.objects.exclude(query).filter(**filters).values_list('id', flat=True))
    random_ids=random.sample(cars_ids, min(len(cars_ids), 12))
    cars=Car.objects.filter(id__in=random_ids)

    if request.method=="GET":
        years=list(range(1920, 2027))[::-1]
        brands=Brand.objects.all()
        types=Vehicle_Type.objects.all()
        fuels=Fuel_Type.objects.all()
        transmisisons=Transmission_Type.objects.all()
        regions=Regions.objects.all()
        return render(request,"search-results.html", {'cars': cars, 'brands': brands, 'types': types, 'years': years, 'fuels': fuels, 'transmissions': transmisisons, "regions": regions})
    if request.method=="POST":
        html = render_to_string('car-display-list.html', {'cars': cars}, request=request)
        return JsonResponse({
            'html': html,
        })

@api_view(['GET'])
@permission_classes([AllowAny])
def car_detail(request, car_id):
    cars=Car.objects.all()
    car = None

    for item in cars:
        if item.id == car_id:
            car = item
            break

    if car is None:
        return HttpResponse("Автомобиль не найден")

    images=CarImages.objects.filter(car=car)
    return render(request, 'car_detail.html', {'car': car, 'images':images, 'address': contract_address, 'abi': abi})

def confirmPurchase(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        car_id = data.get('id')
        tx_hash = data.get('tx_hash')

        receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)
        if receipt['status'] == 1:
            car=Car.objects.get(id=car_id)
            if car is None:
                return JsonResponse({'success': False, 'message': "Авто не найдено"}, status=400)
            if car.status=="Sold":
                return JsonResponse({'success': False, 'message': "Авто уже продано"}, status=400)
            else:
                car.status="Sold"
                car.sold=timezone.now()
                car.save()
                return JsonResponse({'success': True})
        else:
            return JsonResponse({'success': False, 'message': "Транзакция не найдена"}, status=400)
    
    return JsonResponse({'success': False}, status=400)

@api_view(['GET'])
@permission_classes([AllowAny])
def all_brands(request):
    brands=Brand.objects.all()
    countr = list(Brand.objects.values_list('country', flat=True).distinct())
    countries=[s for s in countr if s != ""] + [s for s in countr if s == ""]
    return render(request, 'all_brands.html', {'brands': brands, "countries": countries})




def favorites_page(request):
    fav=[]
    if request.method == "POST":
        data = json.loads(request.body)
        favorite_ids = data.get('ids', [])
        fav1=Car.objects.filter(id__in=favorite_ids)
        return render(request, 'favorites.html', {'favorites': fav1})
    return render(request, 'favorites.html', {'favorites': fav, 'loading':True})


def gen_token(user):
    access_payload = {
        'user_id': user.id,
        'role': user.role.name,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(days=1), 
        'iat': datetime.datetime.utcnow(), 
    }
    
    access_token = jwt.encode(access_payload, settings.SECRET_KEY, algorithm='HS256')

    refresh_payload = {
        'user_id': user.id,
        'role': user.role.name,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(days=30),
        'iat': datetime.datetime.utcnow(), 
    }
    refresh_token = jwt.encode(refresh_payload, settings.SECRET_KEY, algorithm='HS256')
    return access_token, refresh_token

@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def login_page(request):
    context=""
    if request.user.is_authenticated:
        response = redirect('/')
        return response
    if request.method == "GET":
        return render(request, 'login_page.html', {'context': context})
    elif request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')
        user=None
        if email.isdigit():
            user=User.objects.filter(phoneNumber=email).first()
        else:
            user=User.objects.filter(email=email).first()
        if user==None:
            
            context = "Пользователь не найден"
            return JsonResponse({'success': False, 'error': context}, status=400)
        is_correct = check_password(password, user.password)
        
        if is_correct==False:
            context = "Неправильный пароль"
            return JsonResponse({'success': False, 'error': context}, status=400)
        access_token, refresh_token=gen_token(user)
        response = JsonResponse({'success': True})
        response.set_cookie(
            key='access_token',
            value=str(access_token),
            httponly=True,  
            secure=True,     
            samesite='Lax'   
        )
        response.set_cookie(
            key='refresh_token',
            value=str(refresh_token),
            httponly=True,  
            secure=True,     
            samesite='Lax'   
        )
        return response

@api_view(['GET','POST'])
@permission_classes([AllowAny])
def register_page(request):
    if request.user.is_authenticated:
        response = redirect('/')
        return response
    if request.method=="POST":
        context = ""
        name = request.POST.get('name')
        surname = request.POST.get('surname')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_repeat = request.POST.get('password_repeat')
        if name.isalpha() == False or surname.isalpha() == False:
            context = "Неправильные данные"
            return JsonResponse({'success': False, 'error': context}, status=400)
        elif len(name) < 4 or len(name) > 25 or len(surname) < 4 or len(surname) > 25 or len(email) < 12 or len(email) > 30:
            context = "Неправильные данные"
            return JsonResponse({'success': False, 'error': context}, status=400)
        elif email.isdigit() and len(email)!=12:
            context = "Неправильный номер телефона/почта"
            return JsonResponse({'success': False, 'error': context}, status=400)
        elif email.isdigit()==False and "@gmail.com" not in email or email.isdigit()==False and len(email)<14:
            context = "Неправильный номер телефона/почта"
            return JsonResponse({'success': False, 'error': context}, status=400)

        

        passwordLetters=0
        passwordNumbers=0
        passwordUpper=0
        validated_email=None
        validated_phone=None
        for char in password:
            if char.isalpha():
                passwordLetters+=1
                if char.isupper():
                    passwordUpper+=1
            elif char.isdigit():
                passwordNumbers+=1
        if passwordLetters<5 or passwordNumbers<2 or passwordUpper<1:
            context = "Пароль должен содержать буквы, числа, заглавную букву(ы)"
            return JsonResponse({'success': False, 'error': context}, status=400)
        elif len(password) < 10:
            context = "Слишком короткий пароль"
            return JsonResponse({'success': False, 'error': context}, status=400)
        elif len(password) > 25:
            context = "Слишком длинный пароль"
            return JsonResponse({'success': False, 'error': context}, status=400)
        elif password_repeat!=password:
            context = "Пароль неправильно повторён"
            return JsonResponse({'success': False, 'error': context}, status=400)
        else:
            existingUser=None
            if email.isdigit():
                validated_phone=email
                existingUser=User.objects.filter(phoneNumber=validated_phone)
            else:
                validated_email=email
                existingUser=User.objects.filter(email=validated_email)
            

            if existingUser:
                context="Такой номер телефона/почта уже используется"
                return JsonResponse({'success': False, 'error': context}, status=400)

            role=Role.objects.get(id=1)
            hashed_password = make_password(password)
            user = User(email=validated_email, password=hashed_password, name=name, surname=surname, phoneNumber=validated_phone, role=role)
            user.save()
            
            access_token, refresh_token=gen_token(user)
            response = JsonResponse({'success': True})
            response.set_cookie(
                key='access_token',
                value=str(access_token),
                httponly=True,   
                secure=True,    
                samesite='Lax'   
            )
            response.set_cookie(
                key='refresh_token',
                value=str(refresh_token),
                httponly=True,
                secure=True,
                samesite='Lax'
            )
            return response
    return render(request, 'register_page.html')

from allauth.account.signals import user_signed_up, user_logged_in
from django.dispatch import receiver

@receiver(user_signed_up)
def google_register(request, user, **kwargs):
    sociallogin = kwargs.get('sociallogin')
    data = sociallogin.account.extra_data
    user.role = Role.objects.get(name="user")
    user.name=data.get('given_name')
    user.surname=data.get('family_name')
    user.image=data.get('picture')
    user.save()

@receiver(user_logged_in)
def google_login(sender, request, response, user, **kwargs):
    access_token, refresh_token=gen_token(user)
    response.set_cookie(
        key='access_token',
        value=str(access_token),
        httponly=True,  
        secure=True,     
        samesite='Lax'   
    )
    response.set_cookie(
        key='refresh_token',
        value=str(refresh_token),
        httponly=True,  
        secure=True,     
        samesite='Lax'   
    )

@api_view(['GET'])
@authentication_classes([CookieJWTAuthentication])
def sell_car(request, car_id=0):
    car=None
    if car_id!=0:
        car=Car.objects.filter(id=car_id).first()
        if car is None:
            return HttpResponse("Автомобиль не найден")
        if request.user.role.name!="admin" and request.user.role.name!="superadmin":
            if request.user!=car.owner:
                return HttpResponse("Доступно только владельцу или администратору")
            else: 
                pass
    brands=Brand.objects.all()
    fuels=Fuel_Type.objects.all()
    transmisisons=Transmission_Type.objects.all()
    regions=Regions.objects.all()
    areas=Area.objects.all()
    drives=["Передний", "Задний", "Полный"]
    wheel=["Докатка","Полноценное"]
    steering=["Гидроусилитель", "Электрический"]
    lights=["Матричные","Светодиодные"]
    context={
        "brands":brands, 
        "fuels": fuels, 
        'gears': transmisisons, 
        "regions": regions,
        "wheel":wheel,
        "steering": steering,
        "lights": lights,
        "areas":areas,'drives':drives, 'security':SecurityOptions.objects.all(),
        'comfort': ComfortOptions.objects.all(), 'condition':ConditionOptions.objects.all(), 'technical':TechnicalOptions.objects.all()}
    if car:
        context['images']=CarImages.objects.filter(car=car)
        context['car']=car
    return render(request,"car-form-page.html", context)


@api_view(['POST','PUT'])
@authentication_classes([CookieJWTAuthentication])
def add_car(request):
    car=Car.objects.filter(id=request.POST.get("id")).first()
    if request.method=="PUT":
        if request.user.role.name!="admin" and request.user.role.name!="superadmin":
            if request.user!=car.owner:
                return HttpResponse("Доступно только владельцу или администратору")
            else: 
                pass
    deleteImages=None
    if request.POST.getlist('deleteImages[]'):
        deleteImages=[int(i) for i in request.POST.getlist('deleteImages[]')]
    if deleteImages:
        CarImages.objects.filter(id__in=deleteImages).delete()
    data={
        'brand':Brand.objects.get(id=request.POST.get("brand")),
        'model':request.POST.get("model"),
        'year':int(request.POST.get("year")),
        'price':int(request.POST.get("price")),
        'mileage':request.POST.get("mileage"),
        'region':request.POST.get("region"),
        'area':request.POST.get("area"),
        'postIndex':request.POST.get("postIndex"),
        'generation':request.POST.get("generation"),
        'modification': request.POST.get("modification"),
        'equipment': request.POST.get("equipment"),
        'description': request.POST.get("description"),
        'consumption':request.POST.get('consumption'),
        'engine_volume':request.POST.get('engine-volume'),
        'fuel':Fuel_Type.objects.filter(id=request.POST.get("fuel-type")).first(),
        'transmission':Transmission_Type.objects.filter(id=request.POST.get("transmission")).first(),
        'drive':request.POST.get('drive'),
        'security':request.POST.get('security'),
        'comfort': request.POST.get('comfort'),
        'condition': request.POST.get('condition'),
        "technicalCondition": request.POST.get("technical"),
        'owner':request.user,
        'color':request.POST.get("color"),
        'interiorColor':request.POST.get("interiorColor"),
        "extraWheel":request.POST.get("extraWheel"),
        "powerSteering":request.POST.get("powerSteering"),
        "lights":request.POST.get("lights"),
    }
    file = request.FILES.get('mainImage')
    if file:
        ext = file.name.split('.')[-1]
        file_path = f"uploads/{uuid.uuid4()}.{ext}"
        response = supabase.storage.from_('CarsImages').upload(
            path=file_path,
            file=file.read(),
            file_options={"content-type": file.content_type}
        )

        public_url = supabase.storage.from_('CarsImages').get_public_url(file_path)
        data['image']=public_url
    if data['mileage']=="Новый":
        data['mileage']=0
    if data['consumption']=="":
        data['consumption']=0
    if request.method=="POST":
        car=Car.objects.create(**data)
        car.save()
    else:
        Car.objects.filter(id=request.POST.get("id")).update(**data)
    files=request.FILES.getlist('extraImages[]')
    for f in files:
        ext = f.name.split('.')[-1]
        file_path = f"uploads/{uuid.uuid4()}.{ext}"

        response = supabase.storage.from_('CarsImages').upload(
            path=file_path,
            file=f.read(),
            file_options={"content-type": f.content_type}
        )

        url = supabase.storage.from_('CarsImages').get_public_url(file_path)
        image=CarImages(car=car,image=url)
        image.save()
    return JsonResponse({'success': True})




@api_view(['GET', 'POST'])
@authentication_classes([CookieJWTAuthentication])
def profile(request, user_id=0):
    if request.method=="GET":
        if user_id==0:
            user=request.user
            del user.password
            user_cars=Car.objects.filter(owner_id=user.id)
            totalMoney=sum(car.price for car in user_cars if car.status=="Sold")
            info={
                "totalCars":len(user_cars),
                'carsSold': Car.objects.filter(owner_id=user.id, status="Sold").count(),
                'totalMoney': totalMoney
            }
            return render(request, "profile.html", {"targetUser": user,"userCars": user_cars, 'info': info})
        else:
            if request.user.role.name!="admin" and request.user.role.name!="superadmin":
                return HttpResponse("Доступно только администратору")
            else:
                user=get_object_or_404(User, id=user_id)
                if user is None:
                    return HttpResponse("Пользователь не найден")
                roles=Role.objects.exclude(id=request.user.role.id).exclude(name="superadmin")
                return render(request,"user-edit.html",{"targetUser": user,'roles':roles})
    else:
        user=request.user
        if user_id!=0:
            if request.user.role.name!="admin" and request.user.role.name!="superadmin":
                return JsonResponse({'success': False})
            user=User.objects.get(id=user_id)
            if user is None:
                return JsonResponse({'success': False})
        message=None
        name=request.POST.get('name')
        surname=request.POST.get('surname')
        email=request.POST.get('email')
        number=request.POST.get('phoneNumber')
        password=request.POST.get('password')
        file = request.FILES.get('image')
        role=request.POST.get('role')
        deleteImage=request.POST.get('deleteImage')
        if name:
            if name.isalpha() == False:
                message="Неправильное имя"
            elif len(name) < 4 or len(name) > 25:
                message="Неправильное имя"
            if message:
                return JsonResponse({'success': False, 'error': message}, status=400)
            user.name=name
            user.save()
            return JsonResponse({'success': True})
        if surname:
            if surname.isalpha() == False:
                message="Неправильная фамилия"
            elif len(surname) < 4 or len(surname) > 25:
                message="Неправильное фамилия"
            if message:
                return JsonResponse({'success': False, 'error': message}, status=400)
            user.surname=surname
            user.save()
            return JsonResponse({'success': True})
        if email:
            is_social_user = request.user.socialaccount_set.exists()
            if is_social_user:
                return JsonResponse({'success': False, 'error': "Can't change email of social account"}, status=400)
            if len(email) < 12 or len(email) > 30:
                message = "Неправильная почта"
            elif email.isdigit()==False and "@gmail.com" not in email or email.isdigit()==False and len(email)<14:
                message = "Неправильная почта"
            existingUser=None
            existingUser=User.objects.filter(email__contains=email)
            if existingUser:
                message="Такая почта уже используется"
            if message:
                return JsonResponse({'success': False, 'error': message}, status=400)
            user.email=email
            user.save()
            return JsonResponse({'success': True})
        elif number:
            if number.isdigit() and len(number)!=12:
                message = "Неправильный номер телефона"
            elif number.isdigit()==False:
                message = "Неправильный номер телефона"
            existingUser=None
            existingUser=User.objects.filter(phoneNumber__contains=number)
            if existingUser:
                message="Такая номер уже используется"
            if message:
                return JsonResponse({'success': False, 'error': message}, status=400)
            user.phoneNumber=number
            user.save()
            return JsonResponse({'success': True})
        elif password:
            passwordLetters=0
            passwordNumbers=0
            passwordUpper=0

            for char in password:
                if char.isalpha():
                    passwordLetters+=1
                    if char.isupper():
                        passwordUpper+=1
                elif char.isdigit():
                    passwordNumbers+=1
            if passwordLetters<5 or passwordNumbers<2 or passwordUpper<1:
                message = "Пароль должен содержать буквы, числа, заглавную букву(ы)"
            elif len(password) < 10:
                message = "Слишком короткий пароль"
            elif len(password) > 25:
                message = "Слишком длинный пароль"
            if message:
                return JsonResponse({'success': False, 'error': message}, status=400)
            hashed_password = make_password(password)
            user.password=hashed_password
            user.save()
            return JsonResponse({'success': True})
        elif role:
            if request.user.role.name!="admin" and request.user.role.name!="superadmin":
                message="Доступно только администратору"
                return JsonResponse({'success': False, 'error': message}, status=400)
            role=Role.objects.get(id=role)
            if role is None:
                message="Неправильная роль"
            elif role==request.user.role:
                message="Нельзя назначить свой уровень роли"
            elif role.name=="superadmin":
                message="Супер админ может быть только один"
            if message:
                return JsonResponse({'success': False, 'error': message}, status=400)
            user.role=role
            user.save()
            return JsonResponse({'success': False})
        elif deleteImage:
            user.image=None
            user.save()
            return JsonResponse({'success': True})
        elif file:
            ext = file.name.split('.')[-1]
            file_path = f"uploads/{uuid.uuid4()}.{ext}"
            response = supabase.storage.from_('avatars').upload(
                path=file_path,
                file=file.read(),
                file_options={"content-type": file.content_type}
            )

            public_url = supabase.storage.from_('avatars').get_public_url(file_path)
            user.image=public_url
            user.save()
            return JsonResponse({'success': True})
        else:
            return JsonResponse({'success': False})


@api_view(['POST'])
@authentication_classes([CookieJWTAuthentication])
def logout(request):
    response = redirect('/')
    response.delete_cookie('access_token')
    response.delete_cookie('refresh_token')
    response.delete_cookie('sessionid')
    return response


@api_view(['GET', 'POST'])
@permission_classes([IsAdmin])
def adminPanel(request):
    if(request.method=="GET"):
        cars=Car.objects.all()[:20]
        brands=Brand.objects.all()
        users=User.objects.exclude(id=request.user.id)[:20]
        timeSpan=timezone.now()-datetime.timedelta(days=7)
        info={
            "carCount": Car.objects.count(),
            'carsWeek': Car.objects.filter(posted__gte=timeSpan).count(),
            'userCount': User.objects.count(), 
            'usersWeek': User.objects.filter(date_joined__gte=timeSpan).count()
        }

        context={"brands":brands, 'cars':cars, 'users':users, 'info': info}
        return render(request, "adminPage.html", context)
    else:
        displayed_ids = request.GET.getlist('displayed_ids[]')
        displayed_ids=[int(i) for i in displayed_ids]
        car=request.GET.get("car")
        user=request.GET.get("user")
        if car:
            cars_ids=list(Car.objects.exclude(id__in=displayed_ids).values_list('id', flat=True))
            random_ids=random.sample(cars_ids, min(len(cars_ids), 20))
            cars=Car.objects.filter(id__in=random_ids)
            html = render_to_string("extraLoad/admin-car-list.html", {'cars': cars}, request=request)
            return JsonResponse({'html': html})
        elif user:
            users_ids=list(User.objects.exclude(id__in=displayed_ids).values_list('id', flat=True))
            random_ids=random.sample(users_ids, min(len(users_ids), 20))
            users=User.objects.filter(id__in=random_ids)
            html = render_to_string("extraLoad/admin-user-list.html", {'users': users}, request=request)
            return JsonResponse({'html': html})
        return JsonResponse({'success': False})

@api_view(['POST'])
@permission_classes([IsAdmin])
def admin_brand(request):
    name=request.POST.get('name')
    file = request.FILES['image']
    ext = file.name.split('.')[-1]
    file_path = f"uploads/{uuid.uuid4()}.{ext}"

    response = supabase.storage.from_('Brands').upload(
        path=file_path,
        file=file.read(),
        file_options={"content-type": file.content_type}
    )

    public_url = supabase.storage.from_('Brands').get_public_url(file_path)
    brand=Brand(name=name, icon=public_url)
    brand.save()
    return JsonResponse({'success': True})