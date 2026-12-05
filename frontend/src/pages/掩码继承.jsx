import React, { useEffect, useState } from "react";
import { api } from "../api.js";

const 态色 = { 已继: "#0f5c5a", 空: "#9a6b2f", 旧掩: "#a33b2a", 邻父子串: "#a33b2a", 双钉混写: "#a33b2a" };

export default function 掩码继承() {
  const [父键, set父键] = useState("svc.local");
  const [子键, set子键] = useState("api.edge");
  const [态, set态] = useState(null);
  const [证, set证] = useState([]);
  const [样, set样] = useState([]);
  const [错, set错] = useState("");
  const [回, set回] = useState("");

  const 刷 = async () => {
    set态(await api(`/api/掩码继承/态?父键=${encodeURIComponent(父键)}&子键=${encodeURIComponent(子键)}`));
    set证(await api("/api/列表/继承证"));
    set样(await api("/api/掩码继承/样张"));
  };
  useEffect(() => { 刷().catch((e) => set错(e.message)); }, [父键, 子键]);

  const 跑 = async (path, body) => {
    set错(""); set回("");
    try {
      const r = await api(path, { method: "POST", body: JSON.stringify(body) });
      set回(r);
      await 刷();
    } catch (e) { set错(e.message); }
  };

  const 徽 = 态 ? (态.掩继态 || "") : "";
  return (
    <div className="卡">
      <h2>掩码继承 <small style={{ fontSize: "0.7rem", opacity: 0.6 }}>06-mask-inherit</small></h2>

      <div className="行">
        <label>父键 <input value={父键} onChange={(e) => set父键(e.target.value)} /></label>
        <label>子键 <input value={子键} onChange={(e) => set子键(e.target.value)} /></label>
      </div>

      <div className="行">
        <button className="珀" onClick={() => 跑("/api/掩码继承/父掩改写", { 父键, 档位: "掩-新" })}>父掩改写</button>
        <button onClick={() => 跑("/api/掩码继承/子键回填", { 父键, 子键 })}>子键回填</button>
        <button className="次" onClick={() => 跑("/api/掩码继承/半写证", { 父键, 子键, 缺列: "世代" })}>半写证</button>
        <button className="次" onClick={() => 跑("/api/掩码继承/清残", {})}>清残</button>
        <button className="次" onClick={() => 刷().catch((e) => set错(e.message))}>刷新</button>
      </div>
      {错 && <div className="错">{错}</div>}

      {态 && (
        <ul className="徽">
          <li><b style={{ color: 态色[徽] || "inherit" }}>{徽 || "—"}</b><span>掩继态</span></li>
          <li><b>{态.掩码世代}</b><span>掩码世代</span></li>
          <li><b>{态.父档位}</b><span>档位</span></li>
          <li><b>{态.继承证有无}</b><span>继承证有无</span></li>
          <li><b>{态.掩继号 || "—"}</b><span>掩继号</span></li>
          <li><b>{态.落法}</b><span>落法</span></li>
        </ul>
      )}
      {态 && 态.错 && <div className="错">{态.错}</div>}

      <h3 style={{ marginTop: "1rem" }}>继承证</h3>
      <table>
        <thead>
          <tr><th>证号</th><th>父键</th><th>子键</th><th>世代</th><th>落法</th><th>新摘要</th><th>态</th></tr>
        </thead>
        <tbody>
          {证.map((r) => (
            <tr key={r.证号} style={r.态 !== "活" ? { opacity: 0.5 } : null}>
              <td>{r.证号}</td><td>{r.父键}</td><td>{r.子键}</td><td>{r.世代}</td>
              <td>{r.落法}</td><td>{r.新摘要}</td><td>{r.态}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <h3 style={{ marginTop: "1rem" }}>样张 <small style={{ opacity: 0.6 }}>可回翻</small></h3>
      <table>
        <thead>
          <tr><th>样号</th><th>类型</th><th>父键</th><th>子键</th><th>世代</th><th>说明</th><th></th></tr>
        </thead>
        <tbody>
          {样.map((r) => (
            <tr key={r.样号}>
              <td>{r.样号}</td><td>{r.类型}</td><td>{r.父键}</td><td>{r.子键}</td>
              <td>{r.世代}</td><td>{r.说明}</td>
              <td><button className="次" onClick={() => 跑("/api/掩码继承/样张回翻", { 样号: r.样号 })}>回翻</button></td>
            </tr>
          ))}
        </tbody>
      </table>

      {回 && <pre className="回">{JSON.stringify(回, null, 2)}</pre>}
    </div>
  );
}
