
export function formatSensorValue(value, dataType, configList) {
  if (value === null || value === undefined || value === '') {
    return '-';
  }
  const num = parseFloat(value);
  if (isNaN(num)) {
    return value;
  }
  let precision = 2;
  const valueStr = String(value);
  if (valueStr.includes('.')) {
    const decimalPart = valueStr.split('.')[1];
    const trimmedDecimal = decimalPart.replace(/0+$/, '');
    precision = trimmedDecimal.length;
  } else {
    precision = 0;
  }
  return num.toFixed(precision);
}