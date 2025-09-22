<template>
  <el-container class="main-layout">
    <Header />
    <el-main class="main-content">
      <router-view />
    </el-main>
    <el-footer class="footer">
      <div class="footer-content">
        <div class="footer-info">
          <div class="footer-logo">
            <h3>🐾 宠物商店</h3>
            <p>为您的宠物提供最优质的商品和服务</p>
          </div>
          <div class="footer-links">
            <div class="link-group">
              <h4>商品分类</h4>
              <ul>
                <li><a href="/products?category=14">狗狗用品</a></li>
                <li><a href="/products?category=15">猫咪用品</a></li>
                <li><a href="/products?category=16">水族用品</a></li>
                <li><a href="/products?category=22">宠物粮食</a></li>
              </ul>
            </div>
            <div class="link-group">
              <h4>客户服务</h4>
              <ul>
                <li><a href="/help">帮助中心</a></li>
                <li><a href="/contact">联系我们</a></li>
                <li><a href="/shipping">配送说明</a></li>
                <li><a href="/return">退换货政策</a></li>
              </ul>
            </div>
            <div class="link-group">
              <h4>关于我们</h4>
              <ul>
                <li><a href="/about">公司介绍</a></li>
                <li><a href="/careers">招聘信息</a></li>
                <li><a href="/news">新闻动态</a></li>
                <li><a href="/privacy">隐私政策</a></li>
              </ul>
            </div>
          </div>
        </div>
        <div class="footer-bottom">
          <p>&copy; 2024 宠物商店 版权所有 | 让每个宠物都能享受最好的生活</p>
        </div>
      </div>
    </el-footer>
  </el-container>
</template>

<script setup>
import Header from './Header.vue'
</script>

<style scoped>
.main-layout {
  min-height: 100vh;
}

.main-content {
  padding: 0;
  min-height: calc(100vh - 120px);
}

.footer {
  background: linear-gradient(135deg, #2c3e50, #34495e);
  color: #ecf0f1;
  padding: 0;
}

.footer-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.footer-info {
  display: grid;
  grid-template-columns: 1fr 2fr;
  gap: 60px;
  padding: 60px 0 40px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.footer-logo h3 {
  font-size: 2rem;
  margin-bottom: 15px;
  color: #3498db;
  font-weight: bold;
}

.footer-logo p {
  color: #bdc3c7;
  font-size: 1.1rem;
  line-height: 1.6;
  margin: 0;
}

.footer-links {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 40px;
}

.link-group h4 {
  color: #3498db;
  font-size: 1.2rem;
  margin-bottom: 20px;
  font-weight: 600;
}

.link-group ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.link-group li {
  margin-bottom: 12px;
}

.link-group a {
  color: #bdc3c7;
  text-decoration: none;
  font-size: 0.95rem;
  transition: color 0.3s ease;
}

.link-group a:hover {
  color: #3498db;
}

.footer-bottom {
  text-align: center;
  padding: 30px 0;
}

.footer-bottom p {
  margin: 0;
  color: #95a5a6;
  font-size: 0.9rem;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .footer-info {
    grid-template-columns: 1fr;
    gap: 40px;
    padding: 40px 0 30px;
  }
  
  .footer-links {
    grid-template-columns: 1fr;
    gap: 30px;
  }
  
  .footer-logo {
    text-align: center;
  }
  
  .footer-bottom {
    padding: 20px 0;
  }
}
</style>
