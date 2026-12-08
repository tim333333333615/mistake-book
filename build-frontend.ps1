# 构建前端并复制到 backend/static
# 用法：在本文件所在目录执行  .\build-frontend.ps1

$root = Split-Path -Parent $MyInvocation.MyCommand.Path

Push-Location (Join-Path $root 'frontend')
try {
    # 构建时必须使用相对路径（同源部署），临时移走 .env.local
    if (Test-Path '.env.local') {
        Move-Item '.env.local' '.env.local.bak' -Force
    }
    Remove-Item Env:VITE_API_BASE_URL -ErrorAction SilentlyContinue

    npm run build
    if ($LASTEXITCODE -ne 0) { throw 'npm run build 失败' }
}
finally {
    if (Test-Path '.env.local.bak') {
        Move-Item '.env.local.bak' '.env.local' -Force
    }
    Pop-Location
}

$staticDir = Join-Path $root 'backend\static'
Remove-Item $staticDir -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force -Path $staticDir | Out-Null
Copy-Item (Join-Path $root 'frontend\dist\*') -Destination $staticDir -Recurse -Force

Write-Host '前端已构建并复制到 backend\static，提交推送后 Railway 会自动部署。'
