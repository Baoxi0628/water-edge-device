import request from '@/utils/request'
export function listStation(query) {
  return request({
    url: '/aulibrain/station/list',
    method: 'get',
    params: query
  })
}
export function listAllStation(query) {
  return request({
    url: '/aulibrain/station/listAll',
    method: 'get',
    params: query
  })
}
export function getStation(stationId) {
  return request({
    url: '/aulibrain/station/' + stationId,
    method: 'get'
  })
}
export function addStation(data) {
  return request({
    url: '/aulibrain/station',
    method: 'post',
    data: data
  })
}
export function updateStation(data) {
  return request({
    url: '/aulibrain/station',
    method: 'put',
    data: data
  })
}
export function delStation(stationId) {
  return request({
    url: '/aulibrain/station/' + stationId,
    method: 'delete'
  })
}

