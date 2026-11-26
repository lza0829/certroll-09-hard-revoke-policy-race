import React, { useEffect, useState } from 'react'
import { api } from '../api'

const empty = {
  site_id: 1,
  fingerprint: '',
  common_name: '',
  role: '新证',
  not_before: '',
  not_after: '',
}

export default function CertBook() {
  const [rows, setRows] = useState([])
  const [form, setForm] = useState(empty)
  const [err, setErr] = useState('')

  const load = () =>
    api('/证本')
      .then(setRows)
      .catch((e) => setErr(e.message))

  useEffect(() => {
    load()
  }, [])

  const submit = async (e) => {
    e.preventDefault()
    setErr('')
    try {
      await api('/证本', { method: 'POST', body: JSON.stringify({ ...form, site_id: Number(form.site_id) }) })
      setForm(empty)
      load()
    } catch (ex) {
      setErr(ex.message)
    }
  }

  return (
    <section>
      <h2>证本</h2>
      <p className="hint">登记站点上的现证、新证与旧证指纹。</p>
      {err && <p className="err">{err}</p>}
      <form className="toolbar" onSubmit={submit}>
        <input
          placeholder="站点编号"
          value={form.site_id}
          onChange={(e) => setForm({ ...form, site_id: e.target.value })}
        />
        <input
          placeholder="指纹"
          value={form.fingerprint}
          onChange={(e) => setForm({ ...form, fingerprint: e.target.value })}
          required
        />
        <input
          placeholder="通用名"
          value={form.common_name}
          onChange={(e) => setForm({ ...form, common_name: e.target.value })}
          required
        />
        <select value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })}>
          <option value="新证">新证</option>
          <option value="现证">现证</option>
          <option value="旧证">旧证</option>
        </select>
        <label className="field">
          <span>生效日</span>
          <input
            type="date"
            value={form.not_before}
            onChange={(e) => setForm({ ...form, not_before: e.target.value })}
            required
          />
        </label>
        <label className="field">
          <span>失效日</span>
          <input
            type="date"
            value={form.not_after}
            onChange={(e) => setForm({ ...form, not_after: e.target.value })}
            required
          />
        </label>
        <button type="submit">导入证书</button>
        <button type="button" className="ghost" onClick={load}>刷新</button>
      </form>
      <table>
        <thead>
          <tr>
            <th>编号</th>
            <th>站点</th>
            <th>指纹</th>
            <th>角色</th>
            <th>生效</th>
            <th>失效</th>
            <th>状态</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.id}>
              <td>{r.id}</td>
              <td>{r.site_name}</td>
              <td>{r.fingerprint}</td>
              <td>{r.role}</td>
              <td>{r.not_before}</td>
              <td>{r.not_after}</td>
              <td>{r.status}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  )
}
