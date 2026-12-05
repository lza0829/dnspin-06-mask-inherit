import React, { useEffect, useState } from "react";
import { api } from "../api.js";

export default function 权威源() {
  const [源, set源] = useState([]);
  const [答, set答] = useState([]);
  const [态, set态] = useState(null);
  const [错, set错] = useState("");
  const 刷 = async () => {
    set源(await api("/api/列表/权威源"));
    set答(await api("/api/列表/权威答"));
    set态(await api("/api/掩码继承/态?父键=svc.local&子键=api.edge"));
  };
  useEffect(() => { 刷().catch((e) => set错(e.message)); }, []);
  const 刷回 = async () => {
    set错("");
    try {
      // 子键走继承校验入口：无证/旧掩不绿
      await api("/api/掩码继承/权威回填入口", { method: "POST", body: JSON.stringify({ 子键: "api.edge" }) });
      await 刷();
    } catch (e) { set错(e.message); }
  };
  const cols = 答[0] ? Object.keys(答[0]) : [];
  return (
    <div className="卡">
      <h2>权威源</h2>
      {态 && (
        <ul className="徽">
          <li><b>{态.掩继态 || "—"}</b><span>掩继态</span></li>
          <li><b>{态.掩码世代}</b><span>掩码世代</span></li>
          <li><b>{态.掩继号 || "—"}</b><span>掩继号</span></li>
        </ul>
      )}
      <div className="行">
        <button className="珀" onClick={刷回}>权威刷新回填</button>
        <button className="次" onClick={() => 刷().catch((e) => set错(e.message))}>刷新</button>
      </div>
      {错 && <div className="错">{错}</div>}
      <p>源：{源.map((r) => `${r.源号}/${r.态}`).join(" · ") || "无"}</p>
      <table>
        <thead><tr>{cols.map((c) => <th key={c}>{c}</th>)}</tr></thead>
        <tbody>
          {答.map((r, i) => (
            <tr key={i}>{cols.map((c) => <td key={c}>{String(r[c])}</td>)}</tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
