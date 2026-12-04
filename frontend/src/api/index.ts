import { createMockApi } from './mock';
import { createHttpApi } from './http';
import { resolveApiMode } from './mode';
export const apiMode = resolveApiMode(import.meta.env.VITE_API_MODE);
export const api =
  apiMode === 'http'
    ? createHttpApi(import.meta.env.VITE_API_BASE_URL || '/api')
    : createMockApi();
