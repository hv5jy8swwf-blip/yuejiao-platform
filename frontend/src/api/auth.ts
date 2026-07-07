import request from './request'

export function login(data: { username: string; password: string }) {
  return request.post('/auth/login', data)
}

export function getUserInfo() {
  return request.get('/auth/me')
}

export function changePassword(data: { old_password: string; new_password: string }) {
  return request.put('/auth/password', data)
}

export function sendCode(data: { target: string; type: string }) {
  return request.post('/auth/send-code', data)
}

export function register(data: {
  username: string; password: string; real_name: string; phone: string; email?: string; code: string; user_type: string
}) {
  return request.post('/auth/register', data)
}
