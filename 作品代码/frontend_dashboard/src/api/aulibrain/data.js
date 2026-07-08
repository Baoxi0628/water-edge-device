import request from '@/utils/request'
export function listData(query) {
  return request({
    url: '/aulibrain/sensordata/list',
    method: 'get',
    params: query
  })
}
export function getData(dataId) {
  return request({
    url: '/aulibrain/sensordata/' + dataId,
    method: 'get'
  })
}
export function addData(data) {
  return request({
    url: '/aulibrain/sensordata',
    method: 'post',
    data: data
  })
}
export function updateData(data) {
  return request({
    url: '/aulibrain/sensordata',
    method: 'put',
    data: data
  })
}
export function delData(dataId) {
  return request({
    url: '/aulibrain/sensordata/' + dataId,
    method: 'delete'
  })
}
export function listLatestDataBatch(gatewayId) {
  return request({
    url: '/aulibrain/sensordata/latest/batch/' + gatewayId,
    method: 'get'
  })
}


export function listAllData(query) {
  return request({
    url: '/aulibrain/sensordata/listAll',
    method: 'get',
    params: query
  })
}

export function getLatestGatewayStatus(gatewayId) {
  return request({
    url: '/aulibrain/sensordata/latest/gateway-status/' + gatewayId,
    method: 'get'
  })
}