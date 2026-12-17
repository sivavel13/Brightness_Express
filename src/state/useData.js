import { useEffect, useState } from 'react'

export function useData(load) {
  const [state, set] = useState({ data: null, loading: true, error: null })
  const [attempt, setAttempt] = useState(0)
  useEffect(() => {
    let live = true
    set({ data: null, loading: true, error: null })
    load().then((data) => live && set({ data, loading: false, error: null }))
      .catch((error) => live && set({ data: null, loading: false, error }))
    return () => { live = false }
  }, [load, attempt])
  return { ...state, retry: () => setAttempt((a) => a + 1) }
}
