from django.core.management.base import BaseCommand
from django.utils import timezone
from petstore.models import Product, VaccineCertificate
from datetime import datetime, timedelta
import random
import string


class Command(BaseCommand):
    help = '为现有商品创建疫苗证明数据'

    def add_arguments(self, parser):
        parser.add_argument(
            '--count',
            type=int,
            default=50,
            help='要创建的疫苗证明数量（默认50个）'
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='清除现有的疫苗证明数据'
        )

    def handle(self, *args, **options):
        if options['clear']:
            VaccineCertificate.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('已清除所有疫苗证明数据'))

        count = options['count']
        
        # 获取所有商品
        products = list(Product.objects.all())
        if not products:
            self.stdout.write(self.style.ERROR('没有找到商品数据，请先创建商品'))
            return

        # 疫苗名称列表
        vaccine_names = [
            '狂犬病疫苗', '犬瘟热疫苗', '犬细小病毒疫苗', '犬传染性肝炎疫苗',
            '犬副流感疫苗', '犬冠状病毒疫苗', '猫三联疫苗', '猫瘟疫苗',
            '猫鼻支疫苗', '猫杯状病毒疫苗', '禽流感疫苗', '新城疫疫苗',
            '鸟痘疫苗', '鱼类病毒疫苗', '兔病毒性出血症疫苗', '兔粘液瘤疫苗'
        ]

        # 发证机构列表
        issuing_authorities = [
            '北京市动物疫病预防控制中心', '上海市动物疫病预防控制中心',
            '广州市动物疫病预防控制中心', '深圳市动物疫病预防控制中心',
            '杭州市动物疫病预防控制中心', '成都市动物疫病预防控制中心',
            '武汉市动物疫病预防控制中心', '西安市动物疫病预防控制中心',
            '南京市动物疫病预防控制中心', '天津市动物疫病预防控制中心'
        ]

        # 兽医师姓名列表
        veterinarians = [
            '张医生', '李医生', '王医生', '刘医生', '陈医生',
            '杨医生', '赵医生', '黄医生', '周医生', '吴医生',
            '徐医生', '孙医生', '马医生', '朱医生', '胡医生'
        ]

        created_count = 0
        
        for i in range(count):
            try:
                # 随机选择商品
                product = random.choice(products)
                
                # 生成证书编号
                certificate_number = self.generate_certificate_number()
                
                # 确保证书编号唯一
                while VaccineCertificate.objects.filter(certificate_number=certificate_number).exists():
                    certificate_number = self.generate_certificate_number()
                
                # 随机生成接种日期（过去1年内）
                vaccination_date = self.random_date_in_past_year()
                
                # 生成有效期（接种日期后6个月到2年）
                expiry_months = random.randint(6, 24)
                expiry_date = vaccination_date + timedelta(days=expiry_months * 30)
                
                # 创建疫苗证明
                vaccine_cert = VaccineCertificate.objects.create(
                    product=product,
                    vaccine_name=random.choice(vaccine_names),
                    vaccination_date=vaccination_date,
                    expiry_date=expiry_date,
                    certificate_number=certificate_number,
                    issuing_authority=random.choice(issuing_authorities),
                    veterinarian=random.choice(veterinarians),
                    notes=self.generate_random_notes(),
                    is_active=random.choice([True, True, True, False])  # 75%概率为有效
                )
                
                created_count += 1
                
                if created_count % 10 == 0:
                    self.stdout.write(f'已创建 {created_count} 个疫苗证明...')
                    
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'创建疫苗证明时出错: {str(e)}')
                )
                continue

        self.stdout.write(
            self.style.SUCCESS(f'成功创建了 {created_count} 个疫苗证明')
        )

    def generate_certificate_number(self):
        """生成证书编号"""
        # 格式: VC + 年份 + 月份 + 6位随机数字
        now = timezone.now()
        year = now.strftime('%Y')
        month = now.strftime('%m')
        random_digits = ''.join(random.choices(string.digits, k=6))
        return f'VC{year}{month}{random_digits}'

    def random_date_in_past_year(self):
        """生成过去一年内的随机日期"""
        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=365)
        
        time_between = end_date - start_date
        days_between = time_between.days
        random_days = random.randrange(days_between)
        
        return start_date + timedelta(days=random_days)

    def generate_random_notes(self):
        """生成随机备注"""
        notes_options = [
            '疫苗接种正常，无不良反应',
            '接种后观察30分钟，状态良好',
            '建议定期复查，注意观察宠物状态',
            '疫苗接种完成，请按时进行下次接种',
            '接种过程顺利，宠物配合度良好',
            '注意接种后护理，避免剧烈运动',
            '疫苗效果良好，免疫力正常',
            '接种记录完整，请妥善保管证明',
            '',  # 空备注
            '',
        ]
        return random.choice(notes_options)