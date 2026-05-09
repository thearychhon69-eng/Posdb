from django.db import models
from django.contrib.auth.models import User

# 1. Model សម្រាប់ផលិតផល (Product)
class Product(models.Model):
    CATEGORY_CHOICES = [
        ('food',         'អាហារ និងភេសជ្ជៈ'),
        ('electronics', 'អេឡិចត្រូនិក'),
        ('clothing',    'សម្លៀកបំពាក់'),
        ('household',   'គ្រឿងសង្ហារឹម'),
        ('other',        'ផ្សេងៗ'),
    ]

    name       = models.CharField(max_length=200)
    category   = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    price      = models.DecimalField(max_digits=8, decimal_places=2)
    stock      = models.PositiveIntegerField(default=0)
    barcode    = models.CharField(max_length=50, unique=True, blank=True, null=True)
    is_active  = models.BooleanField(default=True)
    
    # --- ផ្នែកបន្ថែមសម្រាប់ Bonus Challenge ---
    image       = models.ImageField(upload_to='products/', blank=True, null=True) 
    description = models.TextField(blank=True, null=True) 

    def __str__(self):
        return f"{self.name} — ${self.price}"

    class Meta:
        ordering = ['name']


# 2. Model សម្រាប់ក្បាលវិក្កយបត្រ (Order)
class Order(models.Model):
    STATUS_CHOICES = [
        ('open',      'បានបើក'),
        ('paid',      'បានបង់'),
        ('refunded',  'បានសង'),
        ('cancelled', 'បានលុបចោល'),
    ]

    cashier = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='orders'
    )
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    created_at  = models.DateTimeField(auto_now_add=True)
    notes       = models.TextField(blank=True)
    
    # --- ផ្នែកដែលបានបន្ថែមថ្មីសម្រាប់ Discount ---
    discount    = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)

    @property
    def sub_total(self):
        """គណនាតម្លៃសរុបមុនដក Discount"""
        # ប្រើ Decimal(0) ដើម្បីការពារ Error ពេលបូកដកលេខ
        from decimal import Decimal
        return sum((item.subtotal for item in self.items.all()), Decimal('0.00'))

    @property
    def total(self):
        """គណនាតម្លៃសរុបចុងក្រោយ (ដក Discount រួច)"""
        return self.sub_total - self.discount

    def mark_as_paid(self):
        """
        ចំណាំ៖ ក្នុង View របស់អ្នក (add_item) មានការដកស្តុកពេលបន្ថែម Item រួចហើយ។
        ប្រសិនបើអ្នកចង់ឱ្យវាដកស្តុកតែពេលចុច 'បង់ប្រាក់' ទេ អ្នកអាចប្រើ Function នេះ។
        """
        if self.status != 'paid':
            self.status = 'paid'
            self.save()

    def __str__(self):
        return f"ការបញ្ជាទិញ #{self.pk} [{self.status.upper()}]"

    class Meta:
        ordering = ['-created_at']


# 3. Model សម្រាប់ទំនិញក្នុងវិក្កយបត្រ (OrderItem)
class OrderItem(models.Model):
    order       = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product     = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity    = models.PositiveIntegerField(default=1)
    unit_price  = models.DecimalField(max_digits=8, decimal_places=2)

    @property
    def subtotal(self):
        return self.unit_price * self.quantity

    def __str__(self):
        return f"{self.quantity} × {self.product.name}"