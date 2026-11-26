import React, { useEffect, useState } from 'react'
import { api } from '../api'

export default function Probes() {
  const [rows, setRows] = useState([])
  const [siteId, setSiteId] = useState('1')
  const [err, setErr] = useState('')

  const load = () =>
    api('/握手探针')
      .then(setRows)
      .catch((e) => setErr(e.message))

  useEffect(() => {
    load()
  }, [])

  const run = async (forceRed = false) => {
    setErr('')
    try {
      await api('/握手探针', {
        method: 'POST',
        body: JSON.stringify({ site_id: Number(siteId), force_red: forceRed }),
      })
      load()
    } catch (ex) {
      setErr(ex.message)
    }
  }

  return (
    <section>
      <h2>握手探针</h2>
      <p className="hint">对站点现证做 TLS 握手探活，结果进吊销与核读同命运。</p>
      {err && <p className="err">{err}</p>}
      <div className="toolbar">
        <input value={siteId} onChange={(e) => setSiteId(e.target.value)} placeholder="站点编号" />
        <button type="button" onClick={() => run(false)}>跑探针</button>
        <button type="button" className="ghost" onClick={load}>刷新</button>
      </div>
      <table>
        <thead>
          <tr>
            <th>编号</th>
            <th>站点</th>
            <th>证书</th>
            <th>结果</th>
            <th>说明</th>
            <th>时间</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.id}>
              <td>{r.id}</td>
              <td>{r.site_code}</td>
              <td>{r.cert_id || '—'}</td>
              <td>
                <span className={`badge ${r.result === '探针绿' ? 'ok' : 'bad'}`}>{r.result}</span>
              </td>
              <td>{r.detail}</td>
              <td>{r.created_at}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  )
}
