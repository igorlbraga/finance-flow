from django.contrib import admin
from .models import Account, Category, Transaction, Budget, Goal

@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'account_type', 'balance', 'currency', 'is_active', 'created_at']
    list_filter = ['account_type', 'is_active', 'user']
    search_fields = ['name', 'user__username']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'category_type', 'icon', 'color', 'created_at']
    list_filter = ['category_type', 'user']
    search_fields = ['name', 'user__username']

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['description', 'user', 'transaction_type', 'amount', 'account', 'category', 'date', 'created_at']
    list_filter = ['transaction_type', 'date', 'user', 'account', 'category']
    search_fields = ['description', 'notes', 'user__username']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'date'

@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ['category', 'user', 'amount', 'period', 'start_date', 'end_date', 'is_active']
    list_filter = ['period', 'is_active', 'user']
    search_fields = ['category__name', 'user__username']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Goal)
class GoalAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'target_amount', 'current_amount', 'target_date', 'is_completed']
    list_filter = ['is_completed', 'user']
    search_fields = ['name', 'description', 'user__username']
    readonly_fields = ['created_at', 'updated_at']