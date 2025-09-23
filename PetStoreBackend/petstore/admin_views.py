from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Count, Sum, Q
from django.utils import timezone
from datetime import datetime, timedelta
from .models import User, Product, Order, Category, Banner
from .serializers import (
    UserProfileSerializer, ProductSerializer, ProductAdminSerializer, OrderSerializer, 
    CategorySerializer, BannerSerializer
)


def is_admin(user):
    """检查用户是否为管理员"""
    return user.is_authenticated and (user.is_staff or user.is_superuser)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_stats(request):
    """获取管理员统计数据"""
    try:
        # 用户统计
        total_users = User.objects.count()
        new_users_today = User.objects.filter(date_joined__date=timezone.now().date()).count()
        
        # 订单统计
        total_orders = Order.objects.count()
        orders_today = Order.objects.filter(created_at__date=timezone.now().date()).count()
        
        # 销售统计
        total_sales = Order.objects.filter(status__in=['paid', 'shipped', 'delivered']).aggregate(
            total=Sum('total_amount')
        )['total'] or 0
        
        sales_today = Order.objects.filter(
            created_at__date=timezone.now().date(),
            status__in=['paid', 'shipped', 'delivered']
        ).aggregate(total=Sum('total_amount'))['total'] or 0
        
        # 商品统计
        total_products = Product.objects.count()
        active_products = Product.objects.filter(is_active=True).count()
        
        # 最近7天的订单趋势
        # 获取有订单数据的日期，如果不足7天则用最近7天补齐
        from django.db.models import Count
        order_dates_with_count = Order.objects.extra(
            select={'order_date': 'DATE(created_at)'}
        ).values('order_date').annotate(
            count=Count('id')
        ).order_by('-order_date')[:7]
        
        daily_orders = []
        if order_dates_with_count:
            # 如果有历史数据，直接使用
            for item in reversed(list(order_dates_with_count)):
                if item['order_date']:
                    daily_orders.append({
                        'date': item['order_date'].strftime('%m-%d'),
                        'count': item['count']
                    })
        
        # 如果数据不足7天，用最近7天补齐
        if len(daily_orders) < 7:
            seven_days_ago = timezone.now() - timedelta(days=7)
            for i in range(7):
                date = seven_days_ago + timedelta(days=i)
                # 检查是否已经有这个日期的数据
                existing = next((item for item in daily_orders if item['date'] == date.strftime('%m-%d')), None)
                if not existing:
                    count = Order.objects.filter(created_at__date=date.date()).count()
                    daily_orders.append({
                        'date': date.strftime('%m-%d'),
                        'count': count
                    })
            
            # 按日期排序，确保顺序正确
            daily_orders = sorted(daily_orders, key=lambda x: x['date'])
        
        # 商品分类统计 - 按顶级分类统计（包含子分类商品）
        from django.db.models import Count
        category_stats = []
        
        # 获取所有顶级分类
        top_categories = Category.objects.filter(is_active=True, parent=None)
        
        for top_category in top_categories:
            # 获取该顶级分类下的所有子分类ID（包括自己）
            all_category_ids = [top_category.id]
            child_categories = Category.objects.filter(parent=top_category, is_active=True)
            all_category_ids.extend([child.id for child in child_categories])
            
            # 统计这些分类下的商品总数
            total_products = Product.objects.filter(
                category_id__in=all_category_ids,
                is_active=True
            ).count()
            
            if total_products > 0:
                category_stats.append({
                    'name': top_category.name,
                    'value': total_products
                })
        
        stats = {
            'users': {
                'total': total_users,
                'today': new_users_today
            },
            'orders': {
                'total': total_orders,
                'today': orders_today
            },
            'sales': {
                'total': float(total_sales),
                'today': float(sales_today)
            },
            'products': {
                'total': total_products,
                'active': active_products
            },
            'daily_orders': daily_orders,
            'category_stats': category_stats
        }
        
        return Response({
            'code': 200,
            'message': '获取统计数据成功',
            'data': stats
        })
    except Exception as e:
        return Response({
            'code': 500,
            'message': '获取统计数据失败',
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_recent_orders(request):
    """获取最近订单"""
    try:
        orders = Order.objects.select_related('user').prefetch_related('items__product').order_by('-created_at')[:10]
        serializer = OrderSerializer(orders, many=True)
        return Response({
            'code': 200,
            'message': '获取最新订单成功',
            'data': serializer.data
        })
    except Exception as e:
        return Response({
            'code': 500,
            'message': '获取最新订单失败',
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_users(request):
    """管理用户列表"""
    if request.method == 'GET':
        try:
            # 获取查询参数
            username = request.GET.get('username', '')
            email = request.GET.get('email', '')
            status_filter = request.GET.get('status', '')
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 20))
            
            # 构建查询
            queryset = User.objects.all()
            
            if username:
                queryset = queryset.filter(username__icontains=username)
            if email:
                queryset = queryset.filter(email__icontains=email)
            if status_filter == 'active':
                queryset = queryset.filter(is_active=True)
            elif status_filter == 'inactive':
                queryset = queryset.filter(is_active=False)
            
            # 分页
            total = queryset.count()
            start = (page - 1) * page_size
            end = start + page_size
            users = queryset.order_by('-date_joined')[start:end]
            
            serializer = UserProfileSerializer(users, many=True)
            
            return Response({
                'count': total,
                'results': serializer.data,
                'page': page,
                'page_size': page_size,
                'total_pages': (total + page_size - 1) // page_size
            })
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    elif request.method == 'POST':
        try:
            serializer = UserProfileSerializer(data=request.data)
            if serializer.is_valid():
                user = serializer.save()
                if 'password' in request.data:
                    user.set_password(request.data['password'])
                    user.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_user_detail(request, user_id):
    """管理用户详情"""
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response({'error': '用户不存在'}, status=status.HTTP_404_NOT_FOUND)
    
    if request.method == 'GET':
        serializer = UserProfileSerializer(user)
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        serializer = UserProfileSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'DELETE':
        user.delete()
        return Response({'message': '用户删除成功'}, status=status.HTTP_204_NO_CONTENT)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_toggle_user_status(request, user_id):
    """切换用户状态"""
    try:
        user = User.objects.get(id=user_id)
        is_active = request.data.get('is_active', not user.is_active)
        user.is_active = is_active
        user.save()
        
        serializer = UserProfileSerializer(user)
        return Response(serializer.data)
    except User.DoesNotExist:
        return Response({'error': '用户不存在'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_orders(request):
    """管理订单列表"""
    try:
        # 获取查询参数
        order_no = request.GET.get('order_no', '')
        status_filter = request.GET.get('status', '')
        start_date = request.GET.get('start_date', '')
        end_date = request.GET.get('end_date', '')
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 20))
        
        # 构建查询
        queryset = Order.objects.select_related('user').prefetch_related('items__product')
        
        if order_no:
            queryset = queryset.filter(order_no__icontains=order_no)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        if start_date:
            queryset = queryset.filter(created_at__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(created_at__date__lte=end_date)
        
        # 分页
        total = queryset.count()
        start = (page - 1) * page_size
        end = start + page_size
        orders = queryset.order_by('-created_at')[start:end]
        
        serializer = OrderSerializer(orders, many=True)
        
        return Response({
            'code': 200,
            'message': '获取订单列表成功',
            'data': {
                'count': total,
                'results': serializer.data,
                'page': page,
                'page_size': page_size,
                'total_pages': (total + page_size - 1) // page_size
            }
        })
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_update_order_status(request, order_id):
    """更新订单状态"""
    try:
        order = Order.objects.get(id=order_id)
        new_status = request.data.get('status')
        
        if new_status not in ['pending', 'paid', 'shipped', 'delivered', 'cancelled']:
            return Response({
                'code': 400,
                'message': '无效的订单状态'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        order.status = new_status
        if new_status == 'shipped' and not order.shipped_at:
            order.shipped_at = timezone.now()
        elif new_status == 'delivered' and not order.delivered_at:
            order.delivered_at = timezone.now()
        
        order.save()
        
        serializer = OrderSerializer(order)
        return Response({
            'code': 200,
            'message': '订单状态更新成功',
            'data': serializer.data
        })
    except Order.DoesNotExist:
        return Response({
            'code': 404,
            'message': '订单不存在'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'code': 500,
            'message': '更新订单状态失败',
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_products(request):
    """管理商品列表"""
    if request.method == 'GET':
        try:
            # 获取查询参数
            name = request.GET.get('name', '')
            category_id = request.GET.get('category', '')
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 20))
            
            # 构建查询
            queryset = Product.objects.select_related('category')
            
            if name:
                queryset = queryset.filter(name__icontains=name)
            if category_id:
                queryset = queryset.filter(category_id=category_id)
            
            # 分页
            total = queryset.count()
            start = (page - 1) * page_size
            end = start + page_size
            products = queryset.order_by('-created_at')[start:end]
            
            serializer = ProductAdminSerializer(products, many=True)
            
            return Response({
                'count': total,
                'results': serializer.data,
                'page': page,
                'page_size': page_size,
                'total_pages': (total + page_size - 1) // page_size
            })
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    elif request.method == 'POST':
        try:
            serializer = ProductAdminSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_product_detail(request, product_id):
    """管理商品详情"""
    try:
        product = Product.objects.get(id=product_id)
    except Product.DoesNotExist:
        return Response({'error': '商品不存在'}, status=status.HTTP_404_NOT_FOUND)
    
    if request.method == 'GET':
        serializer = ProductAdminSerializer(product)
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        serializer = ProductAdminSerializer(product, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'DELETE':
        product.delete()
        return Response({'message': '商品删除成功'}, status=status.HTTP_204_NO_CONTENT)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_toggle_product_status(request, product_id):
    """切换商品状态"""
    try:
        product = Product.objects.get(id=product_id)
        is_active = request.data.get('is_active', not product.is_active)
        product.is_active = is_active
        product.save()
        
        serializer = ProductAdminSerializer(product)
        return Response(serializer.data)
    except Product.DoesNotExist:
        return Response({'error': '商品不存在'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_categories(request):
    """管理商品分类"""
    if request.method == 'GET':
        try:
            categories = Category.objects.all().order_by('sort_order')
            serializer = CategorySerializer(categories, many=True)
            return Response({
                'code': 200,
                'message': '获取分类列表成功',
                'data': serializer.data
            })
        except Exception as e:
            return Response({
                'code': 500,
                'message': '获取分类列表失败',
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    elif request.method == 'POST':
        try:
            serializer = CategorySerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response({
                    'code': 201,
                    'message': '分类创建成功',
                    'data': serializer.data
                }, status=status.HTTP_201_CREATED)
            return Response({
                'code': 400,
                'message': '参数验证失败',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({
                'code': 500,
                'message': '创建分类失败',
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_category_detail(request, category_id):
    """管理分类详情"""
    try:
        category = Category.objects.get(id=category_id)
    except Category.DoesNotExist:
        return Response({
            'code': 404,
            'message': '分类不存在'
        }, status=status.HTTP_404_NOT_FOUND)
    
    if request.method == 'GET':
        serializer = CategorySerializer(category)
        return Response({
            'code': 200,
            'message': '获取分类详情成功',
            'data': serializer.data
        })
    
    elif request.method == 'PUT':
        serializer = CategorySerializer(category, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'code': 200,
                'message': '分类更新成功',
                'data': serializer.data
            })
        return Response({
            'code': 400,
            'message': '参数验证失败',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'DELETE':
        # 检查是否有商品使用此分类
        if Product.objects.filter(category=category).exists():
            return Response({
                'code': 400,
                'message': '该分类下还有商品，无法删除'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        category.delete()
        return Response({
            'code': 200,
            'message': '分类删除成功'
        })


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_banners(request):
    """管理轮播图列表"""
    if request.method == 'GET':
        try:
            # 获取查询参数
            title = request.GET.get('title', '')
            status_filter = request.GET.get('status', '')
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 20))
            
            # 构建查询
            queryset = Banner.objects.all()
            
            if title:
                queryset = queryset.filter(title__icontains=title)
            if status_filter == 'active':
                queryset = queryset.filter(is_active=True)
            elif status_filter == 'inactive':
                queryset = queryset.filter(is_active=False)
            
            # 分页
            total = queryset.count()
            start = (page - 1) * page_size
            end = start + page_size
            banners = queryset.order_by('sort_order')[start:end]
            
            serializer = BannerSerializer(banners, many=True)
            
            return Response({
                'count': total,
                'results': serializer.data,
                'page': page,
                'page_size': page_size,
                'total_pages': (total + page_size - 1) // page_size
            })
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    elif request.method == 'POST':
        try:
            serializer = BannerSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_banner_detail(request, banner_id):
    """管理轮播图详情"""
    try:
        banner = Banner.objects.get(id=banner_id)
    except Banner.DoesNotExist:
        return Response({'error': '轮播图不存在'}, status=status.HTTP_404_NOT_FOUND)
    
    if request.method == 'GET':
        serializer = BannerSerializer(banner)
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        serializer = BannerSerializer(banner, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'DELETE':
        banner.delete()
        return Response({'message': '轮播图删除成功'}, status=status.HTTP_204_NO_CONTENT)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_toggle_banner_status(request, banner_id):
    """切换轮播图状态"""
    try:
        banner = Banner.objects.get(id=banner_id)
        is_active = request.data.get('is_active', not banner.is_active)
        banner.is_active = is_active
        banner.save()
        
        serializer = BannerSerializer(banner)
        return Response(serializer.data)
    except Banner.DoesNotExist:
        return Response({'error': '轮播图不存在'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_ship_order(request, order_id):
    """管理员发货"""
    try:
        order = Order.objects.get(id=order_id)
        
        if order.status != 'paid':
            return Response({'error': '只有已付款的订单才能发货'}, status=status.HTTP_400_BAD_REQUEST)
        
        shipping_company = request.data.get('shipping_company', '')
        tracking_number = request.data.get('tracking_number', '')
        
        if not shipping_company or not tracking_number:
            return Response({'error': '请填写物流公司和物流单号'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 更新订单状态
        order.status = 'shipped'
        order.shipping_company = shipping_company
        order.tracking_number = tracking_number
        order.shipped_at = timezone.now()
        order.save()
        
        return Response({
            'message': '发货成功',
            'order_id': order.id,
            'order_no': order.order_no,
            'shipping_company': shipping_company,
            'tracking_number': tracking_number,
            'shipped_at': order.shipped_at
        })
        
    except Order.DoesNotExist:
        return Response({'error': '订单不存在'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_refund_order(request, order_id):
    """管理员退款"""
    try:
        order = Order.objects.get(id=order_id)
        
        if order.status not in ['paid', 'shipped']:
            return Response({'error': '只有已付款或已发货的订单才能退款'}, status=status.HTTP_400_BAD_REQUEST)
        
        refund_amount = request.data.get('refund_amount')
        refund_reason = request.data.get('refund_reason', '')
        
        if not refund_amount:
            return Response({'error': '请填写退款金额'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            refund_amount = float(refund_amount)
            if refund_amount <= 0 or refund_amount > float(order.total_amount):
                return Response({'error': '退款金额无效'}, status=status.HTTP_400_BAD_REQUEST)
        except ValueError:
            return Response({'error': '退款金额格式错误'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 更新订单状态
        order.status = 'refunded'
        order.refund_amount = refund_amount
        order.refund_reason = refund_reason
        order.refunded_at = timezone.now()
        order.save()
        
        return Response({
            'message': '退款成功',
            'order_id': order.id,
            'order_no': order.order_no,
            'refund_amount': refund_amount,
            'refund_reason': refund_reason,
            'refunded_at': order.refunded_at
        })
        
    except Order.DoesNotExist:
        return Response({'error': '订单不存在'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_update_order_status(request, order_id):
    """管理员更新订单状态"""
    try:
        order = Order.objects.get(id=order_id)
        new_status = request.data.get('status')
        
        if not new_status:
            return Response({'error': '请指定新状态'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 验证状态转换的合法性
        valid_transitions = {
            'pending': ['paid', 'cancelled'],
            'paid': ['shipped', 'cancelled', 'refunded'],
            'shipped': ['delivered', 'refunded'],
            'delivered': [],
            'cancelled': [],
            'refunded': []
        }
        
        if new_status not in valid_transitions.get(order.status, []):
            return Response({'error': f'不能从{order.get_status_display()}转换到{dict(Order.ORDER_STATUS_CHOICES).get(new_status, new_status)}'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        # 更新状态和时间
        order.status = new_status
        if new_status == 'paid':
            order.paid_at = timezone.now()
        elif new_status == 'shipped':
            order.shipped_at = timezone.now()
        elif new_status == 'delivered':
            order.delivered_at = timezone.now()
        
        order.save()
        
        return Response({
            'message': '状态更新成功',
            'order_id': order.id,
            'order_no': order.order_no,
            'status': new_status,
            'status_display': order.get_status_display()
        })
        
    except Order.DoesNotExist:
        return Response({'error': '订单不存在'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_order_detail(request, order_id):
    """管理员获取订单详情"""
    try:
        order = Order.objects.get(id=order_id)
        serializer = OrderSerializer(order)
        
        return Response({
            'code': 200,
            'message': '获取订单详情成功',
            'data': serializer.data
        })
        
    except Order.DoesNotExist:
        return Response({'error': '订单不存在'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# 疫苗证明管理相关视图
from .models import VaccineCertificate
from .serializers import VaccineCertificateSerializer


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_vaccine_certificates(request):
    """获取疫苗证明列表或创建新的疫苗证明"""
    if request.method == 'GET':
        try:
            # 获取查询参数
            product_id = request.GET.get('product_id')
            vaccine_name = request.GET.get('vaccine_name')
            is_active = request.GET.get('is_active')
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 10))
            
            # 构建查询条件
            queryset = VaccineCertificate.objects.all()
            
            if product_id:
                queryset = queryset.filter(product_id=product_id)
            if vaccine_name:
                queryset = queryset.filter(vaccine_name__icontains=vaccine_name)
            if is_active is not None:
                queryset = queryset.filter(is_active=is_active.lower() == 'true')
            
            # 排序
            queryset = queryset.order_by('-created_at')
            
            # 分页
            total = queryset.count()
            start = (page - 1) * page_size
            end = start + page_size
            certificates = queryset[start:end]
            
            serializer = VaccineCertificateSerializer(certificates, many=True)
            
            return Response({
                'success': True,
                'data': {
                    'certificates': serializer.data,
                    'total': total,
                    'page': page,
                    'page_size': page_size,
                    'total_pages': (total + page_size - 1) // page_size
                }
            })
        except Exception as e:
            return Response({
                'success': False,
                'message': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    elif request.method == 'POST':
        try:
            serializer = VaccineCertificateSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response({
                    'success': True,
                    'message': '疫苗证明创建成功',
                    'data': serializer.data
                }, status=status.HTTP_201_CREATED)
            else:
                return Response({
                    'success': False,
                    'message': '数据验证失败',
                    'errors': serializer.errors
                }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({
                'success': False,
                'message': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_vaccine_certificate_detail(request, certificate_id):
    """获取、更新或删除疫苗证明详情"""
    try:
        certificate = VaccineCertificate.objects.get(id=certificate_id)
    except VaccineCertificate.DoesNotExist:
        return Response({
            'success': False,
            'message': '疫苗证明不存在'
        }, status=status.HTTP_404_NOT_FOUND)
    
    if request.method == 'GET':
        serializer = VaccineCertificateSerializer(certificate)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    elif request.method == 'PUT':
        try:
            serializer = VaccineCertificateSerializer(certificate, data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response({
                    'success': True,
                    'message': '疫苗证明更新成功',
                    'data': serializer.data
                })
            else:
                return Response({
                    'success': False,
                    'message': '数据验证失败',
                    'errors': serializer.errors
                }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({
                'success': False,
                'message': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    elif request.method == 'DELETE':
        try:
            certificate.delete()
            return Response({
                'success': True,
                'message': '疫苗证明删除成功'
            })
        except Exception as e:
            return Response({
                'success': False,
                'message': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_toggle_vaccine_certificate_status(request, certificate_id):
    """切换疫苗证明状态"""
    try:
        certificate = VaccineCertificate.objects.get(id=certificate_id)
        certificate.is_active = not certificate.is_active
        certificate.save()
        
        return Response({
            'success': True,
            'message': f'疫苗证明已{"启用" if certificate.is_active else "禁用"}',
            'data': {
                'id': certificate.id,
                'is_active': certificate.is_active
            }
        })
    except VaccineCertificate.DoesNotExist:
        return Response({
            'success': False,
            'message': '疫苗证明不存在'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
@user_passes_test(is_admin)
def admin_vaccine_certificates_by_product(request, product_id):
    """获取指定商品的疫苗证明列表"""
    try:
        certificates = VaccineCertificate.objects.filter(product_id=product_id).order_by('-created_at')
        serializer = VaccineCertificateSerializer(certificates, many=True)
        
        return Response({
            'success': True,
            'data': serializer.data
        })
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
