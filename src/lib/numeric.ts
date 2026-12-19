const format = /^-?(?:\d{1,8}\/\d{1,8}|(?:\d{1,8}(?:\.\d{1,6})?|\.\d{1,6}))$/
export function numericParts(raw: string): [bigint, bigint] | null {
  const value = raw.trim().replace(/−/g, '-')
  if (value.length > 20 || !format.test(value)) return null
  if (value.includes('/')) {
    const [a, b] = value.split('/').map(BigInt)
    return b === 0n ? null : [a, b]
  }
  const negative = value.startsWith('-')
  const [whole, fraction = ''] = value.replace('-', '').split('.')
  const a = BigInt((whole || '0') + fraction) * (negative ? -1n : 1n)
  return [a, 10n ** BigInt(fraction.length)]
}
export const validNumeric = (value: string) => numericParts(value) !== null
export function equalNumeric(a: string, b: string) {
  const left = numericParts(a); const right = numericParts(b)
  return !!left && !!right && left[0] * right[1] === right[0] * left[1]
}
