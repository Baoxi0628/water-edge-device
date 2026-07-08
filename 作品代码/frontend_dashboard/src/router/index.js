import { createRouter, createWebHistory } from 'vue-router'
import Layout from '@/layout'

export const coreRoutes = [
  {
    path: '/',
    component: Layout,
    redirect: '/index',
    children: [
      { path: 'index', name: 'Home', component: () => import('@/views/Home.vue'), meta: { title: '首页', icon: 'dashboard' } }
    ]
  },
  {
    path: '/water-monitor',
    component: Layout,
    redirect: '/water-monitor/station',
    meta: { title: '水利监测', icon: 'monitor' },
    children: [
      { path: 'station', name: 'Station', component: () => import('@/views/device/Station.vue'), meta: { title: '监测站点' } },
      { path: 'gateway', name: 'Gateway', component: () => import('@/views/device/Gateway.vue'), meta: { title: '边缘网关' } },
      { path: 'sensor', name: 'Sensor', component: () => import('@/views/device/Sensor.vue'), meta: { title: '感知设备' } },
      { path: 'data', name: 'SensorData', component: () => import('@/views/monitoring/SensorData.vue'), meta: { title: '监测数据' } },
      {
        path: 'weak-network',
        name: 'WeakNetworkResend',
        component: () => import('@/views/weak-network/WeakNetworkResend.vue'),
        props: route => ({ gatewayId: route.query.gatewayId }),
        meta: { title: '弱网补发' }
      }
    ]
  }
]

export default createRouter({
  history: createWebHistory(),
  routes: coreRoutes,
  scrollBehavior: () => ({ top: 0 })
})
