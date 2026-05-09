from django.urls import path
from . import views

urlpatterns = [
    # ── Part 1: Product Views ──────────────────────────────────
    path('products/',             views.product_list,   name='product_list'),
    path('products/<int:pk>/',     views.product_detail, name='product_detail'),
    
    # ── Part 2: Order & POS Views ──────────────────────────────
    path('orders/',                views.order_list,     name='order_list'),
    path('orders/my/',             views.my_orders,      name='my_orders'), # បន្ថែមសម្រាប់ភារកិច្ចទី ៣
    path('orders/new/',            views.create_order,   name='create_order'),
    path('orders/<int:pk>/items/', views.add_item,       name='add_item'),

    # ── [បន្ថែមថ្មី]៖ សម្រាប់មុខងារលុបទំនិញចេញពីវិក្កយបត្រ ──
    path('items/<int:item_pk>/delete/', views.delete_item, name='delete_item'),

    # ── Part 3: Reports & Receipts ─────────────────────────────
    path('report/',                views.sales_report,   name='sales_report'),
    path('orders/<int:pk>/print/', views.print_receipt,  name='print_receipt'),
]