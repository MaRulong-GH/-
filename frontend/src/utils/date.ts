/** 格式化为 YYYY-MM-DD HH:mm:ss */
export function formatDateTime(value?: string | null): string {
  if (!value) return '—'
  const s = String(value).trim().replace('T', ' ')
  return s.length >= 19 ? s.slice(0, 19) : s
}
