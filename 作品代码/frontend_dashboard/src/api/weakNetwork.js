import request from '@/utils/request'

export function getWeakNetworkRecords(params) {
  return request({
    url: '/aulibrain/weak-network/records',
    method: 'get',
    params
  })
}

export function startWeakNetworkResend(gatewayId) {
  return request({
    url: `/aulibrain/weak-network/${gatewayId}/resend`,
    method: 'post'
  })
}

export function getWeakNetworkStatus(gatewayId) {
  return request({
    url: `/aulibrain/weak-network/${gatewayId}/status`,
    method: 'get'
  })
}
