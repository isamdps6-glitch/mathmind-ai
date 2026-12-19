/**
 * Centralised environment configuration.
 *
 * All access to `import.meta.env` lives here so the rest of the app depends on
 * a single, typed configuration object.
 */

const rawBaseUrl = import.meta.env.VITE_API_BASE_URL?.trim() ?? ''
const rawUseMock = import.meta.env.VITE_USE_MOCK_DATA?.trim().toLowerCase()

export const config = {
  /** FastAPI base URL. Empty string when no backend is configured. */
  apiBaseUrl: rawBaseUrl.replace(/\/+$/, ''),

  /**
   * Whether to serve clearly-labelled demonstration data instead of calling
   * the backend. Defaults to true when no API base URL is configured, or when
   * VITE_USE_MOCK_DATA is explicitly "true".
   */
  useMockData: rawUseMock === 'true' || (rawUseMock !== 'false' && rawBaseUrl === ''),

  get defaultStudentId() { return sessionStorage.getItem('mathmind.participant.id') || import.meta.env.VITE_DEFAULT_STUDENT_ID?.trim() || 'stu_001' },

  /**
   * Per-student access token sent as the `X-Student-Token` header. Only needed
   * when the backend runs with MATHMIND_REQUIRE_AUTH=true (real participant
   * data). Left empty for the public demo / mock mode.
   */
  get studentToken() { return sessionStorage.getItem('mathmind.participant.token') || import.meta.env.VITE_STUDENT_TOKEN?.trim() || '' },
} as const

export type AppConfig = typeof config
