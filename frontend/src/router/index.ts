import { createRouter, createWebHistory } from 'vue-router'
import { getToken, isGuest, getUserInfo, removeGuest } from '@/utils/auth'

const GUEST_ONLY = ['AdminChatSessions', 'AdminChatKnowledge']

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'Home',
      component: () => import('@/views/home/HomePage.vue'),
      meta: { title: '首页', noAuth: true },
    },
    {
      path: '/login',
      name: 'Login',
      component: () => import('@/views/login/index.vue'),
      meta: { title: '登录', noAuth: true },
    },
    {
      path: '/register',
      name: 'Register',
      component: () => import('@/views/login/register.vue'),
      meta: { title: '注册', noAuth: true },
    },
    {
      path: '/admin',
      component: () => import('@/layout/AdminLayout.vue'),
      redirect: '/admin/dashboard',
      children: [
        {
          path: 'dashboard',
          name: 'AdminDashboard',
          component: () => import('@/views/dashboard/index.vue'),
          meta: { title: '仪表盘', icon: 'Odometer' },
        },
        {
          path: 'admin-dashboard',
          name: 'AdminAdminDashboard',
          component: () => import('@/views/dashboard/admin.vue'),
          meta: { title: '管理员首页', icon: 'HomeFilled' },
        },
        {
          path: 'teacher-dashboard',
          name: 'AdminTeacherDashboard',
          component: () => import('@/views/dashboard/teacher.vue'),
          meta: { title: '教师首页', icon: 'HomeFilled' },
        },
        {
          path: 'chat/sessions',
          name: 'AdminChatSessions',
          component: () => import('@/views/chat/index.vue'),
          meta: { title: '客服对话', icon: 'ChatLineSquare' },
        },
        {
          path: 'chat/knowledge',
          name: 'AdminChatKnowledge',
          component: () => import('@/views/chat/knowledge.vue'),
          meta: { title: '知识库管理', icon: 'Notebook' },
        },
        {
          path: 'crm/leads',
          name: 'AdminCrmLeads',
          component: () => import('@/views/crm/index.vue'),
          meta: { title: '意向客户', icon: 'Avatar' },
        },
        {
          path: 'employee/daily',
          name: 'AdminEmployeeDaily',
          component: () => import('@/views/employee/index.vue'),
          meta: { title: '日报管理', icon: 'Document' },
        },
        {
          path: 'student/dashboard',
          name: 'AdminStudentDashboard',
          component: () => import('@/views/student/dashboard.vue'),
          meta: { title: '学生首页', icon: 'HomeFilled' },
        },
        {
          path: 'student/list',
          name: 'AdminStudentList',
          component: () => import('@/views/student/index.vue'),
          meta: { title: '学生管理', icon: 'UserFilled' },
        },
        {
          path: 'student/leaves',
          name: 'AdminStudentLeaves',
          component: () => import('@/views/student/leaves.vue'),
          meta: { title: '请假审批', icon: 'Calendar' },
        },
        {
          path: 'student/academic',
          name: 'AdminStudentAcademic',
          component: () => import('@/views/student/academic.vue'),
          meta: { title: '学业中心', icon: 'Reading' },
        },
        {
          path: 'student/psych',
          name: 'AdminStudentPsych',
          component: () => import('@/views/student/psych.vue'),
          meta: { title: '心理关怀', icon: 'WarningFilled' },
        },
        {
          path: 'student/feedback',
          name: 'AdminStudentFeedback',
          component: () => import('@/views/student/feedback.vue'),
          meta: { title: '投诉反馈', icon: 'ChatDotSquare' },
        },
        {
          path: 'student/progress',
          name: 'AdminStudentProgress',
          component: () => import('@/views/student/progress.vue'),
          meta: { title: '进度追踪', icon: 'Timer' },
        },
        {
          path: 'student/events',
          name: 'AdminStudentEvents',
          component: () => import('@/views/student/events.vue'),
          meta: { title: '活动报名', icon: 'Calendar' },
        },
        {
          path: 'events/list',
          name: 'AdminEventsList',
          component: () => import('@/views/events/index.vue'),
          meta: { title: '活动管理', icon: 'Calendar' },
        },
        {
          path: 'events/registrations',
          name: 'AdminEventsRegistrations',
          component: () => import('@/views/events/registrations.vue'),
          meta: { title: '报名管理', icon: 'List' },
        },
        {
          path: 'events/projects',
          name: 'AdminEventsProjects',
          component: () => import('@/views/events/projects.vue'),
          meta: { title: '课程项目', icon: 'Reading' },
        },
        {
          path: 'system/users',
          name: 'AdminSystemUsers',
          component: () => import('@/views/system/user/index.vue'),
          meta: { title: '用户管理', icon: 'User', perms: 'system:user:list' },
        },
        {
          path: 'system/roles',
          name: 'AdminSystemRoles',
          component: () => import('@/views/system/role/index.vue'),
          meta: { title: '角色管理', icon: 'UserFilled', perms: 'system:role:list' },
        },
        {
          path: 'system/menus',
          name: 'AdminSystemMenus',
          component: () => import('@/views/system/menu/index.vue'),
          meta: { title: '菜单管理', icon: 'Menu', perms: 'system:menu:list' },
        },
        {
          path: 'system/depts',
          name: 'AdminSystemDepts',
          component: () => import('@/views/system/dept/index.vue'),
          meta: { title: '部门管理', icon: 'OfficeBuilding', perms: 'system:dept:list' },
        },
        {
          path: 'system/agents',
          name: 'AdminSystemAgents',
          component: () => import('@/views/system/agent/index.vue'),
          meta: { title: 'Agent管理', icon: 'Monitor', perms: 'system:agent:list' },
        },
        {
          path: 'lead-judge',
          name: 'AdminLeadJudge',
          component: () => import('@/views/lead-judge/index.vue'),
          meta: { title: '客户研判', icon: 'DataAnalysis' },
        },
        {
          path: 'lead-judge/tasks',
          name: 'AdminLeadJudgeTasks',
          component: () => import('@/views/lead-judge/tasks.vue'),
          meta: { title: '研判任务', icon: 'List' },
        },
        {
          path: 'reports/list',
          name: 'AdminReportsList',
          component: () => import('@/views/report/index.vue'),
          meta: { title: '智能报告', icon: 'DataBoard' },
        },
        {
          path: 'profile',
          name: 'Profile',
          component: () => import('@/views/profile/index.vue'),
          meta: { title: '个人中心', icon: 'User' },
        },
        {
          path: 'social/forum',
          name: 'SocialForum',
          component: () => import('@/views/social/forum.vue'),
          meta: { title: '论坛', icon: 'ChatLineSquare' },
        },
        {
          path: 'social/forum/:id',
          name: 'SocialForumDetail',
          component: () => import('@/views/social/forum-detail.vue'),
          meta: { title: '帖子详情', icon: 'ChatLineSquare' },
        },
        {
          path: 'social/friends',
          name: 'SocialFriends',
          component: () => import('@/views/social/friends.vue'),
          meta: { title: '好友', icon: 'UserFilled' },
        },
        {
          path: 'social/feed',
          name: 'SocialFeed',
          component: () => import('@/views/social/feed.vue'),
          meta: { title: '好友动态', icon: 'MilkTea' },
        },
      ],
    },
    {
      path: '/:pathMatch(.*)*',
      name: 'NotFound',
      component: () => import('@/views/error/NotFound.vue'),
      meta: { title: '页面未找到', noAuth: true },
    },
  ],
})

const ROLE_HOME: Record<string, string> = {
  STUDENT: '/admin/student/dashboard',
  VISITOR: '/admin/chat/sessions',
  EMPLOYEE: '/admin/teacher-dashboard',
  ADMIN: '/admin/admin-dashboard',
}

router.beforeEach((to, _from, next) => {
  document.title = to.meta?.title
    ? `${to.meta.title} - 粤教智能服务平台`
    : '粤教智能服务平台'
  if (to.meta?.noAuth) {
    return next()
  }
  if (isGuest()) {
    if (GUEST_ONLY.includes(to.name as string)) {
      return next()
    }
    return next('/admin/chat/sessions')
  }
  if (!getToken()) {
    return next({ path: '/login', query: { redirect: to.fullPath } })
  }
  if (to.path === '/admin' || to.path === '/admin/') {
    const u = getUserInfo()
    const home = (u?.user_type && ROLE_HOME[u.user_type]) || '/admin/dashboard'
    return next(home)
  }
  return next()
})

export default router
