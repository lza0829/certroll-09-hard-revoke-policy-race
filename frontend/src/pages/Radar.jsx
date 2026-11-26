import React, { useEffect, useState } from 'react'
import { api } from '../api'

export default function Radar() {
  const [rows, setRows] = useState([])
  const [err, setErr] = useState('')

  const load = () =>
    api('/到期雷达')
      .then(setRows)
      .catch((e) => setErr(e.message))

  useEffect(() => {
    load()
  }, [])

  return (
    <section>
      <h2>到期雷达</h2>
      <p className="hint">按站点现证失效日排队，告警水位来自簿规。</p>
      {err && <p className="err">{err}</p>}
      <div className="toolbar">
        <button type="button" onClick={load}>刷新</button>
      </div>
      <table>
        <thead>
          <tr>
            <th>站点</th>
            <th>主机</th>
            <th>指纹</th>
            <th>失效日</th>
            <th>剩余天</th>
            <th>告警</th>
            <th>站点状态</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.site_id}>
              <td>{r.name}</td>
              <td>{r.host}</td>
              <td>{r.fingerprint || '—'}</td>
              <td>{r.not_after || '—'}</td>
              <td>{r['剩余天数'] ?? '—'}</td>
              <td>
                <span className={`badge ${r['告警'] === '紧急' ? 'warn' : 'ok'}`}>{r['告警']}</span>
              </td>
              <td>{r.site_status}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  )
}
