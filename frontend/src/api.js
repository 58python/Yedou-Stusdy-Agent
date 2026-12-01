export async function sendChat(message, history = []) {
  const response = await fetch('/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, history }),
  })

  if (!response.ok) {
    let detail = ''
    try {
      const data = await response.json()
      detail = data.detail || JSON.stringify(data)
    } catch {
      detail = response.statusText
    }
    throw new Error(detail || `HTTP ${response.status}`)
  }

  const data = await response.json()
  return data.reply
}
