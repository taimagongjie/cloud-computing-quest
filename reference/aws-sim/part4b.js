const cheatBlocks = [
  {
    title: '站 1 · VPC',
    code: `aws ec2 create-vpc --cidr-block 10.10.0.0/16 --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=app-vpc}]'
aws ec2 create-internet-gateway --tag-specifications 'ResourceType=internet-gateway,Tags=[{Key=Name,Value=app-igw}]'
aws ec2 attach-internet-gateway --internet-gateway-id <IGW> --vpc-id <VPC>
aws ec2 create-subnet --vpc-id <VPC> --cidr-block 10.10.1.0/24 --availability-zone us-east-1a --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=app-public-1}]'
# 10.10.2.0/24 us-east-1b app-public-2；10.10.11.0/24 app-private-1；10.10.12.0/24 app-private-2
aws ec2 create-route-table --vpc-id <VPC> --tag-specifications 'ResourceType=route-table,Tags=[{Key=Name,Value=app-rt-public}]'
aws ec2 create-route --route-table-id <RT> --destination-cidr-block 0.0.0.0/0 --gateway-id <IGW>
aws ec2 associate-route-table --route-table-id <RT> --subnet-id <PUB1>
aws ec2 associate-route-table --route-table-id <RT> --subnet-id <PUB2>
aws ec2 create-security-group --group-name app-sg-web --description 'web' --vpc-id <VPC>
aws ec2 authorize-security-group-ingress --group-id <SG> --protocol tcp --port 80 --cidr 0.0.0.0/0
aws ec2 authorize-security-group-ingress --group-id <SG> --protocol tcp --port 443 --cidr 0.0.0.0/0`
  },
  {
    title: '站 2 · EC2',
    code: `aws ec2 create-key-pair --key-name app-key --query 'KeyMaterial' --output text > app-key.pem
aws ec2 run-instances --image-id ami-xxxxxxxx --instance-type t3.micro --key-name app-key ^
  --security-group-ids <SG> --subnet-id <PUB1> --user-data "fileb://./userdata-web.sh" ^
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=app-web-1}]'
# 第二台换 --subnet-id <PUB2>，标签 app-web-2`
  },
  {
    title: '站 3 · S3 + EFS',
    code: `aws s3 mb s3://app-data
aws s3api put-bucket-versioning --bucket app-data --versioning-configuration Status=Enabled
aws s3api put-bucket-tagging --bucket app-data --tagging 'TagSet=[{Key=Name,Value=app-data},{Key=Env,Value=lab}]'
aws s3 cp ./site-index.html s3://app-data/index.html
aws efs create-file-system --creation-token app-efs --tags '[{"Key":"Name","Value":"app-efs"},{"Key":"Env","Value":"lab"}]'
aws efs create-mount-target --file-system-id <FS> --subnet-id <PRIV1> --security-groups <SG>`
  },
  {
    title: '站 4 · ELB + ASG',
    code: `aws elbv2 create-target-group --name app-tg-web --protocol HTTP --port 80 --vpc-id <VPC> --health-check-path /
aws elbv2 register-targets --target-group-arn <TG> --targets "Id=<I1>,Port=80" "Id=<I2>,Port=80"
aws elbv2 create-load-balancer --name app-alb --scheme internet-facing --type application --subnets <PUB1> <PUB2> --security-groups <SG>
aws elbv2 create-listener --load-balancer-arn <ALB> --protocol HTTP --port 80 --default-actions "Type=forward,TargetGroupArn=<TG>"
aws autoscaling create-launch-configuration --launch-configuration-name app-lc-web --image-id ami-xxxxxxxx --instance-type t3.micro --key-name app-key --security-groups <SG>
aws autoscaling create-auto-scaling-group --auto-scaling-group-name app-asg-web --launch-configuration-name app-lc-web --min-size 2 --max-size 4 --desired-capacity 2 --vpc-zone-identifier "<PUB1>,<PUB2>" --target-group-arns <TG>`
  },
  {
    title: '站 5 · RDS',
    code: `aws rds create-db-instance --db-instance-identifier app-db --engine mysql --db-instance-class db.t3.micro ^
  --allocated-storage 20 --master-username admin --master-user-password 'LabPassw0rd!' ^
  --tags '[{"Key":"Name","Value":"app-db"},{"Key":"Env","Value":"lab"}]'

# 建完连上去执行：
create database test;
use test;
create table RdsKillsTest(id varchar(255), value varchar(255));`
  }
];

function renderFaults() {
  const correct = faultDefs.filter((f, i) => state.faults[i] === f.a).length;
  $('#panel-faults').innerHTML = `
    <div class="page-head">
      <div><div class="eyebrow">TROUBLESHOOTING</div><h2>排障 6 树 · 选择第一反应</h2><p>先选，再看解释。六题全对，排障骨架就有了。</p></div>
      <div class="score-ring"><b>${correct}</b><span>/ ${faultDefs.length}</span></div>
    </div>
    ${faultDefs.map((f, i) => {
      const sel = state.faults[i];
      return `<div class="card fault">
        <div class="q">${i + 1}. ${esc(f.q)}</div>
        <div class="opts">${f.opts.map((o, j) => {
          const cls = sel === undefined ? '' : j === f.a ? 'right' : j === sel ? 'wrong' : '';
          return `<button class="opt ${cls}" data-fault="${i}" data-opt="${j}" ${sel !== undefined ? 'disabled' : ''}>${String.fromCharCode(65 + j)}. ${esc(o)}</button>`;
        }).join('')}</div>
        ${sel !== undefined ? `<div class="why ${sel === f.a ? 'ok' : 'bad'}"><b>${sel === f.a ? '对。' : '不对。'}</b> ${esc(f.why)}</div>` : ''}
      </div>`;
    }).join('')}
    <div class="card"><button class="btn" id="resetFaultsBtn">重做六题</button></div>`;
}

function renderCheat() {
  $('#panel-cheat').innerHTML = `
    <div class="page-head">
      <div><div class="eyebrow">CHEAT SHEET</div><h2>五站命令速查</h2><p>练习场用；考场点控制台，结构一样。Windows PowerShell 里换行用反引号，CMD 里用 ^。</p></div>
    </div>
    <div class="card">
      <h3>五个词</h3>
      <p style="color:var(--muted);font-size:13px;margin:0">VPC = 小区 · 子网 = 楼 · 安全组 = 门禁 · EC2 = 电脑 · Name 标签 = 门牌号</p>
    </div>
    ${cheatBlocks.map((b, i) => `<div class="card">
      <div class="card-head"><h3>${esc(b.title)}</h3><button class="btn" data-copy="cheat-${i}">复制</button></div>
      <pre id="cheat-${i}"><code>${esc(b.code)}</code></pre>
    </div>`).join('')}`;
}

function renderTaskPanel() {
  const tab = state.activeTab;
  const names = { vpc: '站 1 · VPC', ec2: '站 2 · EC2', storage: '站 3 · 存储', elb: '站 4 · ELB/ASG', rds: '站 5 · RDS', arch: '架构 40', faults: '排障训练', exam: '考场总览', cheat: '速查' };
  const station = $('#taskStation'), scoreEl = $('#taskScore'), checksEl = $('#taskChecks'), hintEl = $('#taskHint');
  if (!station) return;
  station.textContent = names[tab] || '考场';

  if (checkDefs[tab]) {
    const results = checkDefs[tab].map(d => Object.assign({}, d, { pass: d.test(state) }));
    const score = results.reduce((a, r) => a + (r.pass ? r.pts : 0), 0);
    const max = results.reduce((a, r) => a + r.pts, 0);
    scoreEl.textContent = `${score} / ${max}`;
    checksEl.innerHTML = results.map(r => `<div class="check ${r.pass ? 'ok' : 'bad'}">
      <span class="ico">${r.pass ? '✓' : '✕'}</span>
      <div><b>${esc(r.label)}</b><small>${r.pass ? '已达成' : esc(r.hint)}</small></div>
      <em>${r.pts}</em></div>`).join('');
    hintEl.textContent = results.every(r => r.pass) ? '本站满分。去下一站，或重置后闭卷再来。' : '按 FAIL 项逐条补；别急着往下走。';
    return;
  }

  if (tab === 'arch') {
    const n = archDefs.filter(archChecked).length;
    scoreEl.textContent = `${(n * 2.5).toFixed(1)} / 40`;
    checksEl.innerHTML = `<div class="check ${n === 16 ? 'ok' : 'bad'}"><span class="ico">${n === 16 ? '✓' : '✕'}</span><div><b>${n} / 16 条达成</b><small>自动项由资源判定；手工项在页面里打勾。</small></div><em>2.5</em></div>`;
    hintEl.textContent = '官方样例 5 条合计 9 分；本模拟器按 16 条 × 2.5 训练，正式评分以裁判为准。';
    return;
  }

  if (tab === 'faults') {
    const correct = faultDefs.filter((f, i) => state.faults[i] === f.a).length;
    scoreEl.textContent = `${correct} / ${faultDefs.length}`;
    checksEl.innerHTML = faultDefs.map((f, i) => {
      const sel = state.faults[i];
      const ok = sel === f.a;
      return `<div class="check ${sel === undefined ? '' : ok ? 'ok' : 'bad'}">
        <span class="ico">${sel === undefined ? '?' : ok ? '✓' : '✕'}</span>
        <div><b>${esc(f.q)}</b><small>${sel === undefined ? '未作答' : ok ? '答对' : esc(f.why)}</small></div></div>`;
    }).join('');
    hintEl.textContent = '先选第一反应；选完看解释。六题全对，排障骨架就有了。';
    return;
  }

  scoreEl.textContent = `${Math.round(panelScore() + archScore())} / 100`;
  checksEl.innerHTML = `<div class="check"><span class="ico">i</span><div><b>面板 ${panelScore()} / 60</b><small>五站按项给分</small></div></div>
    <div class="check"><span class="ico">i</span><div><b>架构 ${archScore().toFixed(1)} / 40</b><small>16 条交付清单</small></div></div>`;
  hintEl.textContent = '从站 1 开始；每站先照抄，再闭卷。';
}

function updateModeBtn() {
  const b = $('#modeBtn');
  if (b) b.textContent = '教程模式：' + (state.tutorial ? '开' : '关');
}

function collect(form) {
  const v = {};
  form.querySelectorAll('[data-k]').forEach(el => {
    const k = el.dataset.k;
    if (el.type === 'checkbox') {
      if (el.dataset.multi) (v[k] = v[k] || []).push(el.value);
      else v[k] = el.checked;
    } else {
      v[k] = el.value.trim();
    }
  });
  return v;
}

const formMap = {};
Object.keys(formDefs).forEach(k => formDefs[k].forEach(d => { d.station = k; formMap[d.id] = d; }));

function refreshStation() {
  Object.keys(checkDefs).forEach(renderStation);
  renderTaskPanel();
  updateHUD();
  const et = $('#examTotal'); if (et) et.textContent = Math.round(panelScore() + archScore());
}

function switchTab(name, scroll) {
  const changed = state.activeTab !== name;
  state.activeTab = name;
  save();
  $$('#tabs button').forEach(b => b.classList.toggle('active', b.dataset.tab === name));
  $$('.tab-panel').forEach(p => p.classList.toggle('active', p.id === 'panel-' + name));
  if (changed && checkDefs[name]) renderStation(name);
  if (changed && name === 'arch') renderArch();
  const btn = $('#checkBtn');
  if (btn) btn.textContent = checkDefs[name] ? '检查本站' : '查看总分';
  renderTaskPanel();
  updateHUD();
  if (scroll !== false) window.scrollTo({ top: 0, behavior: 'smooth' });
}

function renderAll() {
  renderExam();
  Object.keys(checkDefs).forEach(renderStation);
  renderArch();
  renderFaults();
  renderCheat();
  renderTaskPanel();
  updateHUD();
  updateModeBtn();
  switchTab(state.activeTab, false);
}

function fallbackCopy(text) {
  const ta = document.createElement('textarea');
  ta.value = text;
  ta.style.position = 'fixed';
  ta.style.opacity = '0';
  document.body.appendChild(ta);
  ta.select();
  let ok = false;
  try { ok = document.execCommand('copy'); } catch (e) {}
  ta.remove();
  return ok;
}

function copyText(text) {
  if (navigator.clipboard && window.isSecureContext) {
    return navigator.clipboard.writeText(text).then(() => true).catch(() => fallbackCopy(text));
  }
  return Promise.resolve(fallbackCopy(text));
}

document.addEventListener('submit', e => {
  const form = e.target.closest('form[data-form]');
  if (!form) return;
  e.preventDefault();
  const def = formMap[form.dataset.form];
  if (!def) return;
  const res = def.submit(collect(form), state);
  if (res.ok) {
    save();
    refreshStation(def.station);
    toast(res.msg, 'ok');
  } else {
    toast(res.msg, 'err');
  }
});

document.addEventListener('click', e => {
  const tabBtn = e.target.closest('#tabs button[data-tab]');
  if (tabBtn) { switchTab(tabBtn.dataset.tab); return; }

  const del = e.target.closest('[data-del]');
  if (del) {
    const parts = del.dataset.del.split(':');
    const coll = parts[0], id = parts[1];
    if (Array.isArray(state[coll])) state[coll] = state[coll].filter(x => x.id !== id);
    save();
    renderAll();
    toast('已删除');
    return;
  }

  const opt = e.target.closest('[data-fault]');
  if (opt && !opt.disabled) {
    state.faults[opt.dataset.fault] = +opt.dataset.opt;
    save();
    renderFaults();
    renderTaskPanel();
    return;
  }

  const copy = e.target.closest('[data-copy]');
  if (copy) {
    const el = document.getElementById(copy.dataset.copy);
    if (el) copyText(el.innerText || el.textContent || '').then(ok => toast(ok ? '已复制' : '复制失败，请手动选中', ok ? 'ok' : 'err'));
    return;
  }

  if (e.target.id === 'resetFaultsBtn') {
    state.faults = {};
    save();
    renderFaults();
    renderTaskPanel();
    return;
  }
  if (e.target.id === 'startExamBtn') {
    state.examStart = Date.now();
    save();
    renderExam();
    toast('6 小时模拟考开始，按表推进', 'ok');
    return;
  }
  if (e.target.id === 'submitExamBtn') {
    const elapsed = state.examStart ? Math.floor((Date.now() - state.examStart) / 1000) : 0;
    const panel = panelScore(), arch = archScore();
    const stations = {};
    Object.keys(checkDefs).forEach(k => {
      const got = checkDefs[k].reduce((sum, d) => sum + (d.test(state) ? d.pts : 0), 0);
      const max = checkDefs[k].reduce((sum, d) => sum + d.pts, 0);
      stations[k] = { got, max };
    });
    state.lastResult = { at: Date.now(), elapsed, panel, arch, total: Math.round(panel + arch), stations };
    save();
    renderExam();
    toast(`交卷：${state.lastResult.total} / 100`, state.lastResult.total >= 60 ? 'ok' : 'warn');
    return;
  }
  if (e.target.id === 'resetExamBtn') {
    state.examStart = null;
    save();
    renderExam();
    toast('计时已重置', 'warn');
    return;
  }
});

document.addEventListener('change', e => {
  const cb = e.target.closest('[data-arch-manual]');
  if (cb) {
    state.deliverables[cb.dataset.archManual] = cb.checked;
    save();
    renderArch();
    updateHUD();
    renderTaskPanel();
  }
});

$('#checkBtn').addEventListener('click', () => {
  const tab = state.activeTab;
  if (checkDefs[tab]) {
    const results = checkDefs[tab].map(d => Object.assign({}, d, { pass: d.test(state) }));
    const score = results.reduce((a, r) => a + (r.pass ? r.pts : 0), 0);
    const max = results.reduce((a, r) => a + r.pts, 0);
    toast(`本站 ${score} / ${max}`, score === max ? 'ok' : 'warn');
    renderStation(tab);
    renderTaskPanel();
    updateHUD();
  } else {
    toast(`当前总分 ${Math.round(panelScore() + archScore())} / 100`, 'ok');
    updateHUD();
    renderTaskPanel();
  }
});

$('#modeBtn').addEventListener('click', () => {
  state.tutorial = !state.tutorial;
  save();
  updateModeBtn();
  renderAll();
  toast(state.tutorial ? '教程模式：显示标准值' : '闭卷模式：标准值已隐藏', 'warn');
});

$('#resetBtn').addEventListener('click', () => {
  if (!confirm('清空所有资源和进度？')) return;
  state = blank();
  save();
  renderAll();
  toast('已重置，回到干净环境', 'ok');
});

renderAll();
setInterval(updateTimer, 1000);
