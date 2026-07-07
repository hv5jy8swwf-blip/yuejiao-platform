import request from './request'

export function getAvailableAgents() {
  return request.get('/agents')
}

export function publicChat(data: { content: string; session_id?: string }) {
  return request.post('/public/chat', data)
}
