import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../stores/user'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'Portal',
    component: () => import('../views/portal/PortalHome.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/find-owner',
    name: 'FindOwner',
    component: () => import('../views/portal/FindOwner.vue'),
    meta: { requiresAuth: false }
  },
  // 用户端路由
  {
    path: '/user',
    children: [
      {
        path: 'login',
        name: 'UserLogin',
        component: () => import('../views/user/UserLogin.vue'),
        meta: { requiresAuth: false }
      },
      {
        path: 'home',
        name: 'UserHome',
        component: () => import('../views/user/UserHome.vue'),
        meta: { requiresAuth: true }
      },
      {
        path: 'profile',
        name: 'UserProfile',
        component: () => import('../views/user/UserProfile.vue'),
        meta: { requiresAuth: true }
      },
      {
        path: 'register',
        name: 'UserRegister',
        component: () => import('../views/user/UserRegister.vue'),
        meta: { requiresAuth: false }
      },
      {
        path: 'dog-registration',
        name: 'UserDogRegistration',
        component: () => import('../views/user/UserDogRegistration.vue'),
        meta: { requiresAuth: true }
      },
      {
        path: 'search',
        name: 'UserSearch',
        component: () => import('../views/Search.vue'),
        meta: { requiresAuth: true }
      },
      {
        path: 'dogs',
        name: 'UserDogs',
        component: () => import('../views/Dogs.vue'),
        meta: { requiresAuth: true }
      }
    ]
  },
  // 管理后台路由
  {
    path: '/admin',
    children: [
      {
        path: 'login',
        name: 'AdminLogin',
        component: () => import('../views/admin/AdminLogin.vue'),
        meta: { requiresAuth: false, requiresAdmin: false }
      },
      {
        path: 'dashboard',
        component: () => import('../views/admin/AdminDashboard.vue'),
        meta: { requiresAuth: true, requiresAdmin: true },
        children: [
          {
            path: '',
            name: 'AdminDashboard',
            component: () => import('../views/admin/Dashboard.vue')
          },
          {
            path: 'users',
            name: 'AdminUsers',
            component: () => import('../views/admin/UserManagement.vue')
          },
          {
            path: 'dogs',
            name: 'AdminDogs',
            component: () => import('../views/admin/DogManagement.vue')
          },
          {
            path: 'ai-test',
            name: 'AdminAiTest',
            component: () => import('../views/admin/AiTest.vue')
          },
          {
            path: 'dog-registration',
            name: 'AdminDogRegistration',
            component: () => import('../views/admin/DogRegistration.vue')
          },
          {
            path: 'dog-breeds',
            name: 'AdminDogBreeds',
            component: () => import('../views/admin/DogBreedManagement.vue')
          }
        ]
      }
    ]
  },
  // 兼容旧路由
  {
    path: '/login',
    redirect: '/user/login'
  },
  {
    path: '/home',
    redirect: '/user/home'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  
  // 需要认证但未登录
  if (to.meta.requiresAuth && !userStore.isLoggedIn) {
    if (to.path.startsWith('/admin')) {
      next('/admin/login')
    } else {
      next('/user/login')
    }
    return
  }
  
  // 需要管理员权限
  if (to.meta.requiresAdmin) {
    const userInfo = userStore.userInfo
    const isAdmin = userInfo?.role === 'ADMIN' || userInfo?.roles?.includes('ADMIN')
    if (!isAdmin) {
      ElMessage.warning('您没有管理员权限')
      next('/admin/login')
      return
    }
  }
  
  next()
})

export default router

