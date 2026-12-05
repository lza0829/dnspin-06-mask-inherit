import React, { useEffect, useState } from "react";
import { api } from "../api.js";

export default function 正缓存格() {
  const [rows, setRows] = useState([]);
  const [态, set态] = useState(null);
  const [错, set错] = useState("");
  const 刷 = async () => {
    setRows(await api("/api/列表/正缓存格"));
    set态(await api("/api/掩码继承/态?父键=svc.local&子键=api.edge"));
  };
  useEffect(() => { 刷().catch((e) => set错(e.message)); }, []);
  const raw = rows[0] ? Object.keys(rows[0]) : [];
  // 掩继号、掩码世代先露出
  const cols = [...raw.filter((c) => ["掩继号", "掩码世代", "父键"].includes(c)), ...raw.filter((c) => !["掩继号", "掩码世代", "父键"].includes(c))];
  return (
    <div className="卡">
      <h2>正缓存格</h2>
      {态 && (
        <ul className="徽">
          <li><b>{态.掩继态 || "—"}</b><span>掩继态</span></li>
          <li><b>{态.掩码世代}</b><span>掩码世代</span></li>
          <li><b>{态.掩继号 || "—"}</b><span>掩继号</span></li>
        </ul>
      )}
      <div className="行"><button className="次" onClick={() => 刷().catch((e) => set错(e.message))}>刷新</button></div>
      {错 && <div className="错">{错}</div>}
      <table>
        <thead><tr>{cols.map((c) => <th key={c}>{c}</th>)}</tr></thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>{cols.map((c) => <td key={c}>{String(r[c])}</td>)}</tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
