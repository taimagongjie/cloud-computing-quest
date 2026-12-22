function fieldHtml(f) {
  const hint = state.tutorial && f.hint ? `<div class="hint">标准值：${esc(f.hint)}</div>` : '';
  if (f.type === 'select') {
    const opts = (f.options ? f.options(state) : []).map(o =>
      `<option value="${esc(o.value)}" ${o.value === f.def ? 'selected' : ''}>${esc(o.label)}</option>`
    ).join('');
    return `<label class="field"><span>${esc(f.label)}</span><select data-k="${f.k}"><option value="">— 请选择 —</option>${opts}</select>${hint}</label>`;
  }
  if (f.type === 'checks') {
    const opts = (f.options ? f.options(state) : []).map(o =>
      `<label class="chk"><input type="checkbox" data-k="${f.k}" data-multi="1" value="${esc(o.value)}"> ${esc(o.label)}</label>`
    ).join('');
    return `<div class="field"><span>${esc(f.label)}</span><div class="chks">${opts || '<span class="empty" style="padding:0">先创建上游资源</span>'}</div>${hint}</div>`;
  }
  if (f.type === 'checkbox') {
    return `<label class="chk" style="margin-top:7px"><input type="checkbox" data-k="${f.k}"> ${esc(f.label)}</label>${hint}`;
  }
  if (f.type === 'textarea') {
    return `<label class="field" style="grid-column:1/-1"><span>${esc(f.label)}</span><textarea data-k="${f.k}" rows="3" placeholder="${esc(f.placeholder || '')}"></textarea>${hint}</label>`;
  }
  return `<label class="field"><span>${esc(f.label)}</span><input type="${f.type || 'text'}" data-k="${f.k}" placeholder="${esc(f.placeholder || '')}">${hint}</label>`;
}

function renderForm(def) {
  return `<form class="card form" data-form="${def.id}">
    <div class="card-head"><div><h3>${esc(def.title)}</h3><div class="path">${esc(def.path)}</div></div></div>
    <div class="fields">${def.fields.map(fieldHtml).join('')}</div>
    <div class="form-actions"><button class="btn primary" type="submit">${esc(def.action || '创建')}</button></div>
  </form>`;
}

const formDefs = {
  vpc: [
    {
      id: 'f-vpc', title: '创建 VPC', path: 'VPC → Your VPCs → Create VPC',
      fields: [
        { k: 'name', label: 'Name 标签', hint: 'app-vpc', placeholder: 'app-vpc' },
        { k: 'cidr', label: 'IPv4 CIDR', hint: '10.10.0.0/16', placeholder: '10.10.0.0/16' }
      ],
      submit(v, s) {
        if (!v.name || !v.cidr) return { ok: false, msg: 'Name 和 CIDR 都要填' };
        if (!/^\d+\.\d+\.\d+\.\d+\/\d+$/.test(v.cidr)) return { ok: false, msg: 'CIDR 格式不对，例如 10.10.0.0/16' };
        if (s.vpcs.some(x => x.name === v.name)) return { ok: false, msg: 'VPC 名字重复' };
        s.vpcs.push({ id: uid('vpc'), name: v.name, cidr: v.cidr });
        return { ok: true, msg: `VPC ${v.name} 已创建` };
      }
    },
    {
      id: 'f-subnet', title: '创建子网', path: 'VPC → Subnets → Create subnet',
      fields: [
        { k: 'name', label: 'Name 标签', hint: 'app-public-1', placeholder: 'app-public-1' },
        { k: 'vpcId', label: 'VPC', type: 'select', options: s => s.vpcs.map(v => ({ value: v.id, label: `${v.name} (${v.cidr})` })), hint: 'app-vpc' },
        { k: 'cidr', label: 'IPv4 CIDR', hint: '10.10.1.0/24', placeholder: '10.10.1.0/24' },
        { k: 'az', label: '可用区', type: 'select', def: 'us-east-1a', options: () => ['us-east-1a', 'us-east-1b', 'us-east-1c'].map(x => ({ value: x, label: x })), hint: 'us-east-1a' },
        { k: 'public', label: '这是公有子网（稍后关联公有路由表）', type: 'checkbox' }
      ],
      submit(v, s) {
        if (!v.name || !v.vpcId || !v.cidr || !v.az) return { ok: false, msg: '名字、VPC、CIDR、AZ 都要填' };
        if (s.subnets.some(x => x.name === v.name)) return { ok: false, msg: '子网名字重复' };
        s.subnets.push({ id: uid('subnet'), name: v.name, vpcId: v.vpcId, cidr: v.cidr, az: v.az, public: !!v.public });
        return { ok: true, msg: `子网 ${v.name} 已创建` };
      }
    },
    {
      id: 'f-igw', title: '创建并附加互联网网关', path: 'VPC → Internet gateways → Create → Attach to VPC',
      fields: [
        { k: 'name', label: 'Name 标签', hint: 'app-igw', placeholder: 'app-igw' },
        { k: 'vpcId', label: '附加到 VPC', type: 'select', options: s => s.vpcs.map(v => ({ value: v.id, label: v.name })), hint: 'app-vpc' }
      ],
      submit(v, s) {
        if (!v.name || !v.vpcId) return { ok: false, msg: 'Name 和 VPC 都要选' };
        s.igws.push({ id: uid('igw'), name: v.name, vpcId: v.vpcId });
        return { ok: true, msg: `IGW ${v.name} 已创建并附加` };
      }
    },
    {
      id: 'f-rt', title: '创建公有路由表', path: 'VPC → Route tables → Create route table → Routes / Subnet associations',
      fields: [
        { k: 'name', label: 'Name 标签', hint: 'app-rt-public', placeholder: 'app-rt-public' },
        { k: 'vpcId', label: 'VPC', type: 'select', options: s => s.vpcs.map(v => ({ value: v.id, label: v.name })), hint: 'app-vpc' },
        { k: 'target', label: '0.0.0.0/0 指向', type: 'select', options: s => s.igws.map(g => ({ value: g.id, label: g.name })), hint: 'app-igw' },
        { k: 'subnetIds', label: '关联公有子网（可多选）', type: 'checks', options: s => s.subnets.filter(x => x.public).map(x => ({ value: x.id, label: `${x.name} (${x.az})` })), hint: 'app-public-1 + app-public-2' }
      ],
      submit(v, s) {
        if (!v.name || !v.vpcId || !v.target) return { ok: false, msg: 'Name、VPC、IGW 都要选' };
        const subs = v.subnetIds || [];
        if (!subs.length) return { ok: false, msg: '至少关联一个公有子网' };
        s.rts.push({ id: uid('rtb'), name: v.name, vpcId: v.vpcId, routes: [{ dest: '0.0.0.0/0', target: v.target }], associations: subs });
        return { ok: true, msg: `路由表 ${v.name} 已创建，关联 ${subs.length} 个子网` };
      }
    },
    {
      id: 'f-sg', title: '创建安全组', path: 'VPC → Security groups → Create security group → Inbound rules',
      fields: [
        { k: 'name', label: 'Name 标签', hint: 'app-sg-web（Web）/ app-sg-db（数据库）', placeholder: 'app-sg-web' },
        { k: 'vpcId', label: 'VPC', type: 'select', options: s => s.vpcs.map(v => ({ value: v.id, label: v.name })), hint: 'app-vpc' },
        { k: 'p80', label: '入站 HTTP 80（0.0.0.0/0）', type: 'checkbox' },
        { k: 'p443', label: '入站 HTTPS 443（0.0.0.0/0）', type: 'checkbox' },
        { k: 'p22', label: '入站 SSH 22（管理网段）', type: 'checkbox' },
        { k: 'p3306', label: '入站 MySQL 3306（源 = app-sg-web）', type: 'checkbox' }
      ],
      submit(v, s) {
        if (!v.name || !v.vpcId) return { ok: false, msg: 'Name 和 VPC 都要选' };
        const ingress = [];
        if (v.p80) ingress.push({ port: 80, source: '0.0.0.0/0' });
        if (v.p443) ingress.push({ port: 443, source: '0.0.0.0/0' });
        if (v.p22) ingress.push({ port: 22, source: '管理网段' });
        if (v.p3306) ingress.push({ port: 3306, source: S.sg });
        if (!ingress.length) return { ok: false, msg: '至少放行一个端口' };
        s.sgs.push({ id: uid('sg'), name: v.name, vpcId: v.vpcId, ingress });
        return { ok: true, msg: `安全组 ${v.name} 已创建` };
      }
    }
  ],
  ec2: [
    {
      id: 'f-key', title: '创建密钥对', path: 'EC2 → Key pairs → Create key pair',
      fields: [{ k: 'name', label: '密钥对名称', hint: 'app-key', placeholder: 'app-key' }],
      submit(v, s) {
        if (!v.name) return { ok: false, msg: '密钥名不能为空' };
        s.keys.push({ id: uid('key'), name: v.name });
        return { ok: true, msg: `密钥 ${v.name} 已创建（真实考场记得下载 .pem）` };
      }
    },
    {
      id: 'f-instance', title: '启动 EC2 实例', path: 'EC2 → Instances → Launch instance',
      fields: [
        { k: 'name', label: 'Name 标签', hint: 'app-web-1 / app-web-2', placeholder: 'app-web-1' },
        { k: 'type', label: '实例类型', type: 'select', def: 't3.micro', options: () => ['t3.micro', 't3.small', 't2.micro'].map(x => ({ value: x, label: x })), hint: 't3.micro' },
        { k: 'subnetId', label: '子网', type: 'select', options: s => s.subnets.map(x => ({ value: x.id, label: `${x.name} (${x.az})` })), hint: 'app-public-1 / app-public-2' },
        { k: 'sgId', label: '安全组', type: 'select', options: s => s.sgs.map(x => ({ value: x.id, label: x.name })), hint: 'app-sg-web' },
        { k: 'keyName', label: '密钥对', type: 'select', options: s => s.keys.map(x => ({ value: x.name, label: x.name })), hint: 'app-key' },
        { k: 'userData', label: 'User data（开机脚本）', type: 'textarea', placeholder: '#!/bin/bash\nyum install -y httpd\nsystemctl enable --now httpd', hint: '粘一段启动 Web 服务的脚本' }
      ],
      submit(v, s) {
        if (!v.name || !v.subnetId || !v.sgId || !v.keyName) return { ok: false, msg: 'Name、子网、SG、密钥都要选' };
        if (!v.userData) return { ok: false, msg: 'User data 不能为空（开机自启就靠它）' };
        s.instances.push({ id: uid('i'), name: v.name, type: v.type || 't3.micro', subnetId: v.subnetId, sgId: v.sgId, keyName: v.keyName, userData: v.userData, tags: { Name: v.name } });
        return { ok: true, msg: `实例 ${v.name} 已启动` };
      }
    }
  ]
};
