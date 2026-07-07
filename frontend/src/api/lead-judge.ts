import request from './request'

export function singleJudge(data: { content: string }) {
  return request.post('/lead-judge/single', data)
}

export function listJudgeTasks() {
  return request.get('/lead-judge/tasks')
}

export function getJudgeTask(taskId: number) {
  return request.get(`/lead-judge/tasks/${taskId}`)
}


export function createJudgeTask(data: { task_name: string; source_type: string; content?: string }) {
  return request.post('/lead-judge/tasks', data)
}

export function createJudgeTaskWithFile(formData: FormData) {
  return request.post('/lead-judge/tasks/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function getJudgeResults(taskId: number) {
  return request.get(`/lead-judge/tasks/${taskId}/results`)
}

export function convertResult(resultId: number) {
  return request.post(`/lead-judge/results/${resultId}/convert`)
}
