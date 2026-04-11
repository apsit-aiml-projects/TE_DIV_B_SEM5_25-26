import { create } from 'zustand'

export const useProcessStore = create((set) => ({
  file: null,
  result: null,
  loading: false,
  progress: 0,
  error: null,

  setFile: (file) => set({ file }),
  setProgress: (progress) => set({ progress }),
  setResult: (result) => set({ result }),
  setError: (error) => set({ error }),
  setLoading: (loading) => set({ loading }),
  reset: () => set({ file: null, result: null, loading: false, progress: 0, error: null }),
}))
