import { computed } from 'vue'
import { useRoute } from 'vue-router'

/** 用户中心 / 管理后台 共用注册页时的导航上下文 */
export function useRegistrationContext() {
  const route = useRoute()
  const isAdmin = computed(() => route.path.startsWith('/admin/dashboard'))
  const backPath = computed(() => (isAdmin.value ? '/admin/dashboard' : '/user/home'))
  const backTitle = computed(() => (isAdmin.value ? '返回概览' : '返回'))
  const homeButtonText = computed(() => (isAdmin.value ? '返回管理后台' : '返回主页'))

  return { isAdmin, backPath, backTitle, homeButtonText }
}
