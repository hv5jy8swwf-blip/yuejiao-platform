const TOKEN_KEY = 'yuejiao_access_token'
const REFRESH_TOKEN_KEY = 'yuejiao_refresh_token'
const USER_INFO_KEY = 'yuejiao_user_info'
const GUEST_KEY = 'yuejiao_is_guest'
const GUEST_TOKEN_KEY = 'yuejiao_guest_token'
const GUEST_SESSIONS_KEY = 'yuejiao_guest_sessions'
const GUEST_LAST_SESSION_KEY = 'yuejiao_last_session_id'
const GUEST_WELCOMED_KEY = 'yuejiao_guest_welcomed'

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY)
}

export function setToken(token: string) {
  localStorage.setItem(TOKEN_KEY, token)
}

export function getRefreshToken(): string | null {
  return localStorage.getItem(REFRESH_TOKEN_KEY)
}

export function setRefreshToken(token: string) {
  localStorage.setItem(REFRESH_TOKEN_KEY, token)
}

export function getUserInfo(): any | null {
  const info = localStorage.getItem(USER_INFO_KEY)
  return info ? JSON.parse(info) : null
}

export function setUserInfo(info: any) {
  localStorage.setItem(USER_INFO_KEY, JSON.stringify(info))
}

export function removeToken() {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(REFRESH_TOKEN_KEY)
  localStorage.removeItem(USER_INFO_KEY)
  localStorage.removeItem(GUEST_KEY)
  localStorage.removeItem(GUEST_TOKEN_KEY)
}

export function isGuest(): boolean {
  return localStorage.getItem(GUEST_KEY) === 'true'
}

export function setGuest() {
  localStorage.setItem(GUEST_KEY, 'true')
}

export function removeGuest() {
  localStorage.removeItem(GUEST_KEY)
}

export function getGuestToken(): string | null {
  return localStorage.getItem(GUEST_TOKEN_KEY)
}

export function setGuestToken(token: string) {
  localStorage.setItem(GUEST_TOKEN_KEY, token)
}

export function removeGuestToken() {
  localStorage.removeItem(GUEST_TOKEN_KEY)
}

export function getGuestSessions(): any[] {
  const s = localStorage.getItem(GUEST_SESSIONS_KEY)
  return s ? JSON.parse(s) : []
}

export function setGuestSessions(sessions: any[]) {
  localStorage.setItem(GUEST_SESSIONS_KEY, JSON.stringify(sessions))
}

export function getLastGuestSessionId(): string | null {
  return localStorage.getItem(GUEST_LAST_SESSION_KEY)
}

export function setLastGuestSessionId(id: string) {
  localStorage.setItem(GUEST_LAST_SESSION_KEY, id)
}

export function getGuestWelcomed(): boolean {
  return localStorage.getItem(GUEST_WELCOMED_KEY) === 'true'
}

export function setGuestWelcomed() {
  localStorage.setItem(GUEST_WELCOMED_KEY, 'true')
}
