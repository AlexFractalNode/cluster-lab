// German number formatting for the lab ("83,3 %").

export function pct(value: number | null | undefined, digits = 1): string {
  if (value === null || value === undefined || !Number.isFinite(value))
    return '–'
  return `${(value * 100).toFixed(digits).replace('.', ',')} %`
}

export function num(value: number | null | undefined, digits = 2): string {
  if (value === null || value === undefined || !Number.isFinite(value))
    return '–'
  return value.toFixed(digits).replace('.', ',')
}
