export const alarmRules = {
  '8': { min: 18, max: 27, label: '水温', unit: '℃' },
  '4': { min: 0.5, max: 3, label: '水流量', unit: 'm³/s' },
  '2': { min: 0, max: 5, label: '雨量', unit: 'mm' },
  '5': { min: 12, max: 32, label: '温度', unit: '℃' },
  '6': { min: 35, max: 85, label: '湿度', unit: '%RH' },
  '7': { min: 0, max: 24000, label: '光照强度', unit: 'lx' }
}

export function evaluateAlarm(dataType, value) {
  const rule = alarmRules[String(dataType)]
  const numberValue = Number(value)
  if (!rule || Number.isNaN(numberValue)) return { alarmStatus: false }
  if (numberValue >= rule.min && numberValue <= rule.max) return { alarmStatus: false }

  const direction = numberValue < rule.min ? '低于下限' : '高于上限'
  return {
    alarmStatus: true,
    alarmLevel: 'warning',
    alarmThreshold: `${rule.min}~${rule.max} ${rule.unit}`,
    alarmMessage: `${rule.label}${direction}`
  }
}
