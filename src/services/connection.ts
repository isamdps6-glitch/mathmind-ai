import { config } from '@/config/env'
import { BackendConnection } from './backendConnection'

export const backendConnection = new BackendConnection(`${config.apiBaseUrl}/api/health`, {
  online: () => typeof navigator === 'undefined' || navigator.onLine,
})
