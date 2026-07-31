const JSON_HEADERS = { 'Content-Type': 'application/json' }

async function parseResponse(response) {
  const payload = await response.json().catch(() => ({}))
  if (!response.ok) {
    throw new Error(payload.detail || payload.message || '요청을 처리하지 못했습니다.')
  }
  return payload
}

function fileToBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(String(reader.result).split(',')[1])
    reader.onerror = () => reject(new Error('이미지 파일을 읽지 못했습니다.'))
    reader.readAsDataURL(file)
  })
}

export async function analyzeImage(file, routeMode = 'direct') {
  if (routeMode === 'n8n') {
  const formData = new FormData()
  formData.append('data', file)

  const response = await fetch('/n8n-webhook/mood-curator', {
    method: 'POST',
    body: formData,
  })

  return parseResponse(response)
}

  const formData = new FormData()
  formData.append('image', file)
  const response = await fetch('/api/v1/analyses/upload', {
    method: 'POST',
    body: formData,
  })
  return parseResponse(response)
}

export async function getHistory() {
  const response = await fetch('/api/v1/analyses?limit=30')
  return parseResponse(response)
}

export async function getAnalysis(id) {
  const response = await fetch(`/api/v1/analyses/${id}`)
  return parseResponse(response)
}

export async function deleteAnalysis(id) {
  const response = await fetch(`/api/v1/analyses/${id}`, { method: 'DELETE' })
  return parseResponse(response)
}
