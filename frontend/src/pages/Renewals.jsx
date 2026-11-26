import React, { useEffect, useState } from 'react'
import { api } from '../api'

export default function Renewals() {
  const [rows, setRows] = useState([])
  const [siteId, setSiteId] = useState('1')
  const [attach, setAttach] = useState({ rid: '', fingerprint: '', common_name: '', not_before: '', not_after: '' })
  const [err, setErr] = useState('')

  const load = () =>
    api('/换证单')
      .then(setRows)
      .catch((e) => setErr(e.message))

  useEffect(() => {
    load()
  }, [])

  const create = async () => {
    setErr('')
    try {
      await api('/换证单', { method: 'POST', body: JSON.stringify({ site_id: Number(siteId), note: '' }) })
      load()
    } catch (ex) {
      setErr(ex.message)
    }
  }

  const hang = async () => {
    setErr('')
    try {
      await api(`/换证单/${Number(attach.rid)}/挂新证`, {
        method: 'POST',
        body: JSON.stringify({
          fingerprint: attach.fingerprint,
          common_name: attach.common_name,
          not_before: attach.not_before,
          not_after: attach.not_after,
        }),
      })
      load()
    } catch (ex) {
      setErr(ex.message)
    }
  }

  const openGrace = async (rid) => {
    setErr('')
    try {
      await api(`/换证单/${rid}/开宽限`, { method: 'POST', body: '{}' })
      load()
    } catch (ex) {
      setErr(ex.message)
    }
  }

  return (
    <section>
      <h2>换证单</h2>
      <p className="hint">开单、挂新证、再开双证宽限。</p>
      {err && <p className="err">{err}</p>}
      <div className="toolbar">
        <input value={siteId} onChange={(e) => setSiteId(e.target.value)} placeholder="站点编号" />
        <button type="button" onClick={create}>开换证单</button>
        <button type="button" className="ghost" onClick={load}>刷新</button>
      </div>
      <div className="toolbar">
        <input placeholder="单号编号" value={attach.rid} onChange={(e) => setAttach({ ...attach, rid: e.target.value })} />
        <input placeholder="新证指纹" value={attach.fingerprint} onChange={(e) => setAttach({ ...attach, fingerprint: e.target.value })} />
        <input placeholder="通用名" value={attach.common_name} onChange={(e) => setAttach({ ...attach, common_name: e.target.value })} />
        <label className="field">
          <span>生效日</span>
          <input type="date" value={attach.not_before} onChange={(e) => setAttach({ ...attach, not_before: e.target.value })} />
        </label>
        <label className="field">
          <span>失效日</span>
          <input type="date" value={attach.not_after} onChange={(e) => setAttach({ ...attach, not_after: e.target.value })} />
        </label>
        <button type="button" onClick={hang}>挂新证</button>
      </div>
      <table>
        <thead>
          <tr>
            <th>编号</th>
            <th>流水</th>
            <th>站点</th>
            <th>状态</th>
            <th>旧证</th>
            <th>新证</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.id}>
              <td>{r.id}</td>
              <td>{r.serial}</td>
              <td>{r.site_name}</td>
              <td>{r.status}</td>
              <td>{r.old_cert_id || '—'}</td>
              <td>{r.new_cert_id || '—'}</td>
              <td>
                {r.status === '换证中' && (
                  <button type="button" className="ghost" onClick={() => openGrace(r.id)}>开宽限</button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  )
}
