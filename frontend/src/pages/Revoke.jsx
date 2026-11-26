import React, { useEffect, useState } from 'react'
import { api } from '../api'

export default function Revoke() {
  const [rows, setRows] = useState([])
  const [renewalId, setRenewalId] = useState('')
  const [err, setErr] = useState('')

  const load = () =>
    api('/吊销痕')
      .then(setRows)
      .catch((e) => setErr(e.message))

  useEffect(() => {
    load()
  }, [])

  const doRevoke = async () => {
    setErr('')
    try {
      await api('/吊销痕', {
        method: 'POST',
        body: JSON.stringify({ renewal_id: Number(renewalId), note: '现场吊销' }),
      })
      load()
    } catch (ex) {
      setErr(ex.message)
    }
  }

  return (
    <section>
      <h2>吊销痕</h2>
      <p className="hint">宽限关闭后吊销旧证；硬吊销受簿规约束。</p>
      {err && <p className="err">{err}</p>}
      <div className="toolbar">
        <input value={renewalId} onChange={(e) => setRenewalId(e.target.value)} placeholder="换证单编号" />
        <button type="button" onClick={doRevoke}>吊销旧证</button>
        <button type="button" className="ghost" onClick={load}>刷新</button>
      </div>
      <table>
        <thead>
          <tr>
            <th>编号</th>
            <th>换证流水</th>
            <th>指纹</th>
            <th>动作</th>
            <th>时间</th>
            <th>备注</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.id}>
              <td>{r.id}</td>
              <td>{r.renewal_serial}</td>
              <td>{r.fingerprint}</td>
              <td>{r.action}</td>
              <td>{r.created_at}</td>
              <td>{r.note}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  )
}
