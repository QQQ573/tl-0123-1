import { createRouter, createWebHistory } from 'vue-router'
import Candidates from '../views/Candidates.vue'
import Batches from '../views/Batches.vue'

const routes = [
  { path: '/', redirect: '/candidates' },
  { path: '/candidates', name: 'Candidates', component: Candidates },
  { path: '/batches', name: 'Batches', component: Batches },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
