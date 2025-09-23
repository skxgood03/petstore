from django.urls import path
from . import admin_views

urlpatterns = [
    # 统计数据
    path('stats/', admin_views.admin_stats, name='admin-stats'),
    path('recent-orders/', admin_views.admin_recent_orders, name='admin-recent-orders'),
    
    # 用户管理
    path('users/', admin_views.admin_users, name='admin-users'),
    path('users/<int:user_id>/', admin_views.admin_user_detail, name='admin-user-detail'),
    path('users/<int:user_id>/toggle-status/', admin_views.admin_toggle_user_status, name='admin-toggle-user-status'),
    
    # 订单管理
    path('orders/', admin_views.admin_orders, name='admin-orders'),
    path('orders/<int:order_id>/', admin_views.admin_order_detail, name='admin-order-detail'),
    path('orders/<int:order_id>/status/', admin_views.admin_update_order_status, name='admin-update-order-status'),
    path('orders/<int:order_id>/ship/', admin_views.admin_ship_order, name='admin-ship-order'),
    path('orders/<int:order_id>/refund/', admin_views.admin_refund_order, name='admin-refund-order'),
    
    # 商品管理
    path('products/', admin_views.admin_products, name='admin-products'),
    path('products/<int:product_id>/', admin_views.admin_product_detail, name='admin-product-detail'),
    path('products/<int:product_id>/toggle-status/', admin_views.admin_toggle_product_status, name='admin-toggle-product-status'),
    
    # 分类管理
    path('categories/', admin_views.admin_categories, name='admin-categories'),
    path('categories/<int:category_id>/', admin_views.admin_category_detail, name='admin-category-detail'),
    
    # 轮播图管理
    path('banners/', admin_views.admin_banners, name='admin-banners'),
    path('banners/<int:banner_id>/', admin_views.admin_banner_detail, name='admin-banner-detail'),
    path('banners/<int:banner_id>/toggle-status/', admin_views.admin_toggle_banner_status, name='admin-toggle-banner-status'),
    
    # 疫苗证明管理
    path('vaccine-certificates/', admin_views.admin_vaccine_certificates, name='admin-vaccine-certificates'),
    path('vaccine-certificates/<int:certificate_id>/', admin_views.admin_vaccine_certificate_detail, name='admin-vaccine-certificate-detail'),
    path('vaccine-certificates/<int:certificate_id>/toggle-status/', admin_views.admin_toggle_vaccine_certificate_status, name='admin-toggle-vaccine-certificate-status'),
    path('products/<int:product_id>/vaccine-certificates/', admin_views.admin_vaccine_certificates_by_product, name='admin-vaccine-certificates-by-product'),
]
