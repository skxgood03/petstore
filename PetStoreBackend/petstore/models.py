from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class User(AbstractUser):
    """扩展用户模型"""
    phone = models.CharField(max_length=11, unique=True, verbose_name='手机号')
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True, verbose_name='头像')
    gender = models.CharField(max_length=10, choices=[('male', '男'), ('female', '女')], null=True, blank=True, verbose_name='性别')
    birth_date = models.DateField(null=True, blank=True, verbose_name='生日')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'user'
        verbose_name = '用户'
        verbose_name_plural = '用户'


class Category(models.Model):
    """商品分类"""
    name = models.CharField(max_length=50, verbose_name='分类名称')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, verbose_name='父分类')
    image = models.URLField(max_length=1000, null=True, blank=True, verbose_name='分类图片')
    sort_order = models.IntegerField(default=0, verbose_name='排序')
    is_active = models.BooleanField(default=True, verbose_name='是否启用')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'category'
        verbose_name = '商品分类'
        verbose_name_plural = '商品分类'
        ordering = ['sort_order']

    def __str__(self):
        return self.name


class Product(models.Model):
    """商品"""
    name = models.CharField(max_length=200, verbose_name='商品名称')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name='分类')
    description = models.TextField(verbose_name='商品描述')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='价格')
    original_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='原价')
    stock = models.IntegerField(default=0, verbose_name='库存')
    sales = models.IntegerField(default=0, verbose_name='销量')
    main_image = models.URLField(max_length=1000, blank=True, verbose_name='主图')
    is_active = models.BooleanField(default=True, verbose_name='是否上架')
    is_featured = models.BooleanField(default=False, verbose_name='是否推荐')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'product'
        verbose_name = '商品'
        verbose_name_plural = '商品'
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class ProductImage(models.Model):
    """商品图片"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images', verbose_name='商品')
    image = models.ImageField(upload_to='products/', verbose_name='图片')
    sort_order = models.IntegerField(default=0, verbose_name='排序')

    class Meta:
        db_table = 'product_image'
        verbose_name = '商品图片'
        verbose_name_plural = '商品图片'
        ordering = ['sort_order']


class Address(models.Model):
    """收货地址"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    receiver_name = models.CharField(max_length=50, verbose_name='收货人姓名')
    receiver_phone = models.CharField(max_length=11, verbose_name='收货人电话')
    province = models.CharField(max_length=20, verbose_name='省份')
    city = models.CharField(max_length=20, verbose_name='城市')
    district = models.CharField(max_length=20, verbose_name='区县')
    detail_address = models.CharField(max_length=200, verbose_name='详细地址')
    is_default = models.BooleanField(default=False, verbose_name='是否默认地址')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'address'
        verbose_name = '收货地址'
        verbose_name_plural = '收货地址'

    def __str__(self):
        return f"{self.receiver_name} - {self.province}{self.city}{self.district}{self.detail_address}"


class Cart(models.Model):
    """购物车"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='商品')
    quantity = models.IntegerField(default=1, verbose_name='数量')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='添加时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'cart'
        verbose_name = '购物车'
        verbose_name_plural = '购物车'
        unique_together = ['user', 'product']

    def __str__(self):
        return f"{self.user.username} - {self.product.name}"


class Order(models.Model):
    """订单"""
    ORDER_STATUS_CHOICES = [
        ('pending', '待付款'),
        ('paid', '已付款'),
        ('shipped', '已发货'),
        ('delivered', '已送达'),
        ('cancelled', '已取消'),
        ('refunded', '已退款'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('wechat', '微信支付'),
        ('alipay', '支付宝'),
        ('mock', '模拟支付'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    order_no = models.CharField(max_length=32, unique=True, verbose_name='订单号')
    status = models.CharField(max_length=20, choices=ORDER_STATUS_CHOICES, default='pending', verbose_name='订单状态')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='订单总金额')
    shipping_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='运费')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, null=True, blank=True, verbose_name='支付方式')
    
    # 收货地址信息
    receiver_name = models.CharField(max_length=50, verbose_name='收货人姓名')
    receiver_phone = models.CharField(max_length=11, verbose_name='收货人电话')
    receiver_address = models.CharField(max_length=300, verbose_name='收货地址')
    
    remark = models.TextField(null=True, blank=True, verbose_name='订单备注')
    paid_at = models.DateTimeField(null=True, blank=True, verbose_name='付款时间')
    shipped_at = models.DateTimeField(null=True, blank=True, verbose_name='发货时间')
    delivered_at = models.DateTimeField(null=True, blank=True, verbose_name='送达时间')
    
    # 物流信息
    shipping_company = models.CharField(max_length=50, null=True, blank=True, verbose_name='物流公司')
    tracking_number = models.CharField(max_length=100, null=True, blank=True, verbose_name='物流单号')
    
    # 退款信息
    refund_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='退款金额')
    refund_reason = models.TextField(null=True, blank=True, verbose_name='退款原因')
    refunded_at = models.DateTimeField(null=True, blank=True, verbose_name='退款时间')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'order'
        verbose_name = '订单'
        verbose_name_plural = '订单'
        ordering = ['-created_at']

    def __str__(self):
        return self.order_no


class OrderItem(models.Model):
    """订单商品"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name='订单')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='商品')
    product_name = models.CharField(max_length=200, verbose_name='商品名称')
    product_image = models.CharField(max_length=500, verbose_name='商品图片')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='商品价格')
    quantity = models.IntegerField(verbose_name='购买数量')
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='小计')

    class Meta:
        db_table = 'order_item'
        verbose_name = '订单商品'
        verbose_name_plural = '订单商品'

    def __str__(self):
        return f"{self.order.order_no} - {self.product_name}"


class Review(models.Model):
    """商品评价"""
    RATING_CHOICES = [
        (1, '1星'),
        (2, '2星'),
        (3, '3星'),
        (4, '4星'),
        (5, '5星'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='商品')
    order_item = models.OneToOneField(OrderItem, on_delete=models.CASCADE, verbose_name='订单商品')
    rating = models.IntegerField(choices=RATING_CHOICES, verbose_name='评分')
    content = models.TextField(verbose_name='评价内容')
    images = models.JSONField(default=list, blank=True, verbose_name='评价图片')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='评价时间')

    class Meta:
        db_table = 'review'
        verbose_name = '商品评价'
        verbose_name_plural = '商品评价'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.product.name} - {self.rating}星"


class Banner(models.Model):
    """首页轮播图"""
    title = models.CharField(max_length=100, verbose_name='标题')
    image = models.URLField(max_length=1000, verbose_name='图片URL')
    link_url = models.URLField(null=True, blank=True, verbose_name='链接地址')
    sort_order = models.IntegerField(default=0, verbose_name='排序')
    is_active = models.BooleanField(default=True, verbose_name='是否启用')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'banner'
        verbose_name = '轮播图'
        verbose_name_plural = '轮播图'
        ordering = ['sort_order']

    def __str__(self):
        return self.title


class BrowseHistory(models.Model):
    """浏览记录"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='商品')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='浏览时间')

    class Meta:
        db_table = 'browse_history'
        verbose_name = '浏览记录'
        verbose_name_plural = '浏览记录'
        unique_together = ['user', 'product']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.product.name}"


class VaccineCertificate(models.Model):
    """疫苗证明"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='vaccine_certificates', verbose_name='商品')
    vaccine_name = models.CharField(max_length=100, verbose_name='疫苗名称')
    vaccination_date = models.DateField(verbose_name='接种日期')
    expiry_date = models.DateField(verbose_name='有效期')
    certificate_number = models.CharField(max_length=50, unique=True, verbose_name='证书编号')
    issuing_authority = models.CharField(max_length=100, verbose_name='发证机构')
    veterinarian = models.CharField(max_length=50, verbose_name='兽医师')
    notes = models.TextField(null=True, blank=True, verbose_name='备注')
    certificate_image = models.URLField(max_length=1000, null=True, blank=True, verbose_name='证书图片')
    is_active = models.BooleanField(default=True, verbose_name='是否有效')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'vaccine_certificate'
        verbose_name = '疫苗证明'
        verbose_name_plural = '疫苗证明'
        ordering = ['-vaccination_date']

    def __str__(self):
        return f"{self.product.name} - {self.vaccine_name}"

    @property
    def is_expired(self):
        """检查疫苗是否过期"""
        from django.utils import timezone
        return timezone.now().date() > self.expiry_date

    @property
    def days_until_expiry(self):
        """距离过期还有多少天"""
        from django.utils import timezone
        delta = self.expiry_date - timezone.now().date()
        return delta.days if delta.days > 0 else 0
