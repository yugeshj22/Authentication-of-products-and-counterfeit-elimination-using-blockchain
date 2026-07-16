# The above classes define models for a Django application representing users, brands, products,
# orders, and payments with various fields and relationships.
from django.db import models

class User(models.Model):
    id = models.IntegerField(auto_created=True, primary_key=True)
    username = models.CharField(max_length=255,default='')
    address = models.CharField(max_length=512,default='')
    password = models.CharField(max_length=1000)
    phone = models.CharField(max_length=15,default='')
    email = models.CharField(max_length=100,default='')

class Brand(models.Model):
    id = models.IntegerField(auto_created=True, primary_key=True)
    logo = models.ImageField(upload_to='brands/', blank=True, null=True)
    name = models.CharField(max_length=255,default='')
    address = models.CharField(max_length=512,default='')
    password = models.CharField(max_length=1000)
    phone = models.CharField(max_length=15,default='')
    email = models.CharField(max_length=100,default='')


class Product(models.Model):
    CATEGORY_CHOICES = [
        ('Electronics', 'Electronics'),
        ('Clothing', 'Clothing'),
        ('Food', 'Food'),
        ('Accessories', 'Accessories'),
        ('Other', 'Other'),
    ]

    name = models.CharField(max_length=255)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    barcode = models.CharField(max_length=255, unique=True)
    barcode_image = models.ImageField(upload_to='product_barcodes/', blank=True, null=True)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='Other')
    expiry_date = models.DateField(null=True, blank=True)
    quantity = models.PositiveIntegerField(default=0)
    product_image = models.ImageField(upload_to='product_images/', blank=True, null=True)  # Project image field
    brand = models.ForeignKey('Brand', on_delete=models.CASCADE, related_name='products')
    created_at = models.DateTimeField(auto_now_add=True)


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    shipping_address = models.TextField()
    phone_number = models.CharField(max_length=15)
    created_at = models.DateTimeField(auto_now_add=True)


class Payment(models.Model):
    PAYMENT_CHOICES = [
        ('upi', 'UPI'),
        ('cash_on_delivery', 'Cash on Delivery'),
        ('credit_card', 'Credit Card'),
        ('debit_card', 'Debit Card'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    method = models.CharField(max_length=20, choices=PAYMENT_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, default='pending')
    payment_date = models.DateTimeField(auto_now_add=True)

    upi_id = models.CharField(max_length=100, blank=True, null=True)

    cardholder = models.CharField(max_length=16, blank=True, null=True)
    card_details = models.CharField(max_length=16, blank=True, null=True)
    cvv = models.CharField(max_length=3, blank=True, null=True)
    expiry = models.DateField(blank=True, null=True)
