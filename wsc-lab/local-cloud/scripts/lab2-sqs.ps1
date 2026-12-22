# Lab 2 · 消息队列的解耦与削峰
# 用法：powershell -ExecutionPolicy Bypass -File .\scripts\lab2-sqs.ps1

$ErrorActionPreference = 'Stop'
$env:AWS_ACCESS_KEY_ID = 'test'
$env:AWS_SECRET_ACCESS_KEY = 'test'
$env:AWS_DEFAULT_REGION = 'us-east-1'
$ep = 'http://127.0.0.1:4566'

Write-Host "`n===== Lab 2 · 消息队列 =====`n" -ForegroundColor Cyan

Write-Host "1) 建队列 jobs" -ForegroundColor Yellow
$q = aws --endpoint-url $ep sqs create-queue --queue-name jobs --query 'QueueUrl' --output text 2>&1
Write-Host "   队列地址：$q" -ForegroundColor DarkGray

Write-Host "2) 发 5 条消息" -ForegroundColor Yellow
for ($i = 1; $i -le 5; $i++) {
    aws --endpoint-url $ep sqs send-message --queue-url $q --message-body "task-$i" 2>&1 | Out-Null
}
Write-Host "   已发送 5 条"

Write-Host "3) 查看队列属性（可见消息数）" -ForegroundColor Yellow
$attr = aws --endpoint-url $ep sqs get-queue-attributes --queue-url $q --attribute-names ApproximateNumberOfMessages 2>&1
$attr | Out-Host

Write-Host "4) 接收一条消息（可见性超时 30 秒）" -ForegroundColor Yellow
$msg = aws --endpoint-url $ep sqs receive-message --queue-url $q --max-number-of-messages 1 --visibility-timeout 30 2>&1 | ConvertFrom-Json
$msg.Messages | Select-Object MessageId, ReceiptHandle, Body | Format-List | Out-Host

Write-Host "5) 收下后不删除，再查可见消息数——它暂时消失了" -ForegroundColor Yellow
$attr2 = aws --endpoint-url $ep sqs get-queue-attributes --queue-url $q --attribute-names ApproximateNumberOfMessages 2>&1
$attr2 | Out-Host

Write-Host "6) 删除这条消息（确认消费）" -ForegroundColor Yellow
if ($msg.Messages) {
    aws --endpoint-url $ep sqs delete-message --queue-url $q --receipt-handle $msg.Messages[0].ReceiptHandle 2>&1 | Out-Null
    Write-Host "   已删除" -ForegroundColor DarkGray
}

Write-Host "`n----- 验收 -----" -ForegroundColor Green
if ($msg.Messages) {
    Write-Host "[OK] 收发了消息，队列工作正常" -ForegroundColor Green
    Write-Host @"

三个必须理解的机制：

1. 可见性超时（Visibility Timeout）
   消息被取走后会"隐身"30 秒。这期间别的消费者看不到它。
   如果你在这 30 秒内没删掉它，它会重新出现——这叫"至少一次投递"。

2. 为什么需要它
   消费者进程如果中途崩了，消息不能凭空消失，必须能被别人重新取走。
   代价是可能重复消费，所以消费逻辑必须幂等。

3. 削峰
   秒杀场景下，请求先进队列，后端按自己的速度消费。
   队列长度就是"积压量"，这是最直接的扩容信号。

自己加难度：
  · 把 visibility-timeout 改成 0，观察 receive 两次拿到同一条消息
  · 建一个 DLQ（死信队列），设置 maxReceiveCount=2，看消息怎么进死信
"@ -ForegroundColor DarkGray
} else {
    Write-Host "[FAIL] 没收到消息" -ForegroundColor Red
}