from django.shortcuts import render,redirect,get_object_or_404
from .models import*
from django.contrib import messages
from django.core.files.base import ContentFile
from io import BytesIO
from .models import Product
import barcode
from barcode.writer import ImageWriter
from django.http import JsonResponse
from app.logic import*
import cv2
import numpy as np
import zxingcpp as zxing

def landing_page(request):
    return render(request,'homepage/landing_page.html')

def admin_dashboard(request):
    total_products = Product.objects.count()
    total_orders = Order.objects.count() 
    total_brands=Brand.objects.count()
    total_users = User.objects.count()

    context = {
        'total_products': total_products,
        'total_orders':total_orders,
        'total_brands':total_brands,
        'total_users':total_users,
    }
    return render(request,'admin1/admin_dashboard.html',context)

def admin_login(request):
    if request.method == 'POST':
        username=request.POST.get("username","")
        password=request.POST.get("password","")

        if username == 'admin' and password == 'admin':
            return redirect("admin_dashboard")
        messages.error(request,"Invalid Username and Password")
        return render(request,"admin1/admin_login.html")
    return render(request,'admin1/admin_login.html')

def user_dashboard(request):
    total_products = Product.objects.count()
    total_orders = Order.objects.count() 
    total_brands=Brand.objects.count()


    context = {
        'total_products': total_products,
        'total_orders':total_orders,
        'total_brands':total_brands,

    }

    return render(request, 'user/user_dashboard.html', context)

def user_login(request):
    if request.method == "POST":
        username = request.POST.get("username", "")
        password = request.POST.get("password", "")

        user = User.objects.filter(username=username).first()

        if user:
            if user.password == password:
                request.session['user_id'] = user.id
                request.session['user_username'] = user.username
                return redirect('user_dashboard')
            else:
                messages.error(request, "Incorrect password")
        else:
            messages.error(request, "Invalid login credentials")

    return render(request, 'user/user_login.html')

def user_register(request):
    if request.method == "POST":
        username = request.POST.get("username", "")
        password = request.POST.get("password", "")
        email = request.POST.get("email", "")
        phone = request.POST.get("phone", "")
        address = request.POST.get("address", "")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists. Please try with another email.")
            return redirect('user_signup') 
        
        user = User(
            username=username,
            email=email,
            password=password,
            phone=phone,
            address=address,
        )
        user.save() 

        messages.success(request, "Account created successfully!")
        return redirect('user_login') 
    
    return render(request, "user/user_register.html")

def add_brand(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        address = request.POST.get('address')
        password = request.POST.get('password')
        phone = request.POST.get('phone')
        email = request.POST.get('email')  
        logo=request.FILES.get('logo')

        brand = Brand(
            name=name,
            address=address,
            logo=logo,
            password='123',
            phone=phone,
            email=email,
        )
        brand.save() 

        messages.success(request, 'Brand added successfully.')
        return redirect('add_brand')
    
    return render(request, 'admin1/add_brand.html')

def brand_login(request):
    if request.method == "POST":
        name = request.POST.get("name", "")
        password = request.POST.get("password", "")
        brand = Brand.objects.filter(name=name, password=password).first()

        if brand:
            request.session['brand_id'] = brand.id
            request.session['brand_name'] = brand.name
            msg = f"Welcome, {brand.name}"
            return render(request,"brand/brand_dashboard.html",context={
                    "msg": msg,
                    "id": brand.id,
                },
            )
        else:
            return render(
                request, "brand/brand_login.html", context={"msg": "Invalid login"}
            )
    return render(request, "brand/brand_login.html")
    
from django.db.models import Sum 

def brand_dashboard(request):
    user = request.session.get('user_id')
    
    total_products = Product.objects.count() 
    total_orders = Order.objects.count() 
    
    total_payments = Payment.objects.filter(user_id=user).aggregate(total=models.Sum('amount'))['total'] or 0

    fake_products_count = Product.objects.filter(category="Fake").count()

    print(f"User ID: {user}, Total Payments: {total_payments}")

    context = {
        'total_products': total_products,
        'total_orders': total_orders,
        'total_payments': total_payments,
        'fake_products_count': fake_products_count,
        'user':user,
    }
    return render(request, 'brand/brand_dashboard.html', context)
    
def view_brand(request):
    brands=Brand.objects.all()
    return render(request,'admin1/view_brand.html',{'brands':brands})

def edit_brand(request, brand_id):
    brand = get_object_or_404(Brand, id=brand_id)
    if request.method == "POST":
        brand.name    = request.POST['name']
        brand.address = request.POST['address']
        brand.phone   = request.POST['phone']
        brand.email   = request.POST['email']
        if request.FILES.get('logo'):
            brand.logo = request.FILES['logo']
        brand.save()
        return redirect('view_brand')
    return redirect('view_brand')

def delete_brand(request, brand_id):
    brand = get_object_or_404(Brand, id=brand_id)
    if request.method == "POST": 
        brand.delete()
        return redirect('view_brand')
    return redirect('view_brand')

def add_products(request):
    brand_id = request.session.get('brand_id')
    brand = get_object_or_404(Brand, id=brand_id)
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        price = request.POST.get('price')
        barcode_value = request.POST.get('barcode')
        category = request.POST.get('category', 'Other') 
        expiry_date = request.POST.get('expiry_date') 
        quantity = int(request.POST.get('quantity', 0)) 
        product_image = request.FILES.get('product_image') 

        product = Product(
            name=name,
            description=description,
            price=price,
            barcode=barcode_value,
            category=category,
            expiry_date=expiry_date,
            quantity=quantity,
            brand=brand,
            product_image=product_image,
        )

        barcode_image = generate_barcode(barcode_value) 
        product.barcode_image.save(f'{barcode_value}.png', barcode_image) 
        product.save()

        messages.success(request, 'Product added successfully!')
        return redirect('brand_dashboard')

    return render(request, 'brand/add_products.html')

def generate_barcode(barcode_value):
    code128 = barcode.get_barcode_class('code128')
    barcode_instance = code128(barcode_value, writer=ImageWriter())
    barcode_image = BytesIO()
    barcode_instance.write(barcode_image)
    barcode_image.seek(0)
    content_file = ContentFile(barcode_image.read())
    file_name = f'{barcode_value}.png'
    return content_file

def view_products(request):
    brand_id = request.session.get('brand_id')  
    products = Product.objects.filter(brand_id=brand_id)
    return render(request, 'brand/view_products.html', {'products': products})


def upload_barcode(request):
    product = None  # This will hold the found product (or None)

    if request.method == 'POST' and request.FILES.get('barcode_image'):
        file = request.FILES['barcode_image']

        try:
            img_bytes = file.read()
            nparr = np.frombuffer(img_bytes, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

            if image is None:
                messages.error(request, "Invalid or corrupted image file.")
            else:
                results = zxing.read_barcodes(image)

                if results:
                    barcode_value = results[0].text.strip()
                    print(f"Scanned Barcode: {barcode_value}")

                    product = Product.objects.filter(barcode__iexact=barcode_value).first()

                    if product:
                        messages.success(request, f"Product found: {product.name}")
                    else:
                        messages.error(request, f"No product found with barcode: {barcode_value}")
                else:
                    messages.error(request, "Fake barcode are generated please try with original")

        except Exception as e:
            messages.error(request, f"Processing error: {str(e)}")
            print("Error:", e)

    return render(request, 'user/upload_barcode.html', {
        'product': product
    })

def view_product_details(request):
    product = Product.objects.all()
    return render(request, 'user/view_product_details.html', {'product': product})



def add_to_cart(request):
    product_id = request.POST.get("product_id")
    qty = int(request.POST.get("quantity", 1))  

    product = get_object_or_404(Product, id=product_id)

    cart = request.session.get("cart", {})

    price = float(product.price) 
    quantity = int(qty)

    if product_id in cart:
        cart[product_id]["quantity"] += quantity
    else:
        cart[product_id] = {
            "name": product.name,
            "price": price,
            "image": product.product_image.url if product.product_image else "",
            "quantity": quantity,
        }

    request.session["cart"] = cart
    request.session.modified = True

    total_items = sum(item["quantity"] for item in cart.values())
    total_price = sum(item["price"] * item["quantity"] for item in cart.values())

    return JsonResponse({
        "success": True,
        "message": f"{quantity} × {product.name} added to cart!",
        "total_items": total_items,
        "total_price": total_price,
    })


# def view_cart(request):
#     cart = request.session.get("cart", {})
#     items = []
#     total = 0

#     for product_id, data in cart.items():
#         try:
#             prod = Product.objects.get(id=product_id)
#             price = float(data["price"])  # Product price
#             quantity = int(data["quantity"])  # Product quantity
#             line_total = price * quantity  # Line total = price * quantity
#             total += line_total  # Add line total to overall total

#             items.append({
#                 "product": prod,
#                 "quantity": quantity,
#                 "line_total": line_total,  # Store line total in items
#             })
#         except Product.DoesNotExist:
#             del cart[product_id]  # Remove product from cart if it no longer exists

#     request.session["cart"] = cart  # Save updated cart to session
#     request.session.modified = True  # Mark session as modified

#     return render(request, "user/view_cart.html", {
#         "cart_items": items,
#         "total": total,  # Total amount from line totals
#         "cart_empty": len(items) == 0,  # Check if cart is empty
#     })

def view_cart(request):
    cart = request.session.get("cart", {})
    items = []
    total = 0

    for product_id, data in cart.items():
        try:
            prod = Product.objects.get(id=product_id)
            price = float(data["price"])  # Product price
            quantity = int(data["quantity"])  # Product quantity
            line_total = price * quantity  # Line total = price * quantity
            total += line_total  # Add line total to overall total

            items.append({
                "product": prod,
                "quantity": quantity,
                "line_total": line_total,  # Store line total in items
            })
        except Product.DoesNotExist:
            del cart[product_id]  # Remove product from cart if it no longer exists

    request.session["cart"] = cart  # Save updated cart to session
    request.session.modified = True  # Mark session as modified

    return render(request, "user/view_cart.html", {
        "cart_items": items,
        "total": total,  # Total amount from line totals
        "cart_empty": len(items) == 0,  # Check if cart is empty
    })


def update_cart(request):
    product_id = request.POST.get('product_id')
    new_quantity = int(request.POST.get('quantity'))  # Make sure it's an integer
    
    # Ensure that the cart exists
    cart = request.session.get("cart", {})

    if product_id in cart:
        # Update the quantity in the cart
        cart[product_id]['quantity'] = new_quantity
        
        # Recalculate the line total based on the new quantity
        product_price = float(cart[product_id]['price'])  # Get the product's price
        cart[product_id]['line_total'] = product_price * new_quantity  # Recalculate the line total

    request.session["cart"] = cart  # Save the updated cart back to the session
    request.session.modified = True  # Mark the session as modified
    
    # Recalculate the total amount for the cart after updating
    total_items = sum(item["quantity"] for item in cart.values())
    total_price = sum(item["line_total"] for item in cart.values())

    return JsonResponse({
        "success": True,
        "message": f"{new_quantity} × {cart[product_id]['name']} updated in cart!",
        "total_items": total_items,
        "total_price": total_price,
    })


def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        del cart[str(product_id)]

    request.session['cart'] = cart
    messages.success(request, "Product removed from your cart!")
    return redirect('view_cart')


# def order_details(request):
#     cart = request.session.get("cart", {})
#     items = []
#     total = 0

#     if not cart:
#         return redirect('add_products') 

#     for product_id, data in cart.items():
#         try:
#             prod = Product.objects.get(id=product_id)
#             line_total = data["price"] * data["quantity"]
#             total += line_total
#             items.append({
#                 "product": prod,
#                 "quantity": data["quantity"],
#                 "line_total": line_total,
#             })
#         except Product.DoesNotExist:
#             del cart[product_id] 
#     request.session["cart"] = cart
#     request.session.modified = True 

#     user_id = request.session.get('user_id')
#     if not user_id:
#         return redirect('user_login')  

#     user = get_object_or_404(User, id=user_id)  
#     brand_id = request.session.get('brand_id')
#     brand = get_object_or_404(Brand, id=brand_id)  

#     if request.method == 'POST':
#         address = request.POST.get('address')
#         phone_number = request.POST.get('phone_number') 

#         if not address or not phone_number:
#             return render(request, "user/order_details.html", {
#                 "cart_items": items,
#                 "total": total,
#                 "error_message": "Please provide both shipping address and phone number."
#             })

#         order = Order.objects.create(
#             total_amount=total,
#             shipping_address=address,
#             phone_number=phone_number,
#             user=user,
#             brand=brand,
#         )

#         request.session['cart'] = {} 

#         return redirect('payment', order_id=order.id)  
#     return render(request, "user/order_details.html", {
#         "cart_items": items,
#         "total": total,
#     })

# def order_details(request):
#     cart = request.session.get("cart", {})
#     items = []
#     total = 0

#     if not cart:
#         return redirect('add_products')

#     for product_id, data in cart.items():
#         try:
#             prod = Product.objects.get(id=product_id)

#             price = float(data["price"])
#             quantity = int(data["quantity"])
#             line_total = price * quantity

#             total += line_total

#             items.append({
#                 "product": prod,
#                 "quantity": quantity,
#                 "line_total": line_total,
#             })

#         except Product.DoesNotExist:
#             del cart[product_id]

#     request.session["cart"] = cart
#     request.session.modified = True

#     user_id = request.session.get('user_id')
#     if not user_id:
#         return redirect('user_login')

#     user = get_object_or_404(User, id=user_id)

#     brand_id = request.session.get('brand_id')
#     brand = get_object_or_404(Brand, id=brand_id)

#     if request.method == 'POST':
#         address = request.POST.get('address')
#         phone_number = request.POST.get('phone_number')

#         if not address or not phone_number:
#             return render(request, "user/order_details.html", {
#                 "cart_items": items,
#                 "total": total,
#                 "error_message": "Please provide both shipping address and phone number."
#             })

#         order = Order.objects.create(
#             total_amount=total,
#             shipping_address=address,
#             phone_number=phone_number,
#             user=user,
#             brand=brand,
#         )

#         request.session['cart'] = {}

#         return redirect('payment', order_id=order.id)

#     return render(request, "user/order_details.html", {
#         "cart_items": items,
#         "total": total,
#     })

def order_details(request):
    cart = request.session.get("cart", {})
    items = []
    total = 0

    if not cart:
        return redirect('add_products')

    for product_id, data in cart.items():
        try:
            prod = Product.objects.get(id=product_id)

            price = float(data["price"])
            quantity = int(data["quantity"])
            line_total = price * quantity

            total += line_total

            items.append({
                "product": prod,
                "quantity": quantity,
                "line_total": line_total,
            })

        except Product.DoesNotExist:
            del cart[product_id]

    request.session["cart"] = cart
    request.session.modified = True

    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('user_login')

    user = get_object_or_404(User, id=user_id)

    brand_id = request.session.get('brand_id')
    brand = get_object_or_404(Brand, id=brand_id)

    # Calculate amounts
    shipping = 0
    tax = total * 0.01
    grand_total = total + tax + shipping

    if request.method == 'POST':
        address = request.POST.get('address')
        phone_number = request.POST.get('phone_number')

        if not address or not phone_number:
            return render(request, "user/order_details.html", {
                "cart_items": items,
                "total": total,
                "shipping": shipping,
                "tax": tax,
                "grand_total": grand_total,
                "error_message": "Please provide both shipping address and phone number."
            })

        order = Order.objects.create(
            total_amount=grand_total,
            shipping_address=address,
            phone_number=phone_number,
            user=user,
            brand=brand,
        )

        request.session['cart'] = {}

        return redirect('payment', order_id=order.id)

    return render(request, "user/order_details.html", {
        "cart_items": items,
        "total": total,
        "shipping": shipping,
        "tax": tax,
        "grand_total": grand_total,
    })

def order_confirmation(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    payment = retriveData()
    print(payment)
    if not hasattr(order, 'order_date') or order.order_date is None:
        order.order_date = timezone.now()
    for payment_item in payment:
        if 'payment_date' in payment_item:
            try:
                payment_item['payment_date'] = datetime.fromisoformat(payment_item['payment_date'])
            except ValueError:
                payment_item['payment_date'] = None 

    return render(request, "user/order_confirmation.html", {
        "order": order,
        "payment": payment,
    })

from django.utils import timezone

def payment(request, order_id):
    order = Order.objects.get(id=order_id)
    user_id = request.session.get('user_id')
    user = User.objects.get(id=user_id)
    product = Product.objects.all()

    if request.method == 'POST':
        payment_method = request.POST.get('method')
        amount = float(order.total_amount)

        payment_data = {
            "order_id": order.id,
            "user_id": user.id,
            "user_username": user.username,
            "payment_method": payment_method,
            "amount": amount,
            "status": 'pending', 
            "payment_date": timezone.now().isoformat()
        }

        if payment_method == 'CARD':
            payment_data['status'] = 'Completed'
            payment_data['cardholder'] = request.POST.get('cardholder')
            payment_data['cvv'] = request.POST.get('cvv')
            payment_data['expiry_date'] = request.POST.get('expiry')
            payment_data['card_details'] = request.POST.get('card_details')

        elif payment_method == 'UPI':
            payment_data['status'] = 'Completed'
            payment_data['upi_id'] = request.POST.get('upi_details')

        elif payment_method == 'cash_on_delivery':
            payment_data['status'] = 'pending'

        else:
            messages.error(request, "Invalid payment method!")
            return redirect('payment', order_id=order.id)

        blockchain_status = addData(payment_data)
        print(blockchain_status)

        if blockchain_status == "Success":
            messages.success(request, "Payment processed successfully and recorded on the blockchain!")
            return redirect('order_confirmation', order_id=order.id)
        else:
            messages.error(request, f"Payment failed to be recorded on the blockchain: {blockchain_status}")
            return redirect('payment', order_id=order.id)

    return render(request, 'user/payment.html', {'order': order, 'user': user, 'product': product})


def update_payment_status(request, realId):
    try:
        payments = retriveData()
        print(payments)
        payment = None
        for p in payments:
            if p['realId'] == realId:
                payment = p
                break

        if not payment:
            messages.error(request, "Payment not found.")
            return redirect('view_payments')

        print(f"Current Payment Status: {payment['status']}") 

        if payment['payment_method'] == 'cash_on_delivery':
            if payment['status'] == 'pending':
                payment['status'] = 'completed'
                messages.success(request, "Payment marked as completed!")
                print("Payment status updated to completed.") 
            else:
                payment['status'] = 'pending'
                messages.success(request, "Payment status reverted to pending!")
                print("Payment status reverted to pending.")
            dd = {
                'order_id': payment['order_id'],
                'user_id': payment['user_id'],
                'user_username': payment['user_username'],
                'payment_method': payment['payment_method'],
                'amount': payment['amount'],
                'status': payment['status'], 
                'payment_date': payment['payment_date'], 
                'realId': realId
            }

            update_status = updateViewPoint(realId, dd)
            print(f"Blockchain update status: {update_status}")

        return redirect('view_payments')

    except Exception as e:
        messages.error(request, f"An error occurred: {str(e)}")
        return redirect('view_payments')


def view_order(request):
    brand_id = request.session.get("brand_id")
    brand = get_object_or_404(Brand, id=brand_id)

    orders = Order.objects.all()
    products = Product.objects.all()
    
    return render(request, 'brand/view_order.html', {
        "orders": orders,
        "brand": brand,
        "products": products,
    })


def view_orders(request):
    brand_id = request.session.get("brand_id")
    brand = get_object_or_404(Brand, id=brand_id)

    orders = Order.objects.all()
    products = Product.objects.all()

    return render(request, 'user/view_orders.html', {
        "orders": orders,
        "brand": brand,
        "products": products,
    })

def view_payments(request):
    user_id = request.session.get('user_id')
    user = User.objects.get(id=user_id)
    payments = retriveData()
    print(payments)
    for payment in payments:
        if 'payment_date' in payment:
            try:
                payment['payment_date'] = datetime.fromisoformat(payment['payment_date'])
            except ValueError:
                payment['payment_date'] = None  

    return render(request, 'brand/view_payments.html', {'payments': payments, 'user': user})

from datetime import datetime

def logout(request):
    if request.method == 'POST':
        messages.success(request, "You have been logged out successfully.")
        return redirect('landing_page') 
    return redirect('landing_page')