export default function Toast({ message, onClose }) {
  if (!message) return null
  return (
    <div className="fixed bottom-4 left-1/2 z-50 -translate-x-1/2 rounded-xl bg-red-600 px-4 py-2 text-white shadow-lg">
      <div className="flex items-center gap-3">
        <span>{message}</span>
        <button className="btn btn-ghost !text-white" onClick={onClose}>×</button>
      </div>
    </div>
  )
}
