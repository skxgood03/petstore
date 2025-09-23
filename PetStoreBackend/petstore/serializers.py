from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import (
    User, Category, Product, ProductImage, Address, Cart,
    Order, OrderItem, Review, Banner, BrowseHistory, VaccineCertificate
)


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'phone', 'password', 'password_confirm')

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("密码不一致")
        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserLoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()

    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')

        if username and password:
            user = authenticate(username=username, password=password)
            if not user:
                raise serializers.ValidationError('用户名或密码错误')
            if not user.is_active:
                raise serializers.ValidationError('用户账号已被禁用')
            attrs['user'] = user
        else:
            raise serializers.ValidationError('用户名和密码不能为空')
        
        return attrs


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'phone', 'avatar', 'gender', 'birth_date', 'date_joined', 'last_login', 'is_active', 'is_staff', 'is_superuser')
        read_only_fields = ('id', 'username', 'date_joined', 'last_login')
    
    def to_representation(self, instance):
        """自定义序列化输出，返回头像的完整URL"""
        data = super().to_representation(instance)
        
        # 处理avatar字段，返回完整URL
        if instance.avatar:
            request = self.context.get('request')
            if request:
                data['avatar'] = request.build_absolute_uri(instance.avatar.url)
            else:
                data['avatar'] = instance.avatar.url
        else:
            data['avatar'] = None
            
        return data


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, min_length=6)
    confirm_password = serializers.CharField(required=True)

    def validate(self, attrs):
        if attrs['new_password'] != attrs['confirm_password']:
            raise serializers.ValidationError("新密码不一致")
        return attrs

    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("原密码错误")
        return value


class CategorySerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()
    parent_name = serializers.CharField(source='parent.name', read_only=True)

    class Meta:
        model = Category
        fields = ('id', 'name', 'parent', 'parent_name', 'image', 'sort_order', 'is_active', 'created_at', 'children')

    def get_children(self, obj):
        children = obj.category_set.filter(is_active=True)
        return CategorySerializer(children, many=True).data


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ('id', 'image', 'sort_order')


class ProductListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = Product
        fields = ('id', 'name', 'category_name', 'price', 'original_price', 
                 'stock', 'sales', 'main_image', 'is_featured')


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    category = CategorySerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    sales_count = serializers.IntegerField(source='sales', read_only=True)
    
    class Meta:
        model = Product
        fields = ('id', 'name', 'category', 'category_name', 'description', 'price', 'original_price',
                 'stock', 'sales', 'sales_count', 'main_image', 'images', 'is_active', 'is_featured', 'created_at', 'updated_at')


class ProductAdminSerializer(serializers.ModelSerializer):
    """管理端商品序列化器，支持写入操作"""
    category_name = serializers.CharField(source='category.name', read_only=True)
    sales_count = serializers.IntegerField(source='sales', read_only=True)
    
    class Meta:
        model = Product
        fields = ('id', 'name', 'category', 'category_name', 'description', 'price', 'original_price',
                 'stock', 'sales', 'sales_count', 'main_image', 'is_active', 'is_featured', 'created_at', 'updated_at')
        read_only_fields = ('id', 'sales', 'sales_count', 'category_name', 'created_at', 'updated_at')
    
    def validate_category(self, value):
        """验证分类是否存在"""
        if not value:
            raise serializers.ValidationError("分类不能为空")
        return value
    
    def to_representation(self, instance):
        """自定义序列化输出，包含分类和图片信息"""
        data = super().to_representation(instance)
        
        # 刷新实例以获取最新数据
        instance.refresh_from_db()
        
        # 添加分类对象信息
        if instance.category:
            data['category'] = {
                'id': instance.category.id,
                'name': instance.category.name
            }
        
        # 添加图片信息
        images = instance.images.all().order_by('sort_order')
        data['images'] = ProductImageSerializer(images, many=True).data
        
        return data


class ProductDetailSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = ('id', 'name', 'category', 'category_name', 'description', 'price', 'original_price',
                 'stock', 'sales', 'main_image', 'is_active', 'is_featured', 'created_at',
                 'images')


class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = ('id', 'receiver_name', 'receiver_phone', 'province', 'city', 
                 'district', 'detail_address', 'is_default', 'created_at')

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        
        # 如果设置为默认地址，将其他地址设为非默认
        if validated_data.get('is_default'):
            Address.objects.filter(user=validated_data['user']).update(is_default=False)
        
        return super().create(validated_data)

    def update(self, instance, validated_data):
        # 如果设置为默认地址，将其他地址设为非默认
        if validated_data.get('is_default'):
            Address.objects.filter(user=instance.user).exclude(id=instance.id).update(is_default=False)
        
        return super().update(instance, validated_data)


class CartSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_image = serializers.CharField(source='product.main_image', read_only=True)
    product_price = serializers.DecimalField(source='product.price', max_digits=10, decimal_places=2, read_only=True)
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ('id', 'product', 'product_name', 'product_image', 'product_price', 
                 'quantity', 'subtotal', 'created_at')

    def get_subtotal(self, obj):
        return obj.product.price * obj.quantity

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        product = validated_data['product']
        
        # 检查是否已存在该商品，如果存在则更新数量
        cart_item, created = Cart.objects.get_or_create(
            user=validated_data['user'],
            product=product,
            defaults={'quantity': validated_data['quantity']}
        )
        
        if not created:
            cart_item.quantity += validated_data['quantity']
            cart_item.save()
        
        return cart_item


class OrderItemSerializer(serializers.ModelSerializer):
    product_info = serializers.SerializerMethodField()
    
    class Meta:
        model = OrderItem
        fields = ('id', 'product', 'product_name', 'product_image', 'price', 'quantity', 'subtotal', 'product_info')
    
    def get_product_info(self, obj):
        """返回商品基本信息"""
        if obj.product:
            return {
                'id': obj.product.id,
                'name': obj.product.name,
                'main_image': obj.product.main_image
            }
        return {
            'id': obj.product_id if hasattr(obj, 'product_id') else None,
            'name': obj.product_name,
            'main_image': obj.product_image
        }


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    user = UserProfileSerializer(read_only=True)
    payment_method_display = serializers.CharField(source='get_payment_method_display', read_only=True)

    class Meta:
        model = Order
        fields = ('id', 'order_no', 'status', 'status_display', 'total_amount', 
                 'shipping_fee', 'receiver_name', 'receiver_phone', 'receiver_address',
                 'remark', 'items', 'user', 'payment_method', 'payment_method_display', 
                 'shipping_company', 'tracking_number', 'refund_amount', 'refund_reason',
                 'created_at', 'updated_at', 'paid_at', 'shipped_at', 'delivered_at', 'refunded_at')
        read_only_fields = ('order_no', 'created_at', 'updated_at')


class CreateOrderSerializer(serializers.Serializer):
    address_id = serializers.IntegerField()
    cart_items = serializers.ListField(child=serializers.IntegerField())
    remark = serializers.CharField(required=False, allow_blank=True)

    def validate_address_id(self, value):
        user = self.context['request'].user
        try:
            address = Address.objects.get(id=value, user=user)
            return address
        except Address.DoesNotExist:
            raise serializers.ValidationError("收货地址不存在")

    def validate_cart_items(self, value):
        user = self.context['request'].user
        cart_items = Cart.objects.filter(id__in=value, user=user)
        if len(cart_items) != len(value):
            raise serializers.ValidationError("购物车商品不存在")
        return cart_items


class ReviewSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.username', read_only=True)
    user_avatar = serializers.CharField(source='user.avatar.url', read_only=True)

    class Meta:
        model = Review
        fields = ('id', 'user_name', 'user_avatar', 'rating', 'content', 'images', 'created_at')

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class BannerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Banner
        fields = ('id', 'title', 'image', 'link_url', 'sort_order', 'is_active', 'created_at')


class BrowseHistorySerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_image = serializers.CharField(source='product.main_image.url', read_only=True)
    product_price = serializers.DecimalField(source='product.price', max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = BrowseHistory
        fields = ('id', 'product', 'product_name', 'product_image', 'product_price', 'created_at')

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        
        # 如果已存在该商品的浏览记录，则更新时间
        history, created = BrowseHistory.objects.get_or_create(
            user=validated_data['user'],
            product=validated_data['product']
        )
        
        if not created:
            history.save()  # 更新 updated_at 时间
        
        return history


class VaccineCertificateSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    is_expired = serializers.BooleanField(read_only=True)
    days_until_expiry = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = VaccineCertificate
        fields = ('id', 'product', 'product_name', 'vaccine_name', 'vaccination_date', 
                 'expiry_date', 'certificate_number', 'issuing_authority', 'veterinarian',
                 'notes', 'certificate_image', 'is_active', 'is_expired', 'days_until_expiry',
                 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at', 'is_expired', 'days_until_expiry')

    def validate_certificate_number(self, value):
        """验证证书编号的唯一性"""
        instance = getattr(self, 'instance', None)
        if VaccineCertificate.objects.filter(certificate_number=value).exclude(pk=instance.pk if instance else None).exists():
            raise serializers.ValidationError("证书编号已存在")
        return value

    def validate(self, attrs):
        """验证接种日期和有效期的逻辑关系"""
        vaccination_date = attrs.get('vaccination_date')
        expiry_date = attrs.get('expiry_date')
        
        if vaccination_date and expiry_date:
            if vaccination_date >= expiry_date:
                raise serializers.ValidationError("有效期必须晚于接种日期")
        
        return attrs


class VaccineCertificateListSerializer(serializers.ModelSerializer):
    """用于列表展示的完整序列化器"""
    product_name = serializers.CharField(source='product.name', read_only=True)
    is_expired = serializers.BooleanField(read_only=True)
    days_until_expiry = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = VaccineCertificate
        fields = ('id', 'product_name', 'vaccine_name', 'vaccination_date', 
                 'expiry_date', 'certificate_number', 'issuing_authority', 'veterinarian',
                 'notes', 'certificate_image', 'is_active', 'is_expired', 
                 'days_until_expiry', 'created_at', 'updated_at')


class ProductWithVaccinesSerializer(ProductDetailSerializer):
    """包含疫苗证明信息的商品详情序列化器"""
    vaccine_certificates = VaccineCertificateListSerializer(many=True, read_only=True)
    
    class Meta(ProductDetailSerializer.Meta):
        fields = ProductDetailSerializer.Meta.fields + ('vaccine_certificates',)
