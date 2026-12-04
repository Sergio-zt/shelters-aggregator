export function resolveApiMode(value: unknown): 'http' | 'mock' {
  return value === 'mock' ? 'mock' : 'http';
}
