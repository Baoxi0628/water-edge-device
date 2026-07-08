import request from '@/utils/request'
export function listSensor(query) {
  return request({
    url: '/aulibrain/sensor/list',
    method: 'get',
    params: query
  })
}
export function listSensorByGatewayId(gatewayId) {
  return request({
    url: '/aulibrain/sensor/bygateway/' + gatewayId,
    method: 'get'
  })
}
export function getSensor(sensorId) {
  return request({
    url: '/aulibrain/sensor/' + sensorId,
    method: 'get'
  })
}
export function addSensor(data) {
  return request({
    url: '/aulibrain/sensor',
    method: 'post',
    data: data
  })
}
export function updateSensor(data) {
  return request({
    url: '/aulibrain/sensor',
    method: 'put',
    data: data
  })
}
export function delSensor(sensorId) {
  return request({
    url: '/aulibrain/sensor/' + sensorId,
    method: 'delete'
  })
}
