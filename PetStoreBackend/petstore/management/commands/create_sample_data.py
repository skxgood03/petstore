from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from petstore.models import Category, Product, Banner
from decimal import Decimal

User = get_user_model()


class Command(BaseCommand):
    help = '创建示例数据'

    def handle(self, *args, **options):
        self.stdout.write('开始创建示例数据...')

        # 创建超级用户
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@petstore.com',
                password='admin123',
                phone='13800138000'
            )
            self.stdout.write('创建超级用户: admin/admin123')

        # 创建测试用户
        if not User.objects.filter(username='testuser').exists():
            User.objects.create_user(
                username='testuser',
                email='test@petstore.com',
                password='test123',
                phone='13800138001',
                first_name='测试',
                last_name='用户'
            )
            self.stdout.write('创建测试用户: testuser/test123')

        # 创建商品分类
        categories_data = [
            {'name': '狗狗用品', 'sort_order': 1},
            {'name': '猫咪用品', 'sort_order': 2},
            {'name': '鸟类用品', 'sort_order': 3},
            {'name': '鱼类用品', 'sort_order': 4},
            {'name': '小宠用品', 'sort_order': 5},
        ]

        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={'sort_order': cat_data['sort_order']}
            )
            if created:
                self.stdout.write(f'创建分类: {category.name}')

        # 创建商品
        dog_category = Category.objects.get(name='狗狗用品')
        cat_category = Category.objects.get(name='猫咪用品')

        products_data = [
            {
                'name': '优质狗粮 成犬专用 10kg',
                'category': dog_category,
                'description': '营养均衡，适合成年犬食用的优质狗粮，含有丰富的蛋白质和维生素。',
                'price': Decimal('158.00'),
                'original_price': Decimal('198.00'),
                'stock': 100,
                'is_featured': True,
            },
            {
                'name': '猫咪罐头 金枪鱼味 85g*12罐',
                'category': cat_category,
                'description': '新鲜金枪鱼制作，口感鲜美，营养丰富，猫咪最爱。',
                'price': Decimal('89.00'),
                'original_price': Decimal('108.00'),
                'stock': 200,
                'is_featured': True,
            },
            {
                'name': '宠物自动饮水器 2.5L',
                'category': dog_category,
                'description': '智能感应，循环过滤，让宠物随时喝到新鲜水。',
                'price': Decimal('128.00'),
                'stock': 50,
                'is_featured': False,
            },
            {
                'name': '猫砂 膨润土 10L',
                'category': cat_category,
                'description': '强力吸水，快速结团，除臭效果好。',
                'price': Decimal('45.00'),
                'stock': 150,
                'is_featured': False,
            },
            {
                'name': '狗狗玩具球 橡胶材质',
                'category': dog_category,
                'description': '安全无毒橡胶材质，耐咬耐玩，帮助狗狗磨牙。',
                'price': Decimal('25.00'),
                'stock': 300,
                'is_featured': True,
            },
        ]

        for product_data in products_data:
            product, created = Product.objects.get_or_create(
                name=product_data['name'],
                defaults=product_data
            )
            if created:
                self.stdout.write(f'创建商品: {product.name}')

        # 创建轮播图
        banners_data = [
            {
                'title': '新品上市 - 优质宠物食品',
                'sort_order': 1,
            },
            {
                'title': '限时特价 - 宠物用品大促销',
                'sort_order': 2,
            },
            {
                'title': '健康宠物 - 从优质食品开始',
                'sort_order': 3,
            },
        ]

        for banner_data in banners_data:
            banner, created = Banner.objects.get_or_create(
                title=banner_data['title'],
                defaults={'sort_order': banner_data['sort_order']}
            )
            if created:
                self.stdout.write(f'创建轮播图: {banner.title}')

        self.stdout.write(self.style.SUCCESS('示例数据创建完成！'))
        self.stdout.write('管理员账号: admin/admin123')
        self.stdout.write('测试用户: testuser/test123')
