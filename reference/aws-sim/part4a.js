function delBtn(coll, id) {
  return `<button class="mini danger" data-del="${coll}:${id}">删</button>`;
}

function tbl(title, cols, rows, empty) {
  return `<div class="card"><h3>${esc(title)}</h3>${rows.length
    ? `<div class="table-wrap"><table><thead><tr>${cols.map(c => `<th>${esc(c)}</th>`).join('')}</tr></thead><tbody>${rows.map(r => `<tr>${r.map(c => `<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`
    : `<div class="empty">${esc(empty)}</div>`}</div>`;
}

function stationTables(key) {
  const s = state;
  if (key === 'vpc') {
    return tbl('VPC', ['Name', 'CIDR', '操作'], s.vpcs.map(v => [esc(v.name), esc(v.cidr), delBtn('vpcs', v.id)]), '还没有 VPC')
      + tbl('子网', ['Name', 'CIDR', 'AZ', '类型', '操作'], s.subnets.map(x => [esc(x.name), esc(x.cidr), esc(x.az), x.public ? '公有' : '私有', delBtn('subnets', x.id)]), '还没有子网')
      + tbl('互联网网关', ['Name', 'VPC', '操作'], s.igws.map(g => [esc(g.name), esc(s.vpcs.find(v => v.id === g.vpcId)?.name || '-'), delBtn('igws', g.id)]), '还没有 IGW')
      + tbl('路由表', ['Name', '路由', '关联子网', '操作'], s.rts.map(r => [esc(r.name), r.routes.map(x => `${esc(x.dest)} → ${esc(s.igws.find(g => g.id === x.target)?.name || x.target)}`).join('<br>'), r.associations.map(id => esc(s.subnets.find(x => x.id === id)?.name || id)).join('<br>'), delBtn('rts', r.id)]), '还没有路由表')
      + tbl('安全组', ['Name', '入站规则', '操作'], s.sgs.map(g => [esc(g.name), g.ingress.map(r => `${r.port} ← ${esc(r.source)}`).join('<br>'), delBtn('sgs', g.id)]), '还没有安全组');
  }
  if (key === 'ec2') {
    return tbl('密钥对', ['Name', '操作'], s.keys.map(k => [esc(k.name), delBtn('keys', k.id)]), '还没有密钥对')
      + tbl('EC2 实例', ['Name', '类型', '子网', 'AZ', 'SG', '密钥', 'User-Data', '操作'], s.instances.map(i => {
        const sub = s.subnets.find(x => x.id === i.subnetId);
        const sg = s.sgs.find(x => x.id === i.sgId);
        return [esc(i.name), esc(i.type), esc(sub?.name || '-'), esc(sub?.az || '-'), esc(sg?.name || '-'), esc(i.keyName), i.userData ? '有' : '无', delBtn('instances', i.id)];
      }), '还没有实例');
  }
  if (key === 'storage') {
    return tbl('S3 桶', ['Name', '版本控制', '标签', '对象', '操作'], s.buckets.map(b => [esc(b.name), b.versioning ? '开' : '关', `Name=${esc(b.tags?.Name || '-')}<br>Env=${esc(b.tags?.Env || '-')}`, b.objects.map(esc).join('<br>') || '-', delBtn('buckets', b.id)]), '还没有 S3 桶')
      + tbl('EFS', ['Name', '挂载点', '标签', '操作'], s.efs.map(e => [esc(e.name), e.mounts.map(m => esc(s.subnets.find(x => x.id === m.subnetId)?.name || m.subnetId)).join('<br>'), `Name=${esc(e.tags?.Name || '-')}<br>Env=${esc(e.tags?.Env || '-')}`, delBtn('efs', e.id)]), '还没有 EFS');
  }
  if (key === 'elb') {
    return tbl('目标组', ['Name', '协议:端口', '健康检查', '已注册', '操作'], s.tgs.map(t => [esc(t.name), `${esc(t.protocol)}:${t.port}`, esc(t.healthPath), t.targets.map(id => esc(s.instances.find(x => x.id === id)?.name || id)).join('<br>') || '-', delBtn('tgs', t.id)]), '还没有目标组')
      + tbl('ALB', ['Name', 'Scheme', '类型', '子网', '监听器', '操作'], s.albs.map(a => [esc(a.name), esc(a.scheme), esc(a.type), a.subnetIds.map(id => esc(s.subnets.find(x => x.id === id)?.name || id)).join('<br>'), `${a.listener?.port} → ${esc(s.tgs.find(x => x.id === a.listener?.tgId)?.name || '-')}`, delBtn('albs', a.id)]), '还没有 ALB')
      + tbl('启动模板', ['Name', '类型', '密钥', 'SG', '操作'], s.lts.map(l => [esc(l.name), esc(l.type), esc(l.keyName), esc(s.sgs.find(x => x.id === l.sgId)?.name || '-'), delBtn('lts', l.id)]), '还没有启动模板')
      + tbl('Auto Scaling 组', ['Name', 'min/max/desired', '子网', '目标组', '策略', '操作'], s.asgs.map(a => [esc(a.name), `${a.min}/${a.max}/${a.desired}`, a.subnetIds.map(id => esc(s.subnets.find(x => x.id === id)?.name || id)).join('<br>'), esc(s.tgs.find(x => x.id === a.tgId)?.name || '-'), a.policy ? `${esc(a.policy.metric)} ${a.policy.target}` : '无', delBtn('asgs', a.id)]), '还没有 ASG');
  }
  if (key === 'rds') {
    return tbl('RDS 实例', ['Name', '引擎', '规格', '存储', 'Public', 'SG', '表', '操作'], s.rds.map(d => [esc(d.name), esc(d.engine), esc(d.class), d.storage + 'GB', d.public ? '是' : '否', esc(s.sgs.find(x => x.id === d.sgId)?.name || '-'), d.table ? 'RdsKillsTest' : (d.dbCreated ? '有库无表' : '未初始化'), delBtn('rds', d.id)]), '还没有 RDS')
      + tbl('CloudWatch 告警', ['Name', '指标', '阈值', '操作'], s.cw.map(a => [esc(a.name), esc(a.metric), a.threshold, delBtn('cw', a.id)]), '还没有告警');
  }
  return '';
}

const stationTips = {
  vpc: '顺序：VPC → 4 个子网 → IGW（创建并附加）→ 路由表（加 0.0.0.0/0 + 关联公有子网）→ 安全组。',
  ec2: '顺序：密钥对 → 两台实例。实例要选对子网、SG、密钥，User data 必须填。',
  storage: '顺序：S3 桶（版本控制 + 标签 + 对象）→ EFS（私有子网挂载点 + 标签）。',
  elb: '顺序：目标组（注册实例）→ ALB（两个公有子网 + 监听器）→ 启动模板 → ASG（两个子网 + 目标组）→ 伸缩策略。',
  rds: '顺序：RDS（私有子网 + 标签 + 不开 Public）→ SQL 初始化 → CloudWatch 告警。'
};

function renderStation(key) {
  const m = stationMeta[key];
  const checks = checkDefs[key].map(d => Object.assign({}, d, { pass: d.test(state) }));
  const score = checks.reduce((a, c) => a + (c.pass ? c.pts : 0), 0);
  const max = checks.reduce((a, c) => a + c.pts, 0);
  $('#panel-' + key).innerHTML = `
    <div class="page-head">
      <div><div class="eyebrow">STATION ${m.n}</div><h2>${m.title}</h2><p>${m.sub}</p></div>
      <div class="score-ring"><b>${score}</b><span>/ ${max}</span></div>
    </div>
    <div class="check-strip">${checks.map(c => `<span class="pill ${c.pass ? 'ok' : 'bad'}">${c.pass ? 'PASS' : 'FAIL'} ${esc(c.label)}</span>`).join('')}</div>
    <div class="warn">${esc(stationTips[key])}</div>
    <div class="cols" style="margin-top:14px">
      <div class="col">${formDefs[key].map(renderForm).join('')}</div>
      <div class="col">${stationTables(key)}</div>
    </div>`;
}

function panelScore() {
  return Object.keys(checkDefs).reduce((total, key) =>
    total + checkDefs[key].reduce((sum, d) => sum + (d.test(state) ? d.pts : 0), 0), 0);
}

function archChecked(d) {
  return d.auto ? !!d.test(state) : !!state.deliverables[d.key];
}

function archScore() {
  return archDefs.reduce((sum, d) => sum + (archChecked(d) ? 2.5 : 0), 0);
}

function updateHUD() {
  const p = panelScore(), a = archScore(), t = Math.round(p + a);
  const hs = $('#hudScore'); if (hs) hs.textContent = t;
  const et = $('#examTotal'); if (et) et.textContent = t;
  const ps = $('#panelScore'); if (ps) ps.textContent = p;
  const as = $('#archScore'); if (as) as.textContent = a.toFixed(1);
}

function currentPlanIndex(elapsedSec) {
  if (elapsedSec == null || elapsedSec < 0) return -1;
  let cum = 0;
  for (let i = 0; i < examPlan.length; i++) {
    const start = cum * 60, end = (cum + examPlan[i].min) * 60;
    if (elapsedSec >= start && elapsedSec < end) return i;
    cum += examPlan[i].min;
  }
  return elapsedSec >= 360 * 60 ? examPlan.length : -1;
}

function examResultHtml() {
  const r = state.lastResult;
  if (!r) return '<div class="empty">还没交卷。建完五站、打完架构清单，点“交卷判分”结算。</div>';
  const rows = Object.keys(checkDefs).map(k => {
    const st = r.stations[k] || { got: 0, max: 0 };
    return `<span class="pill ${st.got === st.max ? 'ok' : 'bad'}">${esc(stationMeta[k].title)} ${st.got}/${st.max}</span>`;
  }).join('');
  const advice = r.total >= 90 ? '稳了。闭卷再打一遍，目标 90 分钟内五站全绿。'
    : r.total >= 60 ? '及格线以上。去架构 40 把手工交付补齐，再刷一遍排障。'
    : '先回站 1 把 FAIL 项逐条补齐，别急着交卷。';
  return `<div class="stats" style="margin:6px 0 12px">
      <div class="stat"><b>${r.total}</b><span>总分 /100</span></div>
      <div class="stat"><b>${r.panel}</b><span>面板 /60</span></div>
      <div class="stat"><b>${r.arch.toFixed(1)}</b><span>架构 /40</span></div>
      <div class="stat"><b>${fmtHMS(r.elapsed)}</b><span>已用时间</span></div>
    </div>
    <div class="check-strip">${rows}</div>
    <p style="color:var(--muted);font-size:12.5px;margin:8px 0 0">${advice}</p>`;
}

function renderExam() {
  const total = Math.round(panelScore() + archScore());
  $('#panel-exam').innerHTML = `
    <div class="hero">
      <div class="eyebrow">第三届山东省职业技能大赛 · 云计算项目 · 济南</div>
      <h1>AWS 全真考场 · 五站通关模拟器</h1>
      <p>还原控制台流程、字段、命名、标签和判分逻辑。真实开机 / SSH / 服务 / 日志请用本机 <code>cloudlab</code> 虚机补——模拟器不模拟真实网络和计费。</p>
      <div class="stats">
        <div class="stat"><b>60</b><span>面板分 · 五站</span></div>
        <div class="stat"><b>40</b><span>架构分 · 16 条</span></div>
        <div class="stat"><b id="examTotal">${total}</b><span>当前总分</span></div>
        <div class="stat"><b id="examTimer">06:00:00</b><span>模拟倒计时</span></div>
      </div>
      <div class="actions">
        <button class="btn primary" id="startExamBtn">开始 6 小时模拟考</button>
        <button class="btn" id="resetExamBtn">重置计时</button>
        <button class="btn danger" id="submitExamBtn">交卷判分</button>
      </div>
      <div id="examStatus" class="status"></div>
    </div>
    <div class="card">
      <h3>考场 6 小时脚本（8:30–14:30）</h3>
      <div class="table-wrap"><table><thead><tr><th>时间</th><th>干什么</th><th>完工标志</th></tr></thead><tbody>
        ${examPlan.map((p, i) => `<tr data-i="${i}"><td>${p.time}</td><td>${p.task}</td><td>${p.done}</td></tr>`).join('')}
      </tbody></table></div>
      <div class="warn"><b>13:40 必须停手做交付：</b>标签普查 + 拓扑图 + 三行说明。这 30 分钟决定架构分里最便宜的那一截。</div>
    </div>
    <div class="card">
      <h3>怎么用</h3>
      <ol class="howto">
        <li><b>教程模式</b>开着：每个表单下面会显示标准值，照着填。</li>
        <li>按 <b>站 1 → 站 5</b> 顺序建；每建完一组，点右侧“检查本站”。</li>
        <li>五站全绿后，去 <b>架构 40</b> 把手工交付项打勾。</li>
        <li>想模拟考场：点“开始 6 小时模拟考”，按表推进，13:40 停手。</li>
        <li>练完一轮点“重置”，闭卷再来一遍。</li>
        <li>进度自动存在浏览器里；换浏览器或清缓存会丢，练完截个图。</li>
      </ol>
    </div>
    <div class="card">
      <h3>交卷判分</h3>
      <div id="examResult">${examResultHtml()}</div>
      <p style="color:var(--muted);font-size:12px;margin:10px 0 0">交卷只结算，不锁资源；补完可以再交一次。</p>
    </div>`;
  updateTimer();
}

function updateTimer() {
  const hud = $('#hudTimer');
  if (!hud) return;
  if (!state.examStart) {
    hud.textContent = '06:00:00';
    const et = $('#examTimer'); if (et) et.textContent = '06:00:00';
    const st = $('#examStatus'); if (st) st.textContent = '还没开始。点“开始 6 小时模拟考”进入考场节奏。';
    return;
  }
  const elapsed = Math.floor((Date.now() - state.examStart) / 1000);
  const remain = Math.max(0, 6 * 3600 - elapsed);
  const t = fmtHMS(remain);
  hud.textContent = t;
  const et = $('#examTimer'); if (et) et.textContent = t;
  const st = $('#examStatus');
  if (st) {
    if (elapsed >= 6 * 3600) st.innerHTML = '<b class="red">考试结束。</b> 停手，等裁判。';
    else if (elapsed >= 5 * 3600 + 10 * 60) st.innerHTML = '<b class="red">13:40 到了：停手做交付！</b> 标签普查 + 拓扑图 + 三行说明。';
    else {
      const idx = currentPlanIndex(elapsed);
      st.innerHTML = `已用 ${fmtHMS(elapsed)} · 现在应做：<b>${idx >= 0 && idx < examPlan.length ? examPlan[idx].task : '按表推进'}</b>`;
    }
  }
  const idx = currentPlanIndex(elapsed);
  $$('#panel-exam tr[data-i]').forEach(tr => tr.classList.toggle('now', +tr.dataset.i === idx));
}

function renderArch() {
  const n = archDefs.filter(archChecked).length;
  $('#panel-arch').innerHTML = `
    <div class="page-head">
      <div><div class="eyebrow">ARCHITECTURE</div><h2>架构分 40 交付清单</h2><p>官方样例 5 条合计 9 分；其余按“达到行业标准”判。这里按 16 条 × 2.5 训练，正式评分以裁判为准。</p></div>
      <div class="score-ring"><b>${(n * 2.5).toFixed(1)}</b><span>/ 40</span></div>
    </div>
    <div class="card">
      ${archDefs.map((d, i) => {
        const checked = archChecked(d);
        return `<div class="arch-row">
          <div class="arch-mark">${d.auto ? '<span class="auto">自动</span>' : `<input type="checkbox" data-arch-manual="${d.key}" ${checked ? 'checked' : ''}>`}</div>
          <div class="arch-body"><b>${i + 1}. ${esc(d.label)}</b><small>${d.auto ? '由当前资源自动判定' : (checked ? '已确认' : '交付时手动确认')}</small></div>
          <div class="arch-state">${checked ? '<span class="ok-text">✓ 达成</span>' : '<span class="bad-text">✕ 未达成</span>'}</div>
        </div>`;
      }).join('')}
    </div>
    <div class="card">
      <h3>三行说明模板</h3>
      <pre id="threeLines">用了什么：VPC(2AZ/4子网) + ALB + ASG(2-4) + EC2(Server) + RDS(MySQL) + EFS(日志)
为什么：ELB 分摊 5 并发限制，ASG 按 CPU 扩容，RDS 托管数据，EFS 集中日志，双 AZ 防单点
怎么验证：ALB 域名 200；ab -n 200 -c 20 观察 503→扩容→200；RDS 有 RdsKillsTest 表；两台 EC2 看到同一日志</pre>
      <button class="btn" data-copy="threeLines">复制模板</button>
    </div>`;
}
