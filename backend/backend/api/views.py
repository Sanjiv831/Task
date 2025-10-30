from django.http import JsonResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView 

from .serializers import RegisterSerializer, TaskSerializer
from .models import Task


# ✅ Home route
@api_view(['GET'])
def home(request):
    return Response({"message": "Hello Django API Working ✅"})


# ✅ Register user
@api_view(['POST'])
def register_user(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({"message": "User registered successfully ✅"})
    return Response(serializer.errors, status=400)


# ✅ Login user 
@api_view(['POST'])
def login_user(request):
    username = request.data.get('username')
    password = request.data.get('password')

    user = authenticate(username=username, password=password)

    if user is not None:
        refresh = RefreshToken.for_user(user)
        return Response({
            "message": "Login successful ✅",
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        })
    else:
        return Response({"error": "Invalid username or password"}, status=400)


# 🖼️ User Profile View
class UserProfileView(APIView):
    permission_classes = [IsAuthenticated] 

    def get(self, request):
        user = request.user
        
        data = {
            "name": user.username,        
            "designation": "Frontend Developer", 
            "profile_pic_url": "/me.jpg"
        }
        
        return Response(data)


# ✅ Get all tasks (only for logged-in user)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_tasks(request):
    tasks = Task.objects.filter(user=request.user)
    serializer = TaskSerializer(tasks, many=True)
    return Response(serializer.data)


# 🔑 FIXED: Create new task (400 Bad Request aur data mutability fix)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_task(request):
    # 🔴 FIX: request.data ko copy karke mutable banayein
    data = request.data.copy()
    
    # User ID add karein
    data['user'] = request.user.id
    
    serializer = TaskSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
        
    # ❌ Debugging: Serializer errors ko console mein print karein
    print("❌ Task creation serializer errors:", serializer.errors)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ✅ Update existing task
@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_task(request, pk):
    try:
        task = Task.objects.get(id=pk, user=request.user)
    except Task.DoesNotExist:
        return Response({"error": "Task not found"}, status=404)
    
    serializer = TaskSerializer(task, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=400)


# ✅ Delete task
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_task(request, pk):
    try:
        task = Task.objects.get(id=pk, user=request.user)
        task.delete()
        return Response({"message": "Task deleted successfully ✅"})
    except Task.DoesNotExist:
        return Response({"error": "Task not found"}, status=404)