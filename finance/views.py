from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Sum, Q
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from datetime import datetime, timedelta
from decimal import Decimal
import json

from .models import Account, Category, Transaction, Budget, Goal
from .serializers import (
    AccountSerializer, CategorySerializer, TransactionSerializer,
    BudgetSerializer, GoalSerializer, UserSerializer
)

def index(request):
    return render(request, 'finance/index.html')

def login_view(request):
    if request.user.is_authenticated:
        return redirect('index')
    return render(request, 'finance/index.html')

def register_view(request):
    if request.user.is_authenticated:
        return redirect('index')
    return render(request, 'finance/index.html')

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def register_api(request):
    try:
        data = json.loads(request.body)
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        first_name = data.get('first_name', '')
        last_name = data.get('last_name', '')
        
        if not username or not email or not password:
            return JsonResponse({'error': 'Missing required fields'}, status=400)
        
        if User.objects.filter(username=username).exists():
            return JsonResponse({'error': 'Username already exists'}, status=400)
        
        if User.objects.filter(email=email).exists():
            return JsonResponse({'error': 'Email already exists'}, status=400)
        
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )
        
        default_income_categories = [
            {'name': 'Salary', 'icon': 'briefcase', 'color': '#10b981'},
            {'name': 'Freelance', 'icon': 'laptop', 'color': '#3b82f6'},
            {'name': 'Investment', 'icon': 'trending-up', 'color': '#8b5cf6'},
            {'name': 'Other Income', 'icon': 'plus-circle', 'color': '#06b6d4'},
        ]
        
        default_expense_categories = [
            {'name': 'Food & Dining', 'icon': 'utensils', 'color': '#ef4444'},
            {'name': 'Transportation', 'icon': 'car', 'color': '#f59e0b'},
            {'name': 'Shopping', 'icon': 'shopping-bag', 'color': '#ec4899'},
            {'name': 'Entertainment', 'icon': 'film', 'color': '#8b5cf6'},
            {'name': 'Bills & Utilities', 'icon': 'file-text', 'color': '#6366f1'},
            {'name': 'Healthcare', 'icon': 'heart', 'color': '#14b8a6'},
            {'name': 'Education', 'icon': 'book', 'color': '#0ea5e9'},
            {'name': 'Other Expense', 'icon': 'minus-circle', 'color': '#64748b'},
        ]
        
        for cat_data in default_income_categories:
            Category.objects.create(
                user=user,
                name=cat_data['name'],
                category_type='income',
                icon=cat_data['icon'],
                color=cat_data['color']
            )
        
        for cat_data in default_expense_categories:
            Category.objects.create(
                user=user,
                name=cat_data['name'],
                category_type='expense',
                icon=cat_data['icon'],
                color=cat_data['color']
            )
        
        login(request, user)
        
        return JsonResponse({
            'message': 'Registration successful',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name
            }
        }, status=201)
    
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def login_api(request):
    try:
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return JsonResponse({'error': 'Missing username or password'}, status=400)
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            return JsonResponse({
                'message': 'Login successful',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name
                }
            })
        else:
            return JsonResponse({'error': 'Invalid credentials'}, status=401)
    
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_api(request):
    logout(request)
    return JsonResponse({'message': 'Logout successful'})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def current_user(request):
    serializer = UserSerializer(request.user)
    return Response(serializer.data)

class AccountViewSet(viewsets.ModelViewSet):
    serializer_class = AccountSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Account.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class CategoryViewSet(viewsets.ModelViewSet):
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Category.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class TransactionViewSet(viewsets.ModelViewSet):
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = Transaction.objects.filter(user=self.request.user)
        
        account_id = self.request.query_params.get('account', None)
        if account_id:
            queryset = queryset.filter(account_id=account_id)
        
        transaction_type = self.request.query_params.get('type', None)
        if transaction_type:
            queryset = queryset.filter(transaction_type=transaction_type)
        
        start_date = self.request.query_params.get('start_date', None)
        end_date = self.request.query_params.get('end_date', None)
        if start_date:
            queryset = queryset.filter(date__gte=start_date)
        if end_date:
            queryset = queryset.filter(date__lte=end_date)
        
        return queryset
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def summary(self, request):
        transactions = self.get_queryset()
        
        income = transactions.filter(transaction_type='income').aggregate(
            total=Sum('amount'))['total'] or Decimal('0.00')
        
        expense = transactions.filter(transaction_type='expense').aggregate(
            total=Sum('amount'))['total'] or Decimal('0.00')
        
        return Response({
            'total_income': float(income),
            'total_expense': float(expense),
            'net': float(income - expense)
        })

class BudgetViewSet(viewsets.ModelViewSet):
    serializer_class = BudgetSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Budget.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class GoalViewSet(viewsets.ModelViewSet):
    serializer_class = GoalSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Goal.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def add_contribution(self, request, pk=None):
        goal = self.get_object()
        amount = Decimal(request.data.get('amount', 0))
        account_id = request.data.get('account')
        
        if amount <= 0:
            return Response({'error': 'Amount must be positive'}, status=status.HTTP_400_BAD_REQUEST)
        
        if not account_id:
            return Response({'error': 'Account is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            account = Account.objects.get(id=account_id, user=request.user)
        except Account.DoesNotExist:
            return Response({'error': 'Account not found'}, status=status.HTTP_400_BAD_REQUEST)
        
        if account.balance < amount:
            return Response({'error': 'Insufficient balance'}, status=status.HTTP_400_BAD_REQUEST)
        
        savings_category, created = Category.objects.get_or_create(
            user=request.user,
            name='Savings & Goals',
            defaults={
                'category_type': 'expense',
                'icon': 'piggy-bank',
                'color': '#10b981'
            }
        )
        
        Transaction.objects.create(
            user=request.user,
            account=account,
            category=savings_category,
            transaction_type='expense',
            amount=amount,
            description=f'Contribution to {goal.name}',
            date=datetime.now().date(),
            notes=f'Goal contribution - {goal.name}'
        )
        
        goal.current_amount += amount
        if goal.current_amount >= goal.target_amount:
            goal.is_completed = True
        goal.save()
        
        serializer = self.get_serializer(goal)
        return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_stats(request):
    user = request.user
    
    total_balance = Account.objects.filter(user=user, is_active=True).aggregate(
        total=Sum('balance'))['total'] or Decimal('0.00')
    
    today = datetime.now().date()
    first_day = today.replace(day=1)
    
    monthly_income = Transaction.objects.filter(
        user=user,
        transaction_type='income',
        date__gte=first_day,
        date__lte=today
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    
    monthly_expense = Transaction.objects.filter(
        user=user,
        transaction_type='expense',
        date__gte=first_day,
        date__lte=today
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    
    account_count = Account.objects.filter(user=user, is_active=True).count()
    
    active_goals = Goal.objects.filter(user=user, is_completed=False).count()
    
    recent_transactions = Transaction.objects.filter(user=user)[:5]
    transaction_serializer = TransactionSerializer(recent_transactions, many=True)
    
    expense_by_category = Transaction.objects.filter(
        user=user,
        transaction_type='expense',
        date__gte=first_day,
        date__lte=today,
        category__isnull=False
    ).values('category__name', 'category__color').annotate(
        total=Sum('amount')
    ).order_by('-total')[:5]
    
    return Response({
        'total_balance': float(total_balance),
        'monthly_income': float(monthly_income),
        'monthly_expense': float(monthly_expense),
        'monthly_net': float(monthly_income - monthly_expense),
        'account_count': account_count,
        'active_goals': active_goals,
        'recent_transactions': transaction_serializer.data,
        'expense_by_category': list(expense_by_category)
    })