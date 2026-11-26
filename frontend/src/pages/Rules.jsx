import React, { useEffect, useState } from 'react'
import { api } from '../api'

export default function Rules() {
  const [rows, setRows] = useState([])
  const [key, setKey] = useState('宽限天数')
  const [value, setValue] = useState('')
  const [err, setErr] = useState('')

  const load = () =>
    api('/簿规')
      .then(setRows)
      .catch((e) => setErr(e.message))

  useEffect(() => {
    load()
  }, [])

  const save = async () => {
    setErr('')
    try {
      await api('/簿规', { method: 'PUT', body: JSON.stringify({ key, value }) })
      load()
    } catch (ex) {
      setErr(ex.message)
    }
  }

  return (
    <section>
      <h2>簿规</h2>
      <p className="hint">宽限天数、硬吊销与到期告警水位。</p>
      {err && <p className="err">{err}</p>}
      <div className="toolbar">
        <select value={key} onChange={(e) => setKey(e.target.value)}>
          {rows.map((r) => (
            <option key={r.key} value={r.key}>{r.key}</option>
          ))}
        </select>
        <input value={value} onChange={(e) => setValue(e.target.value)} placeholder="新值" />
        <button type="button" onClick={save}>写入</button>
        <button type="button" className="ghost" onClick={load}>刷新</button>
      </div>
      <table>
        <thead>
          <tr>
            <th>项</th>
            <th>值</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.key}>
              <td>{r.key}</td>
              <td>{r.value}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  )
}
