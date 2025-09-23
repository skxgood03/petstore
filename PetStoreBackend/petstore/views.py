from django.shortcuts import render, get_object_or_404
from django.contrib.auth import login, logout
from django.db.models import Q, F
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authtoken.models import Token
from decimal import Decimal
import uuid
import random
import string

from .models import (
    User, Category, Product, ProductImage, Address, Cart,
    Order, OrderItem, Review, Banner, BrowseHistory, VaccineCertificate
)
from .serializers import (
    UserRegistrationSerializer, UserLoginSerializer, UserProfileSerializer,
    ChangePasswordSerializer, CategorySerializer, ProductListSerializer,
    ProductDetailSerializer, AddressSerializer, CartSerializer,
    OrderSerializer, CreateOrderSerializer, ReviewSerializer,
    BannerSerializer, BrowseHistorySerializer, VaccineCertificateSerializer,
    VaccineCertificateListSerializer, ProductWithVaccinesSerializer
)


# 用户认证相关视图
@method_decorator(csrf_exempt, name='dispatch')
class UserRegistrationView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                'message': '注册成功',
                'user_id': user.id
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@method_decorator(csrf_exempt, name='dispatch')
class UserLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            login(request, user)
            
            # 创建或获取Token
            token, created = Token.objects.get_or_create(user=user)
            
            return Response({
                'message': '登录成功',
                'token': token.key,
                'user': UserProfileSerializer(user).data
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@method_decorator(csrf_exempt, name='dispatch')
class UserLogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        logout(request)
        return Response({'message': '退出成功'}, status=status.HTTP_200_OK)


@method_decorator(csrf_exempt, name='dispatch')
class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserProfileSerializer(request.user, context={'request': request})
        return Response(serializer.data)

    def put(self, request):
        serializer = UserProfileSerializer(request.user, data=request.data, partial=True, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response({'message': '更新成功', 'user': serializer.data})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@method_decorator(csrf_exempt, name='dispatch')
class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            user = request.user
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            return Response({'message': '密码修改成功'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# 商品相关视图
class CategoryListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = CategorySerializer
    
    def get_queryset(self):
        # 返回所有激活的分类，而不仅仅是顶级分类
        return Category.objects.filter(is_active=True).order_by('sort_order')


class ProductListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = ProductListSerializer
    
    def get_queryset(self):
        queryset = Product.objects.filter(is_active=True)
        
        # 分类筛选
        category_id = self.request.query_params.get('category')
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        
        # 搜索
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(description__icontains=search)
            )
        
        # 排序
        ordering = self.request.query_params.get('ordering', '-created_at')
        if ordering == 'price_asc':
            queryset = queryset.order_by('price')
        elif ordering == 'price_desc':
            queryset = queryset.order_by('-price')
        elif ordering == 'sales':
            queryset = queryset.order_by('-sales')
        else:
            queryset = queryset.order_by('-created_at')
        
        return queryset


class ProductDetailView(generics.RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = ProductDetailSerializer
    queryset = Product.objects.filter(is_active=True)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        
        # 记录浏览历史（如果用户已登录）
        if request.user.is_authenticated:
            BrowseHistory.objects.get_or_create(
                user=request.user,
                product=instance
            )
        
        serializer = self.get_serializer(instance)
        return Response(serializer.data)


class FeaturedProductsView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = ProductListSerializer
    queryset = Product.objects.filter(is_active=True, is_featured=True)[:10]


# 收货地址相关视图
class AddressListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = AddressSerializer
    
    def get_queryset(self):
        return Address.objects.filter(user=self.request.user).order_by('-is_default', '-created_at')


class AddressDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = AddressSerializer
    
    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)


# 购物车相关视图
class CartListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CartSerializer
    
    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user).order_by('-created_at')


class CartCreateView(generics.CreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CartSerializer


class CartUpdateView(generics.UpdateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CartSerializer
    
    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user)


class CartDeleteView(generics.DestroyAPIView):
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def clear_cart(request):
    """清空购物车"""
    Cart.objects.filter(user=request.user).delete()
    return Response({'message': '购物车已清空'})


# 订单相关视图
class OrderListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = OrderSerializer
    
    def get_queryset(self):
        queryset = Order.objects.filter(user=self.request.user)
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        return queryset.order_by('-created_at')


class OrderDetailView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = OrderSerializer
    
    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)


class CreateOrderView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CreateOrderSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            address = serializer.validated_data['address_id']
            cart_items = serializer.validated_data['cart_items']
            remark = serializer.validated_data.get('remark', '')
            
            # 计算订单总金额
            total_amount = Decimal('0.00')
            order_items = []
            
            for cart_item in cart_items:
                if cart_item.product.stock < cart_item.quantity:
                    return Response({
                        'error': f'商品 {cart_item.product.name} 库存不足'
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                subtotal = cart_item.product.price * cart_item.quantity
                total_amount += subtotal
                
                order_items.append({
                    'product': cart_item.product,
                    'product_name': cart_item.product.name,
                    'product_image': cart_item.product.main_image if cart_item.product.main_image else '',
                    'price': cart_item.product.price,
                    'quantity': cart_item.quantity,
                    'subtotal': subtotal
                })
            
            # 生成订单号
            order_no = self.generate_order_no()
            
            # 创建订单
            order = Order.objects.create(
                user=request.user,
                order_no=order_no,
                total_amount=total_amount,
                receiver_name=address.receiver_name,
                receiver_phone=address.receiver_phone,
                receiver_address=f"{address.province}{address.city}{address.district}{address.detail_address}",
                remark=remark
            )
            
            # 创建订单项
            for item_data in order_items:
                OrderItem.objects.create(order=order, **item_data)
            
            # 减少库存
            for cart_item in cart_items:
                cart_item.product.stock = F('stock') - cart_item.quantity
                cart_item.product.save()
            
            # 删除购物车项
            Cart.objects.filter(id__in=[item.id for item in cart_items]).delete()
            
            return Response({
                'message': '订单创建成功',
                'order_id': order.id,
                'order_no': order.order_no
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def generate_order_no(self):
        """生成订单号"""
        timestamp = timezone.now().strftime('%Y%m%d%H%M%S')
        random_str = ''.join(random.choices(string.digits, k=6))
        return f"PET{timestamp}{random_str}"


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def pay_order(request, order_id):
    """模拟支付"""
    try:
        order = Order.objects.get(id=order_id, user=request.user, status='pending')
        order.status = 'paid'
        order.paid_at = timezone.now()
        order.save()
        
        # 增加销量
        for item in order.items.all():
            item.product.sales = F('sales') + item.quantity
            item.product.save()
        
        return Response({'message': '支付成功'})
    except Order.DoesNotExist:
        return Response({'error': '订单不存在或状态不正确'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cancel_order(request, order_id):
    """取消订单"""
    try:
        order = Order.objects.get(id=order_id, user=request.user, status='pending')
        order.status = 'cancelled'
        order.save()
        
        # 恢复库存
        for item in order.items.all():
            item.product.stock = F('stock') + item.quantity
            item.product.save()
        
        return Response({'message': '订单已取消'})
    except Order.DoesNotExist:
        return Response({'error': '订单不存在或无法取消'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def confirm_order(request, order_id):
    """确认收货"""
    try:
        order = Order.objects.get(id=order_id, user=request.user, status='shipped')
        # 确认收货后订单状态变为delivered
        order.status = 'delivered'
        order.delivered_at = timezone.now()
        order.save()
        return Response({'message': '确认收货成功'})
    except Order.DoesNotExist:
        return Response({'error': '订单不存在或状态不正确'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def request_refund(request, order_id):
    """用户申请退款"""
    try:
        # 检查订单是否存在且属于当前用户
        order = Order.objects.get(id=order_id, user=request.user)
        
        # 检查订单状态是否允许申请退款
        if order.status not in ['paid', 'shipped']:
            return Response({'error': '当前订单状态不允许申请退款'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 获取退款原因
        refund_reason = request.data.get('reason', '用户申请退款')
        refund_amount = request.data.get('amount', order.total_amount)
        
        # 验证退款金额
        if float(refund_amount) > float(order.total_amount):
            return Response({'error': '退款金额不能超过订单金额'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 更新订单状态为已退款
        order.status = 'refunded'
        order.refund_amount = refund_amount
        order.refund_reason = refund_reason
        order.refunded_at = timezone.now()
        order.save()
        
        return Response({
            'message': '退款申请成功',
            'order_id': order.id,
            'order_no': order.order_no,
            'refund_amount': str(order.refund_amount),
            'refund_reason': order.refund_reason
        })
        
    except Order.DoesNotExist:
        return Response({'error': '订单不存在或无权限访问'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# 疫苗证明相关视图
class VaccineCertificateListView(generics.ListAPIView):
    """获取商品的疫苗证明列表"""
    permission_classes = [AllowAny]
    serializer_class = VaccineCertificateListSerializer
    
    def get_queryset(self):
        product_id = self.kwargs.get('product_id')
        return VaccineCertificate.objects.filter(
            product_id=product_id,
            is_active=True
        ).order_by('-created_at')


class VaccineCertificateCreateView(generics.CreateAPIView):
    """创建疫苗证明"""
    permission_classes = [IsAuthenticated]
    serializer_class = VaccineCertificateSerializer
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class VaccineCertificateDetailView(generics.RetrieveUpdateDestroyAPIView):
    """疫苗证明详情、更新、删除"""
    permission_classes = [IsAuthenticated]
    serializer_class = VaccineCertificateSerializer
    
    def get_queryset(self):
        return VaccineCertificate.objects.all()
    
    def perform_update(self, serializer):
        serializer.save(updated_by=self.request.user)


@api_view(['GET'])
@permission_classes([AllowAny])
def product_with_vaccines(request, product_id):
    """获取商品及其疫苗证明信息"""
    try:
        product = Product.objects.get(id=product_id, is_active=True)
        serializer = ProductWithVaccinesSerializer(product)
        return Response(serializer.data)
    except Product.DoesNotExist:
        return Response({'error': '商品不存在'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_vaccine_status(request, vaccine_id):
    """切换疫苗证明的激活状态"""
    try:
        vaccine = VaccineCertificate.objects.get(id=vaccine_id)
        vaccine.is_active = not vaccine.is_active
        vaccine.save()
        
        return Response({
            'message': '状态更新成功',
            'is_active': vaccine.is_active
        })
    except VaccineCertificate.DoesNotExist:
        return Response({'error': '疫苗证明不存在'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# 商品评价相关视图
class ReviewListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = ReviewSerializer
    
    def get_queryset(self):
        product_id = self.request.query_params.get('product_id')
        if product_id:
            return Review.objects.filter(product_id=product_id).order_by('-created_at')
        return Review.objects.none()


class CreateReviewView(generics.CreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ReviewSerializer


# 首页相关视图
class BannerListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = BannerSerializer
    queryset = Banner.objects.filter(is_active=True).order_by('sort_order')


# 浏览历史相关视图
class BrowseHistoryListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = BrowseHistorySerializer
    
    def get_queryset(self):
        return BrowseHistory.objects.filter(user=self.request.user).order_by('-created_at')[:20]


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def clear_browse_history(request):
    """清空浏览历史"""
    BrowseHistory.objects.filter(user=request.user).delete()
    return Response({'message': '浏览历史已清空'})


# 商品搜索相关视图
class ProductSearchView(generics.ListAPIView):
    """商品搜索页面专用API"""
    permission_classes = [AllowAny]
    serializer_class = ProductListSerializer
    
    def get_queryset(self):
        queryset = Product.objects.filter(is_active=True)
        
        # 搜索关键词
        search = self.request.query_params.get('q', '').strip()
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | 
                Q(description__icontains=search) |
                Q(category__name__icontains=search)
            )
        else:
            # 如果没有搜索关键词，返回空结果
            return queryset.none()
        
        # 分类筛选
        category_id = self.request.query_params.get('category')
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        
        # 价格筛选
        min_price = self.request.query_params.get('min_price')
        max_price = self.request.query_params.get('max_price')
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)
        
        # 排序
        ordering = self.request.query_params.get('ordering', 'relevance')
        if ordering == 'price_asc':
            queryset = queryset.order_by('price')
        elif ordering == 'price_desc':
            queryset = queryset.order_by('-price')
        elif ordering == 'sales':
            queryset = queryset.order_by('-sales')
        elif ordering == 'newest':
            queryset = queryset.order_by('-created_at')
        else:  # relevance - 按相关性排序（简单实现：按销量）
            queryset = queryset.order_by('-sales', '-created_at')
        
        return queryset


# 支付相关视图增强
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def payment_info(request, order_id):
    """获取支付信息"""
    try:
        order = Order.objects.get(id=order_id, user=request.user, status='pending')
        return Response({
            'order_id': order.id,
            'order_no': order.order_no,
            'total_amount': order.total_amount,
            'receiver_name': order.receiver_name,
            'receiver_address': order.receiver_address,
            'items': OrderItemSerializer(order.items.all(), many=True).data
        })
    except Order.DoesNotExist:
        return Response({'error': '订单不存在或状态不正确'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def simulate_payment(request, order_id):
    """模拟支付过程（可以模拟成功/失败）"""
    try:
        order = Order.objects.get(id=order_id, user=request.user, status='pending')
        
        # 模拟支付结果（可以根据参数控制成功/失败）
        payment_result = request.data.get('result', 'success')  # success/fail
        
        if payment_result == 'success':
            order.status = 'paid'
            order.paid_at = timezone.now()
            order.save()
            
            # 增加销量
            for item in order.items.all():
                item.product.sales = F('sales') + item.quantity
                item.product.save()
            
            return Response({
                'status': 'success',
                'message': '支付成功',
                'order_no': order.order_no,
                'paid_at': order.paid_at
            })
        else:
            return Response({
                'status': 'failed',
                'message': '支付失败，请重试'
            }, status=status.HTTP_400_BAD_REQUEST)
            
    except Order.DoesNotExist:
        return Response({'error': '订单不存在或状态不正确'}, status=status.HTTP_404_NOT_FOUND)


# 子分类查询支持
class SubCategoryListView(generics.ListAPIView):
    """获取指定分类的子分类"""
    permission_classes = [AllowAny]
    serializer_class = CategorySerializer
    
    def get_queryset(self):
        parent_id = self.kwargs.get('parent_id')
        if parent_id:
            return Category.objects.filter(is_active=True, parent_id=parent_id)
        return Category.objects.none()


# 订单状态统计
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def order_stats(request):
    """获取用户订单状态统计"""
    user = request.user
    stats = {}
    
    for status_code, status_name in Order.ORDER_STATUS_CHOICES:
        count = Order.objects.filter(user=user, status=status_code).count()
        stats[status_code] = {
            'name': status_name,
            'count': count
        }
    
    return Response(stats)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def order_pay(request, order_id):
    """订单支付"""
    try:
        order = Order.objects.get(id=order_id, user=request.user)
        
        if order.status != 'pending':
            return Response({'error': '订单状态不允许支付'}, status=status.HTTP_400_BAD_REQUEST)
        
        payment_method = request.data.get('payment_method')
        if not payment_method:
            return Response({'error': '请选择支付方式'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 更新订单状态和支付方式
        order.status = 'paid'
        order.payment_method = payment_method
        order.paid_at = timezone.now()
        order.save()
        
        return Response({
            'message': '支付成功',
            'order_id': order.id,
            'order_no': order.order_no,
            'payment_method': payment_method,
            'paid_at': order.paid_at
        })
        
    except Order.DoesNotExist:
        return Response({'error': '订单不存在'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def order_simulate_payment(request, order_id):
    """模拟支付"""
    try:
        order = Order.objects.get(id=order_id, user=request.user)
        
        if order.status != 'pending':
            return Response({'error': '订单状态不允许支付'}, status=status.HTTP_400_BAD_REQUEST)
        
        payment_method = request.data.get('payment_method', 'mock')
        
        # 模拟支付延迟
        import time
        time.sleep(1)
        
        # 更新订单状态
        order.status = 'paid'
        order.payment_method = payment_method
        order.paid_at = timezone.now()
        order.save()
        
        return Response({
            'message': '模拟支付成功',
            'order_id': order.id,
            'order_no': order.order_no,
            'payment_method': payment_method,
            'paid_at': order.paid_at
        })
        
    except Order.DoesNotExist:
        return Response({'error': '订单不存在'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def order_payment_info(request, order_id):
    """获取订单支付信息"""
    try:
        order = Order.objects.get(id=order_id, user=request.user)
        
        return Response({
            'order_id': order.id,
            'order_no': order.order_no,
            'total_amount': order.total_amount,
            'payment_method': order.payment_method,
            'status': order.status,
            'paid_at': order.paid_at
        })
        
    except Order.DoesNotExist:
        return Response({'error': '订单不存在'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
