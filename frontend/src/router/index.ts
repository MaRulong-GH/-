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
  { path: '/user', children: [
    { path: 'login', name: 'UserLogin', component: () => import('../views/user/UserLogin.vue'), meta: { requiresAuth: false } },
    { path: 'home', name: 'UserHome', component: () => import('../views/user/UserHome.vue'), meta: { requiresAuth: true } },
    { path: 'profile', name: 'UserProfile', component: () => import('../views/user/UserProfile.vue'), meta: { requiresAuth: true } },
    { path: 'register', name: 'UserRegister', component: () => import('../views/user/UserRegister.vue'), meta: { requiresAuth: false } },
    { path: 'dog-registration', name: 'UserDogRegistration', component: () => import('../views/user/UserDogRegistration.vue'), meta: { requiresAuth: true } },
    { path: 'cat-registration', name: 'UserCatRegistration', component: () => import('../views/user/UserCatRegistration.vue'), meta: { requiresAuth: true } },
    { path: 'search', redirect: '/find-owner' },
    { path: 'dogs', name: 'UserDogs', component: () => import('../views/Dogs.vue'), meta: { requiresAuth: true } }
  ]},
  { path: '/admin', children: [
    { path: 'login', name: 'AdminLogin', component: () => import('../views/admin/AdminLogin.vue'), meta: { requiresAuth: false, requiresAdmin: false } },
    { path: 'dashboard', component: () => import('../views/admin/AdminDashboard.vue'), meta: { requiresAuth: true, requiresAdmin: true }, children: [
      { path: '', name: 'AdminDashboard', component: () => import('../views/admin/Dashboard.vue') },
      { path: 'users', name: 'AdminUsers', component: () => import('../views/admin/UserManagement.vue') },
      { path: 'dogs', name: 'AdminDogs', component: () => import('../views/admin/DogManagement.vue') },
      { path: 'cats', name: 'AdminCats', component: () => import('../views/admin/CatManagement.vue') },
      { path: 'ai-test', name: 'AdminAiTest', component: () => import('../views/admin/AiTest.vue') },
      { path: 'dog-registration', name: 'AdminDogRegistration', component: () => import('../views/user/UserDogRegistration.vue') },
      { path: 'cat-registration', name: 'AdminCatRegistration', component: () => import('../views/user/UserCatRegistration.vue') },
      { path: 'dog-breeds', name: 'AdminDogBreeds', component: () => import('../views/admin/DogBreedManagement.vue') },
      { path: 'cat-breeds', name: 'AdminCatBreeds', component: () => import('../views/admin/CatBreedManagement.vue') }
    ]}
  ]},
  { path: '/login', redirect: '/user/login' },
  { path: '/home', redirect: '/user/home' }
]

const router = createRouter({ history: createWebHistory(), routes })
router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  if (to.meta.requiresAuth && !userStore.isLoggedIn) {
    next(to.path.startsWith('/admin') ? '/admin/login' : '/user/login')
    return
  }
  if (to.meta.requiresAdmin) {
    const userInfo = userStore.userInfo
    const isAdmin = userInfo?.role === 'ADMIN' || userInfo?.roles?.includes('ADMIN')
    if (!isAdmin) { ElMessage.warning('您没有管理员权限'); next('/admin/login'); return }
  }
  next()
})

export default router
