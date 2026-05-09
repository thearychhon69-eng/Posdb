from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Product, Order, OrderItem
from .forms import OrderItemForm
from django.db.models import Sum

# 1. បង្ហាញបញ្ជីផលិតផល
@login_required
def product_list(request):
    products = Product.objects.filter(is_active=True)
    return render(request, 'sales/product_list.html', {'products': products})

# 2. បង្ហាញព័ត៌មានលម្អិតផលិតផល
@login_required
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'sales/product_detail.html', {'product': product})

# 3. បង្ហាញប្រវត្តិវិក្កយបត្រ (Orders) ទាំងអស់
@login_required
def order_list(request):
    orders = Order.objects.all().order_by('-created_at')
    return render(request, 'sales/order_list.html', {'orders': orders})

# [ភារកិច្ចទី ៣]៖ View សម្រាប់បង្ហាញតែវិក្កយបត្ររបស់ User ផ្ទាល់
@login_required
def my_orders(request):
    orders = Order.objects.filter(cashier=request.user).order_by('-created_at')
    return render(request, 'sales/order_list.html', {'orders': orders})

# 4. បង្កើតវិក្កយបត្រថ្មី
@login_required
def create_order(request):
    order = Order.objects.create(cashier=request.user, status='open')
    return redirect('add_item', pk=order.pk)

# 5. បន្ថែមទំនិញចូលវិក្កយបត្រ និងការបង់ប្រាក់
@login_required
def add_item(request, pk):
    order = get_object_or_404(Order, pk=pk)
    items = order.items.select_related('product')

    # បង្ការការកែប្រែវិក្កយបត្រដែលបិទរួច
    if order.status != 'open':
        return render(request, 'sales/add_item.html', {
            'order': order,
            'items': items,
            'error_message': f"វិក្កយបត្រនេះស្ថិតក្នុងស្ថានភាព {order.get_status_display()} មិនអាចកែប្រែបានឡើយ។"
        })

    if request.method == 'POST':
        # បោះបង់ការបញ្ជាទិញ
        if 'cancel_order' in request.POST:
            order.status = 'cancelled'
            order.save()
            return redirect('order_list')

        # បញ្ជាក់ការបង់ប្រាក់
        if 'mark_paid' in request.POST:
            order.mark_as_paid()
            return redirect('order_list')

        # --- ផ្នែកបច្ចុប្បន្នភាពការបញ្ចុះតម្លៃ (Update Discount) ---
        if 'update_discount' in request.POST:
            discount_amount = request.POST.get('discount_amount', 0)
            order.discount = discount_amount
            order.save()
            return redirect('add_item', pk=order.pk)

        # បន្ថែមមុខទំនិញ
        item_form = OrderItemForm(request.POST)
        if item_form.is_valid():
            item = item_form.save(commit=False)
            product = item.product
            quantity = item.quantity

            # --- [ឆែកបញ្ហាបញ្ចូលលេខ 0 ឬ តូចជាង 0] ---
            if quantity <= 0:
                return render(request, 'sales/add_item.html', {
                    'order': order,
                    'item_form': item_form,
                    'items': items,
                    'error_message': "កំហុស៖ សូមបញ្ចូលចំនួនទំនិញយ៉ាងហោចណាស់ 1 ឡើងទៅ!"
                })

            # --- [ឆែកបញ្ហាស្តុកអស់ ឬ មិនគ្រប់គ្រាន់] ---
            if product.stock <= 0:
                return render(request, 'sales/add_item.html', {
                    'order': order,
                    'item_form': item_form,
                    'items': items,
                    'error_message': f"កំហុស៖ ទំនិញ '{product.name}' បានអស់ពីស្តុកហើយ (Out of Stock)!"
                })
            
            if product.stock < quantity:
                return render(request, 'sales/add_item.html', {
                    'order': order,
                    'item_form': item_form,
                    'items': items,
                    'error_message': f"កំហុស៖ ទំនិញ '{product.name}' មិនមានស្តុកគ្រប់គ្រាន់ទេ! (ក្នុងស្តុកមានត្រឹមតែ {product.stock})"
                })

            item.order = order
            item.unit_price = product.price
            item.save()

            # ដកស្តុកផលិតផល
            product.stock -= quantity
            product.save()

            return redirect('add_item', pk=order.pk)
    else:
        item_form = OrderItemForm()

    return render(request, 'sales/add_item.html', {
        'order': order,
        'item_form': item_form,
        'items': items,
    })

# 8. [បន្ថែមថ្មី]៖ លុបទំនិញចេញពីវិក្កយបត្រ (និងបូកស្តុកចូលវិញ)
@login_required
def delete_item(request, item_pk):
    item = get_object_or_404(OrderItem, pk=item_pk)
    order_pk = item.order.pk
    
    product = item.product
    product.stock += item.quantity
    product.save()
    
    item.delete()
    return redirect('add_item', pk=order_pk)

# 6. របាយការណ៍លក់សរុប
@login_required
def sales_report(request):
    if request.user.is_superuser:
        paid_orders = Order.objects.filter(status='paid')
    else:
        paid_orders = Order.objects.filter(status='paid', cashier=request.user)

    grand_total = sum(order.total for order in paid_orders)
    total_sales_count = paid_orders.count()
    
    return render(request, 'sales/sales_report.html', {
        'orders': paid_orders,
        'grand_total': grand_total,
        'total_sales_count': total_sales_count,
    })

# 7. ការបោះពុម្ពវិក្កយបត្រ (Print Receipt)
@login_required
def print_receipt(request, pk):
    order = get_object_or_404(Order, pk=pk)
    return render(request, 'sales/print_receipt.html', {'order': order})