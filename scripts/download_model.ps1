# 下载 Vosk 中文语音模型脚本
# 模型大小：约 2GB

$modelsDir = "E:\听障沟通助手\models"
$modelUrl = "https://alphacephei.com/vosk/models/vosk-model-cn-0.22.zip"
$modelZip = "$modelsDir\vosk-model-cn-0.22.zip"
$modelExtracted = "$modelsDir\vosk-model-cn-0.22"

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "  听障沟通助手 - 模型下载工具" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# 检查是否已存在
if (Test-Path $modelExtracted) {
    Write-Host "✓ 模型已存在，跳过下载" -ForegroundColor Green
    Write-Host "  路径：$modelExtracted"
    exit 0
}

# 创建目录
if (-not (Test-Path $modelsDir)) {
    New-Item -ItemType Directory -Force -Path $modelsDir | Out-Null
}

Write-Host "开始下载中文语音模型..." -ForegroundColor Yellow
Write-Host "  来源：$modelUrl"
Write-Host "  目标：$modelZip"
Write-Host "  大小：约 2GB（可能需要几分钟）"
Write-Host ""

# 下载
try {
    Invoke-WebRequest -Uri $modelUrl -OutFile $modelZip -UseBasicParsing
    
    Write-Host "✓ 下载完成" -ForegroundColor Green
    Write-Host ""
    Write-Host "正在解压..." -ForegroundColor Yellow
    
    # 解压
    Expand-Archive -Path $modelZip -DestinationPath $modelsDir -Force
    
    # 清理
    Remove-Item $modelZip -Force
    
    Write-Host "✓ 解压完成" -ForegroundColor Green
    Write-Host ""
    Write-Host "模型已就绪！" -ForegroundColor Green
    Write-Host "  路径：$modelExtracted"
    Write-Host ""
    Write-Host "现在可以运行：" -ForegroundColor Cyan
    Write-Host "  python E:\听障沟通助手\src\recognizer.py"
    
} catch {
    Write-Host "✗ 下载失败：$_" -ForegroundColor Red
    Write-Host ""
    Write-Host "请手动下载：" -ForegroundColor Yellow
    Write-Host "  $modelUrl"
    Write-Host "并解压到：$modelsDir"
    exit 1
}
