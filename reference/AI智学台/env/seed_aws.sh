#!/usr/bin/env bash
# ============================================================
#  AWS 本地模拟环境（LocalStack）练习资源
#  每次「重置环境」都会执行；全部幂等，重复跑不会报错
# ============================================================
E="--endpoint-url=http://localhost:4566"
export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test
export AWS_DEFAULT_REGION=us-east-1

echo "--- S3 存储桶 ---"
aws $E s3 mb s3://lab-bucket 2>/dev/null || true
aws $E s3 mb s3://lab-static 2>/dev/null || true

# 注意：aws.exe 是 Windows 原生程序，认不了 Git bash 的 /tmp 路径，
# 所以种子文件放在当前工作目录（应用目录下的 work/）里，用相对路径传给它。
mkdir -p labseed
printf '<h1>Hello AWS</h1>\n' > labseed/index.html
printf 'this is a test file\n'  > labseed/readme.txt
aws $E s3 cp labseed/index.html s3://lab-bucket/index.html
aws $E s3 cp labseed/readme.txt  s3://lab-bucket/readme.txt
aws $E s3 cp labseed/index.html s3://lab-static/index.html

echo "--- IAM ---"
aws $E iam create-user --user-name lab-user >/dev/null 2>&1 || true
aws $E iam create-group --group-name lab-group >/dev/null 2>&1 || true
aws $E iam add-user-to-group --user-name lab-user --group-name lab-group >/dev/null 2>&1 || true

echo "--- SQS 队列 ---"
aws $E sqs create-queue --queue-name lab-queue >/dev/null 2>&1 || true

echo "--- SNS 主题 ---"
aws $E sns create-topic --name lab-topic >/dev/null 2>&1 || true

echo "--- DynamoDB 表 ---"
aws $E dynamodb create-table \
  --table-name lab-table \
  --attribute-definitions AttributeName=id,AttributeType=S \
  --key-schema AttributeName=id,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST >/dev/null 2>&1 || true
aws $E dynamodb put-item --table-name lab-table \
  --item '{"id":{"S":"1"},"name":{"S":"张伟"},"city":{"S":"潍坊"}}' >/dev/null 2>&1 || true
aws $E dynamodb put-item --table-name lab-table \
  --item '{"id":{"S":"2"},"name":{"S":"李娜"},"city":{"S":"青岛"}}' >/dev/null 2>&1 || true

echo "--- SSM 参数 ---"
aws $E ssm put-parameter --name /lab/db_password --value "Passw0rd" --type String \
  --overwrite >/dev/null 2>&1 || true

echo "--- Secrets Manager ---"
aws $E secretsmanager create-secret --name lab/db-secret \
  --secret-string '{"user":"admin","password":"Passw0rd"}' >/dev/null 2>&1 || true

echo ""
echo "AWS 模拟环境已就绪"
echo "已有存储桶："
aws $E s3 ls
