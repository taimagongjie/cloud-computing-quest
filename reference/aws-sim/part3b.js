formDefs.storage = [
  {
    id: 'f-bucket', title: '创建 S3 桶', path: 'S3 → Create bucket → Properties / Tags / Upload',
    fields: [
      { k: 'name', label: '桶名', hint: 'app-data（真实 AWS 加后缀）', placeholder: 'app-data' },
      { k: 'versioning', label: '开启版本控制', type: 'checkbox' },
      { k: 'tagName', label: '标签 Name', hint: 'app-data', placeholder: 'app-data' },
      { k: 'tagEnv', label: '标签 Env', hint: 'lab', placeholder: 'lab' },
      { k: 'objectKey', label: '上传对象 Key', hint: 'index.html', placeholder: 'index.html' }
    ],
    submit(v, s) {
      if (!v.name) return { ok: false, msg: '桶名不能为空' };
      if (s.buckets.some(x => x.name === v.name)) return { ok: false, msg: '桶名重复' };
      s.buckets.push({
        id: uid('s3'), name: v.name, versioning: !!v.versioning,
        tags: { Name: v.tagName || v.name, Env: v.tagEnv || '' },
        objects: v.objectKey ? [v.objectKey] : []
      });
      return { ok: true, msg: `S3 桶 ${v.name} 已创建` };
    }
  },
  {
    id: 'f-efs', title: '创建 EFS 文件系统', path: 'EFS → Create file system → Network → Mount targets',
    fields: [
      { k: 'name', label: 'Name 标签', hint: 'app-efs', placeholder: 'app-efs' },
      { k: 'vpcId', label: 'VPC', type: 'select', options: s => s.vpcs.map(v => ({ value: v.id, label: v.name })), hint: 'app-vpc' },
      { k: 'subnetIds', label: '挂载点（私有子网，可多选）', type: 'checks', options: s => s.subnets.filter(x => !x.public).map(x => ({ value: x.id, label: `${x.name} (${x.az})` })), hint: 'app-private-1 + app-private-2' },
      { k: 'sgId', label: '安全组（放行 NFS 2049）', type: 'select', options: s => s.sgs.map(x => ({ value: x.id, label: x.name })), hint: 'app-sg-web 或新建 app-sg-efs' },
      { k: 'tagName', label: '标签 Name', hint: 'app-efs', placeholder: 'app-efs' },
      { k: 'tagEnv', label: '标签 Env', hint: 'lab', placeholder: 'lab' }
    ],
    submit(v, s) {
      if (!v.name || !v.vpcId) return { ok: false, msg: 'Name 和 VPC 都要选' };
      const subs = v.subnetIds || [];
      if (!subs.length) return { ok: false, msg: '至少选一个挂载子网' };
      s.efs.push({
        id: uid('fs'), name: v.name, vpcId: v.vpcId,
        mounts: subs.map(id => ({ subnetId: id, sgId: v.sgId })),
        tags: { Name: v.tagName || v.name, Env: v.tagEnv || '' }
      });
      return { ok: true, msg: `EFS ${v.name} 已创建` };
    }
  }
];

formDefs.elb = [
  {
    id: 'f-tg', title: '创建目标组', path: 'EC2 → Target groups → Create target group',
    fields: [
      { k: 'name', label: 'Name', hint: 'app-tg-web', placeholder: 'app-tg-web' },
      { k: 'vpcId', label: 'VPC', type: 'select', options: s => s.vpcs.map(v => ({ value: v.id, label: v.name })), hint: 'app-vpc' },
      { k: 'protocol', label: '协议', type: 'select', def: 'HTTP', options: () => ['HTTP', 'HTTPS', 'TCP'].map(x => ({ value: x, label: x })), hint: 'HTTP' },
      { k: 'port', label: '端口', type: 'number', hint: '80', placeholder: '80' },
      { k: 'healthPath', label: '健康检查路径', hint: '/', placeholder: '/' },
      { k: 'targets', label: '注册实例（可多选）', type: 'checks', options: s => s.instances.map(x => ({ value: x.id, label: `${x.name} (${x.type})` })), hint: 'app-web-1 + app-web-2' }
    ],
    submit(v, s) {
      if (!v.name || !v.vpcId) return { ok: false, msg: 'Name 和 VPC 都要选' };
      const targets = v.targets || [];
      if (!targets.length) return { ok: false, msg: '至少注册一台实例' };
      s.tgs.push({ id: uid('tg'), name: v.name, vpcId: v.vpcId, protocol: v.protocol || 'HTTP', port: +v.port || 80, healthPath: v.healthPath || '/', targets });
      return { ok: true, msg: `目标组 ${v.name} 已创建` };
    }
  },
  {
    id: 'f-alb', title: '创建 Application Load Balancer', path: 'EC2 → Load balancers → Create load balancer → Application',
    fields: [
      { k: 'name', label: 'Name', hint: 'app-alb', placeholder: 'app-alb' },
      { k: 'scheme', label: 'Scheme', type: 'select', def: 'internet-facing', options: () => ['internet-facing', 'internal'].map(x => ({ value: x, label: x })), hint: 'internet-facing' },
      { k: 'type', label: '类型', type: 'select', def: 'application', options: () => ['application', 'network'].map(x => ({ value: x, label: x })), hint: 'application' },
      { k: 'subnetIds', label: '挂载公有子网（可多选）', type: 'checks', options: s => s.subnets.filter(x => x.public).map(x => ({ value: x.id, label: `${x.name} (${x.az})` })), hint: 'app-public-1 + app-public-2' },
      { k: 'sgId', label: '安全组', type: 'select', options: s => s.sgs.map(x => ({ value: x.id, label: x.name })), hint: 'app-sg-web' },
      { k: 'port', label: '监听器端口', type: 'number', hint: '80', placeholder: '80' },
      { k: 'tgId', label: '默认转发到目标组', type: 'select', options: s => s.tgs.map(x => ({ value: x.id, label: x.name })), hint: 'app-tg-web' }
    ],
    submit(v, s) {
      if (!v.name || !v.tgId) return { ok: false, msg: 'Name 和目标组都要选' };
      const subs = v.subnetIds || [];
      if (!subs.length) return { ok: false, msg: '至少挂一个公有子网' };
      s.albs.push({ id: uid('alb'), name: v.name, scheme: v.scheme || 'internet-facing', type: v.type || 'application', subnetIds: subs, sgId: v.sgId, listener: { port: +v.port || 80, tgId: v.tgId } });
      return { ok: true, msg: `ALB ${v.name} 已创建` };
    }
  },
  {
    id: 'f-lt', title: '创建启动模板', path: 'EC2 → Launch templates → Create launch template',
    fields: [
      { k: 'name', label: 'Name', hint: 'app-lt-web', placeholder: 'app-lt-web' },
      { k: 'ami', label: 'AMI', hint: 'ami-0abcdef1234567890（考场选 Amazon Linux）', placeholder: 'ami-0abcdef1234567890' },
      { k: 'type', label: '实例类型', type: 'select', def: 't3.micro', options: () => ['t3.micro', 't3.small', 't2.micro'].map(x => ({ value: x, label: x })), hint: 't3.micro' },
      { k: 'keyName', label: '密钥对', type: 'select', options: s => s.keys.map(x => ({ value: x.name, label: x.name })), hint: 'app-key' },
      { k: 'sgId', label: '安全组', type: 'select', options: s => s.sgs.map(x => ({ value: x.id, label: x.name })), hint: 'app-sg-web' }
    ],
    submit(v, s) {
      if (!v.name || !v.keyName || !v.sgId) return { ok: false, msg: 'Name、密钥、SG 都要选' };
      s.lts.push({ id: uid('lt'), name: v.name, ami: v.ami || 'ami-0abcdef1234567890', type: v.type || 't3.micro', keyName: v.keyName, sgId: v.sgId });
      return { ok: true, msg: `启动模板 ${v.name} 已创建` };
    }
  },
  {
    id: 'f-asg', title: '创建 Auto Scaling 组', path: 'EC2 → Auto Scaling groups → Create Auto Scaling group',
    fields: [
      { k: 'name', label: 'Name', hint: 'app-asg-web', placeholder: 'app-asg-web' },
      { k: 'subnetIds', label: '子网（必须选 2 个）', type: 'checks', options: s => s.subnets.filter(x => x.public).map(x => ({ value: x.id, label: `${x.name} (${x.az})` })), hint: 'app-public-1 + app-public-2' },
      { k: 'min', label: 'Minimum capacity', type: 'number', hint: '2', placeholder: '2' },
      { k: 'max', label: 'Maximum capacity', type: 'number', hint: '4', placeholder: '4' },
      { k: 'desired', label: 'Desired capacity', type: 'number', hint: '2', placeholder: '2' },
      { k: 'tgId', label: '目标组', type: 'select', options: s => s.tgs.map(x => ({ value: x.id, label: x.name })), hint: 'app-tg-web' },
      { k: 'ltId', label: '启动模板', type: 'select', options: s => s.lts.map(x => ({ value: x.id, label: x.name })), hint: 'app-lt-web' }
    ],
    submit(v, s) {
      if (!v.name || !v.tgId || !v.ltId) return { ok: false, msg: 'Name、目标组、启动模板都要选' };
      const subs = v.subnetIds || [];
      if (subs.length < 2) return { ok: false, msg: 'ASG 必须选两个子网（双 AZ）' };
      s.asgs.push({ id: uid('asg'), name: v.name, subnetIds: subs, min: +v.min || 0, max: +v.max || 0, desired: +v.desired || 0, tgId: v.tgId, ltId: v.ltId, policy: null });
      return { ok: true, msg: `ASG ${v.name} 已创建` };
    }
  },
  {
    id: 'f-policy', title: '添加伸缩策略', path: 'Auto Scaling group → Automatic scaling → Create dynamic scaling policy',
    fields: [
      { k: 'asgId', label: 'ASG', type: 'select', options: s => s.asgs.map(x => ({ value: x.id, label: x.name })), hint: 'app-asg-web' },
      { k: 'metric', label: '指标', type: 'select', def: 'CPUUtilization', options: () => [{ value: 'CPUUtilization', label: '平均 CPU' }, { value: 'NetworkIn', label: 'NetworkIn' }], hint: 'CPUUtilization' },
      { k: 'target', label: '目标值', type: 'number', hint: '60', placeholder: '60' }
    ],
    submit(v, s) {
      const asg = s.asgs.find(x => x.id === v.asgId);
      if (!asg) return { ok: false, msg: '先创建 ASG' };
      asg.policy = { metric: v.metric || 'CPUUtilization', target: +v.target || 60 };
      return { ok: true, msg: `${asg.name} 已添加伸缩策略` };
    }
  }
];

formDefs.rds = [
  {
    id: 'f-rds', title: '创建 RDS MySQL 实例', path: 'RDS → Create database → MySQL → Connectivity / Tags',
    fields: [
      { k: 'name', label: 'DB identifier', hint: 'app-db', placeholder: 'app-db' },
      { k: 'engine', label: '引擎', type: 'select', def: 'mysql', options: () => ['mysql', 'mariadb', 'postgres'].map(x => ({ value: x, label: x })), hint: 'mysql' },
      { k: 'class', label: '实例规格', type: 'select', def: 'db.t3.micro', options: () => ['db.t3.micro', 'db.t3.small'].map(x => ({ value: x, label: x })), hint: 'db.t3.micro' },
      { k: 'storage', label: '存储 GB', type: 'number', hint: '20', placeholder: '20' },
      { k: 'user', label: '主账号', hint: 'admin', placeholder: 'admin' },
      { k: 'password', label: '密码', type: 'password', hint: '自己定，记牢', placeholder: '至少 8 位' },
      { k: 'vpcId', label: 'VPC', type: 'select', options: s => s.vpcs.map(v => ({ value: v.id, label: v.name })), hint: 'app-vpc' },
      { k: 'subnetIds', label: '子网组（私有子网，选 2 个）', type: 'checks', options: s => s.subnets.filter(x => !x.public).map(x => ({ value: x.id, label: `${x.name} (${x.az})` })), hint: 'app-private-1 + app-private-2' },
      { k: 'sgId', label: '安全组（放行 3306）', type: 'select', options: s => s.sgs.map(x => ({ value: x.id, label: x.name })), hint: 'app-sg-db' },
      { k: 'public', label: 'Public access（不要勾）', type: 'checkbox' },
      { k: 'tagName', label: '标签 Name', hint: 'app-db', placeholder: 'app-db' },
      { k: 'tagEnv', label: '标签 Env', hint: 'lab', placeholder: 'lab' }
    ],
    submit(v, s) {
      if (!v.name || !v.vpcId) return { ok: false, msg: 'DB 名字和 VPC 都要选' };
      const subs = v.subnetIds || [];
      if (subs.length < 2) return { ok: false, msg: '至少选两个私有子网' };
      s.rds.push({
        id: uid('db'), name: v.name, engine: v.engine || 'mysql', class: v.class || 'db.t3.micro',
        storage: +v.storage || 20, user: v.user || 'admin', password: v.password || '',
        vpcId: v.vpcId, subnetIds: subs, sgId: v.sgId, public: !!v.public,
        tags: { Name: v.tagName || v.name, Env: v.tagEnv || '' }, sql: '', dbCreated: false, table: false
      });
      return { ok: true, msg: `RDS ${v.name} 已创建` };
    }
  },
  {
    id: 'f-sql', title: '执行初始化 SQL', path: 'EC2 上 mysql -h <RDS端点> -u admin -p → 执行 SQL',
    fields: [
      { k: 'rdsId', label: '选择 RDS', type: 'select', options: s => s.rds.map(x => ({ value: x.id, label: x.name })), hint: 'app-db' },
      { k: 'sql', label: 'SQL', type: 'textarea', placeholder: 'create database test;\nuse test;\ncreate table RdsKillsTest(id varchar(255), value varchar(255));', hint: '照抄三行，表名大小写别改' }
    ],
    submit(v, s) {
      const db = s.rds.find(x => x.id === v.rdsId);
      if (!db) return { ok: false, msg: '先创建 RDS' };
      if (!v.sql) return { ok: false, msg: 'SQL 不能为空' };
      db.sql = v.sql;
      const low = v.sql.toLowerCase();
      db.dbCreated = /create\s+database\s+test/.test(low);
      db.table = /create\s+table\s+rdskillstest/.test(low);
      return { ok: true, msg: db.table ? 'RdsKillsTest 表已创建' : 'SQL 已执行，但没检测到 RdsKillsTest 表' };
    }
  },
  {
    id: 'f-alarm', title: '创建 CloudWatch 告警', path: 'CloudWatch → Alarms → Create alarm',
    fields: [
      { k: 'name', label: '告警名称', hint: 'app-cpu-high', placeholder: 'app-cpu-high' },
      { k: 'metric', label: '指标', type: 'select', def: 'CPUUtilization', options: () => [{ value: 'CPUUtilization', label: 'CPUUtilization' }, { value: 'StatusCheckFailed', label: 'StatusCheckFailed' }], hint: 'CPUUtilization' },
      { k: 'threshold', label: '阈值', type: 'number', hint: '60', placeholder: '60' }
    ],
    submit(v, s) {
      if (!v.name) return { ok: false, msg: '告警名称不能为空' };
      s.cw.push({ id: uid('alarm'), name: v.name, metric: v.metric || 'CPUUtilization', threshold: +v.threshold || 60 });
      return { ok: true, msg: `告警 ${v.name} 已创建` };
    }
  }
];
