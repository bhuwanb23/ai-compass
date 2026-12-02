const listeners = new Set()
let pendingRequests = 0

function notify() {
  for (const listener of listeners) listener()
}

export function beginApiRequest() {
  pendingRequests += 1
  notify()
  let ended = false

  return function endApiRequest() {
    if (ended) return
    ended = true
    pendingRequests = Math.max(0, pendingRequests - 1)
    notify()
  }
}

export function subscribeApiActivity(listener) {
  listeners.add(listener)
  return () => listeners.delete(listener)
}

export function getApiActivitySnapshot() {
  return pendingRequests > 0
}
