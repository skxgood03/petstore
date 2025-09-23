from django.urls import path, include
from . import views

urlpatterns = [
    # 用户认证相关
    path('auth/register/', views.UserRegistrationView.as_view(), name='user-register'),
    path('auth/login/', views.UserLoginView.as_view(), name='user-login'),
    path('auth/logout/', views.UserLogoutView.as_view(), name='user-logout'),
    path('auth/profile/', views.UserProfileView.as_view(), name='user-profile'),
    path('auth/change-password/', views.ChangePasswordView.as_view(), name='change-password'),
    
    # 商品相关
    path('categories/', views.CategoryListView.as_view(), name='category-list'),
    path('categories/<int:parent_id>/subcategories/', views.SubCategoryListView.as_view(), name='subcategory-list'),
    path('products/', views.ProductListView.as_view(), name='product-list'),
    path('products/search/', views.ProductSearchView.as_view(), name='product-search'),
    path('products/<int:pk>/', views.ProductDetailView.as_view(), name='product-detail'),
    path('products/featured/', views.FeaturedProductsView.as_view(), name='featured-products'),
    
    # 收货地址相关
    path('addresses/', views.AddressListCreateView.as_view(), name='address-list-create'),
    path('addresses/<int:pk>/', views.AddressDetailView.as_view(), name='address-detail'),
    
    # 购物车相关
    path('cart/', views.CartListView.as_view(), name='cart-list'),
    path('cart/add/', views.CartCreateView.as_view(), name='cart-add'),
    path('cart/<int:pk>/', views.CartUpdateView.as_view(), name='cart-update'),
    path('cart/<int:pk>/delete/', views.CartDeleteView.as_view(), name='cart-delete'),
    path('cart/clear/', views.clear_cart, name='cart-clear'),
    
    # 订单相关
    path('orders/', views.OrderListView.as_view(), name='order-list'),
    path('orders/stats/', views.order_stats, name='order-stats'),
    path('orders/<int:pk>/', views.OrderDetailView.as_view(), name='order-detail'),
    path('orders/create/', views.CreateOrderView.as_view(), name='order-create'),
    path('orders/<int:order_id>/pay/', views.order_pay, name='order-pay'),
    path('orders/<int:order_id>/payment-info/', views.order_payment_info, name='payment-info'),
    path('orders/<int:order_id>/simulate-payment/', views.order_simulate_payment, name='simulate-payment'),
    path('orders/<int:order_id>/cancel/', views.cancel_order, name='order-cancel'),
    path('orders/<int:order_id>/confirm/', views.confirm_order, name='order-confirm'),
    path('orders/<int:order_id>/request-refund/', views.request_refund, name='order-request-refund'),
    
    # 商品评价相关
    path('reviews/', views.ReviewListView.as_view(), name='review-list'),
    path('reviews/create/', views.CreateReviewView.as_view(), name='review-create'),
    
    # 首页相关
    path('banners/', views.BannerListView.as_view(), name='banner-list'),
    
    # 浏览历史相关
    path('browse-history/', views.BrowseHistoryListView.as_view(), name='browse-history-list'),
    path('browse-history/clear/', views.clear_browse_history, name='browse-history-clear'),
    
    # 疫苗证明相关
    path('products/<int:product_id>/vaccines/', views.VaccineCertificateListView.as_view(), name='vaccine-list'),
    path('products/<int:product_id>/vaccines-info/', views.product_with_vaccines, name='product-vaccines-info'),
    path('vaccines/create/', views.VaccineCertificateCreateView.as_view(), name='vaccine-create'),
    path('vaccines/<int:pk>/', views.VaccineCertificateDetailView.as_view(), name='vaccine-detail'),
    path('vaccines/<int:vaccine_id>/toggle-status/', views.toggle_vaccine_status, name='vaccine-toggle-status'),
    
    # 后台管理
    path('admin/', include('petstore.admin_urls')),
]
