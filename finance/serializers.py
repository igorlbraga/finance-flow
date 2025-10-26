from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Account, Category, Transaction, Budget, Goal

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']

class AccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = ['id', 'name', 'account_type', 'balance', 'currency', 'color', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['balance', 'created_at', 'updated_at']

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'category_type', 'icon', 'color', 'created_at']
        read_only_fields = ['created_at']

class TransactionSerializer(serializers.ModelSerializer):
    account_name = serializers.CharField(source='account.name', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True, allow_null=True)
    to_account_name = serializers.CharField(source='to_account.name', read_only=True, allow_null=True)
    
    class Meta:
        model = Transaction
        fields = ['id', 'account', 'account_name', 'category', 'category_name', 
                  'transaction_type', 'amount', 'description', 'date', 'notes', 
                  'to_account', 'to_account_name', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']
    
    def validate(self, data):
        if data.get('transaction_type') == 'transfer' and not data.get('to_account'):
            raise serializers.ValidationError("Transfer transactions must have a destination account.")
        if data.get('transaction_type') == 'transfer' and data.get('account') == data.get('to_account'):
            raise serializers.ValidationError("Cannot transfer to the same account.")
        return data

class BudgetSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    spent_amount = serializers.SerializerMethodField()
    percentage_used = serializers.SerializerMethodField()
    remaining_amount = serializers.SerializerMethodField()
    
    class Meta:
        model = Budget
        fields = ['id', 'category', 'category_name', 'amount', 'period', 
                  'start_date', 'end_date', 'alert_threshold', 'is_active',
                  'spent_amount', 'percentage_used', 'remaining_amount',
                  'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']
    
    def get_spent_amount(self, obj):
        return float(obj.get_spent_amount())
    
    def get_percentage_used(self, obj):
        return obj.get_percentage_used()
    
    def get_remaining_amount(self, obj):
        return float(obj.amount - obj.get_spent_amount())

class GoalSerializer(serializers.ModelSerializer):
    percentage_complete = serializers.SerializerMethodField()
    remaining_amount = serializers.SerializerMethodField()
    
    class Meta:
        model = Goal
        fields = ['id', 'name', 'target_amount', 'current_amount', 'target_date',
                  'description', 'icon', 'color', 'is_completed', 
                  'percentage_complete', 'remaining_amount',
                  'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']
    
    def get_percentage_complete(self, obj):
        return obj.get_percentage_complete()
    
    def get_remaining_amount(self, obj):
        return float(obj.get_remaining_amount())