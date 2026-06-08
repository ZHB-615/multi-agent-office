import { createRouter, createWebHistory } from 'vue-router'
import ChatView from '../views/ChatView.vue'
import TaskView from '../views/TaskView.vue'
import ApprovalView from '../views/ApprovalView.vue'
import NoticeView from '../views/NoticeView.vue'

const routes = [
  { path: '/', name: 'chat', component: ChatView },
  { path: '/tasks', name: 'tasks', component: TaskView },
  { path: '/approvals', name: 'approvals', component: ApprovalView },
  { path: '/notices', name: 'notices', component: NoticeView },
]

export default createRouter({
  history: createWebHistory(),
  routes
})