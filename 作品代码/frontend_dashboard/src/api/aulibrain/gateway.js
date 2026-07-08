import request from '@/utils/request'
export function listGateway(query) {
  return request({
    url: '/aulibrain/gateway/list',
    method: 'get',
    params: query
  })
}
export function listAllGateway(query) {
  return request({
    url: '/aulibrain/gateway/listAll',
    method: 'get',
    params: query
  })
}
export function getGateway(gatewayId) {
  return request({
    url: '/aulibrain/gateway/' + gatewayId,
    method: 'get'
  })
}
export function addGateway(data) {
  return request({
    url: '/aulibrain/gateway',
    method: 'post',
    data: data
  })
}
export function updateGateway(data) {
  return request({
    url: '/aulibrain/gateway',
    method: 'put',
    data: data
  })
}
export function delGateway(gatewayId) {
  return request({
    url: '/aulibrain/gateway/' + gatewayId,
    method: 'delete'
  })
}
export function enterTransparent(gatewayId) {
  return request({
    url: '/aulibrain/gateway/enterTransparent/' + gatewayId,
    method: 'put'
  })
}
export function exitTransparent(gatewayId) {
  return request({
    url: '/aulibrain/gateway/exitTransparent/' + gatewayId,
    method: 'get'
  })
}
export function testTransparentLog(gatewayId, sessionId) {
  return request({
    url: '/aulibrain/gateway/enterTransparent/test/' + gatewayId + '/' + sessionId,
    method: 'put'
  })
}
export function timeoutExitTransparent(gatewayId) {
  return request({
    url: '/aulibrain/gateway/timeoutExitTransparent/' + gatewayId,
    method: 'get'
  })
}