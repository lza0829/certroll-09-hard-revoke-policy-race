import React, { useEffect, useState } from 'react'
import { api } from '../api'

export default function Grace() {
  const [rows, setRows] = useState([])
  const [err, setErr] = useState('')

  const load = () =>
    api('/双证宽限')
      .then(setRows)
      .catch((e) => setErr(e.message))

  useEffect(() => {
    load()
  }, [])

  const close = async (gid) => {
    setErr('')
    try {
      await api(`/双证宽限/${gid}/关宽限`, { method: 'POST', body: '{}' })
      load()
    } catch (ex) {
      setErr(ex.message)
    }
  }

  return (
    <section>
      <h2>双证宽限</h2>
      <p className="hint">新旧证并存时段；关宽限后新证升为现证。</p>
      {err && <p className="err">{err}</p>}
      <div className="toolbar">
        <button type="button" className="ghost" onClick={load}>刷新</button>
      </div>
      <table>
        <thead>
          <tr>
            <th>编号</th>
            <th>换证流水</th>
            <th>站点</th>
            <th>状态</th>
            <th>开窗</th>
            <th>截止</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.id}>
              <td>{r.id}</td>
              <td>{r.renewal_serial}</td>
              <td>{r.site_code}</td>
              <td>
                <span className={`badge ${r.status === '宽限开' ? 'warn' : 'ok'}`}>{r.status}</span>
              </td>
              <td>{r.opens_at}</td>
              <td>{r.closes_at}</td>
              <td>
                {r.status === '宽限开' && (
                  <button type="button" onClick={() => close(r.id)}>关宽限</button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  )
}
