import React, { useEffect, useState } from 'react'
import { api } from '../api'

export default function Align() {
  const [data, setData] = useState(null)
  const [err, setErr] = useState('')

  const load = () =>
    api('/对齐核读')
      .then(setData)
      .catch((e) => setErr(e.message))

  useEffect(() => {
    load()
  }, [])

  const kpis = data
    ? [
        ['换证单总数', data['换证单总数']],
        ['已收口换证单', data['已收口换证单']],
        ['宽限开窗数', data['宽限开窗数']],
        ['探针绿次数', data['探针绿次数']],
        ['探针红次数', data['探针红次数']],
        ['吊销事件数', data['吊销事件数']],
        ['有效在册证数', data['有效在册证数']],
      ]
    : []

  return (
    <section>
      <h2>对齐核读</h2>
      <p className="hint">{data?.['核读口吻'] || '对照换证、握手与吊销是否同命运。'}</p>
      {err && <p className="err">{err}</p>}
      <div className="toolbar">
        <button type="button" className="ghost" onClick={load}>刷新</button>
      </div>
      <div className="grid-kpi">
        {kpis.map(([k, v]) => (
          <div className="kpi" key={k}>
            <span>{k}</span>
            <b>{v}</b>
          </div>
        ))}
      </div>
    </section>
  )
}
