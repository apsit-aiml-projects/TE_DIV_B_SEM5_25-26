import { useState } from 'react'

export default function ResultTabs({ text = '', summary = '' }) {
  const [tab, setTab] = useState('text')
  const active = (t) => (t === tab ? 'btn-primary' : 'btn-ghost')

  return (
    <div className="card space-y-4">
      <div className="flex gap-2">
        <button
          className={`btn ${active('text')}`}
          onClick={() => setTab('text')}
        >
          Text
        </button>
        <button
          className={`btn ${active('summary')}`}
          onClick={() => setTab('summary')}
        >
          Summary
        </button>
      </div>
      {tab === 'text' ? (
        <textarea className="textarea w-full" defaultValue={text} />
      ) : (
        <textarea className="textarea w-full" defaultValue={summary} />
      )}
      <div className="flex gap-2">
        <button
          className="btn btn-ghost"
          onClick={() =>
            navigator.clipboard.writeText(tab === 'text' ? text : summary)
          }
        >
          Copy
        </button>
        <a
          className="btn btn-ghost"
          download={`${tab}.txt`}
          href={`data:text/plain;charset=utf-8,${encodeURIComponent(
            tab === 'text' ? text : summary
          )}`}
        >
          Download
        </a>
      </div>
    </div>
  )
}
