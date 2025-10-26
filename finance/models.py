from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from decimal import Decimal

class Account(models.Model):
    ACCOUNT_TYPES = [
        ('checking', 'Checking'),
        ('savings', 'Savings'),
        ('credit', 'Credit Card'),
        ('investment', 'Investment'),
        ('cash', 'Cash'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='accounts')
    name = models.CharField(max_length=100)
    account_type = models.CharField(max_length=20, choices=ACCOUNT_TYPES)
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    currency = models.CharField(max_length=3, default='USD')
    color = models.CharField(max_length=7, default='#3b82f6')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.user.username})"


class Category(models.Model):
    CATEGORY_TYPES = [
        ('income', 'Income'),
        ('expense', 'Expense'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='categories')
    name = models.CharField(max_length=50)
    category_type = models.CharField(max_length=10, choices=CATEGORY_TYPES)
    icon = models.CharField(max_length=50, default='tag')
    color = models.CharField(max_length=7, default='#6366f1')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Categories'
    
    def __str__(self):
        return f"{self.name} ({self.category_type})"


class Transaction(models.Model):
    TRANSACTION_TYPES = [
        ('income', 'Income'),
        ('expense', 'Expense'),
        ('transfer', 'Transfer'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='transactions')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='transactions')
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    description = models.CharField(max_length=200)
    date = models.DateField()
    notes = models.TextField(blank=True)
    to_account = models.ForeignKey(Account, on_delete=models.CASCADE, null=True, blank=True, related_name='transfers_received')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-date', '-created_at']
    
    def __str__(self):
        return f"{self.transaction_type}: {self.amount} on {self.date}"
    
    def save(self, *args, **kwargs):
        is_new = self.pk is None
        old_instance = None if is_new else Transaction.objects.get(pk=self.pk)
        
        super().save(*args, **kwargs)
        
        # Update account balances
        if is_new:
            if self.transaction_type == 'income':
                self.account.balance += self.amount
                self.account.save()
            elif self.transaction_type == 'expense':
                self.account.balance -= self.amount
                self.account.save()
            elif self.transaction_type == 'transfer' and self.to_account:
                self.account.balance -= self.amount
                self.to_account.balance += self.amount
                self.account.save()
                self.to_account.save()
        else:
            # Handle updates
            if old_instance.transaction_type == 'income':
                old_instance.account.balance -= old_instance.amount
                old_instance.account.save()
            elif old_instance.transaction_type == 'expense':
                old_instance.account.balance += old_instance.amount
                old_instance.account.save()
            elif old_instance.transaction_type == 'transfer' and old_instance.to_account:
                old_instance.account.balance += old_instance.amount
                old_instance.to_account.balance -= old_instance.amount
                old_instance.account.save()
                old_instance.to_account.save()
            
            # Apply new transaction
            if self.transaction_type == 'income':
                self.account.balance += self.amount
                self.account.save()
            elif self.transaction_type == 'expense':
                self.account.balance -= self.amount
                self.account.save()
            elif self.transaction_type == 'transfer' and self.to_account:
                self.account.balance -= self.amount
                self.to_account.balance += self.amount
                self.account.save()
                self.to_account.save()
    
    def delete(self, *args, **kwargs):
        if self.transaction_type == 'income':
            self.account.balance -= self.amount
            self.account.save()
        elif self.transaction_type == 'expense':
            self.account.balance += self.amount
            self.account.save()
        elif self.transaction_type == 'transfer' and self.to_account:
            self.account.balance += self.amount
            self.to_account.balance -= self.amount
            self.account.save()
            self.to_account.save()
        
        super().delete(*args, **kwargs)


class Budget(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='budgets')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='budgets')
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    period = models.CharField(max_length=20, choices=[
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    ], default='monthly')
    start_date = models.DateField()
    end_date = models.DateField()
    alert_threshold = models.IntegerField(default=80, help_text="Alert when spending reaches this percentage")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.category.name} - {self.amount} ({self.period})"
    
    def get_spent_amount(self):
        from django.db.models import Sum
        spent = Transaction.objects.filter(
            user=self.user,
            category=self.category,
            transaction_type='expense',
            date__gte=self.start_date,
            date__lte=self.end_date
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
        return spent
    
    def get_percentage_used(self):
        spent = self.get_spent_amount()
        if self.amount > 0:
            return float((spent / self.amount) * 100)
        return 0


class Goal(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='goals')
    name = models.CharField(max_length=100)
    target_amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    current_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    target_date = models.DateField()
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default='target')
    color = models.CharField(max_length=7, default='#10b981')
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.current_amount}/{self.target_amount}"
    
    def get_percentage_complete(self):
        if self.target_amount > 0:
            return float((self.current_amount / self.target_amount) * 100)
        return 0
    
    def get_remaining_amount(self):
        return self.target_amount - self.current_amount