<#
  Cài skill explainer-video cho Claude Code trên Windows.
  Chạy cai-dat.bat, hoặc:  powershell -ExecutionPolicy Bypass -File cai-dat.ps1 -Thu-muc D:\GenVideo
  Chạy lại được nhiều lần: phần nào đã xong thì bỏ qua.
#>
param(
  [Alias('Thu-muc')][string]$ThuMuc = '',
  [string]$ThuMucSkill = (Join-Path $env:USERPROFILE '.claude\skills')
)
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
try { [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch {}
$env:PYTHONUTF8 = '1'
$EngineRepo = 'https://github.com/doorlessai/explainer-video.git'
$EngineCommit = 'be559f988bb6f46134d199ba865d2df65f42a708'   # bản đã thử cùng skill này
function Buoc($s) { Write-Host "`n== $s" -ForegroundColor Cyan }
function Dung($s) { Write-Host "`nDỪNG: $s" -ForegroundColor Red; exit 1 }
function Chay($loi, $exe, [string[]]$a) { & $exe @a; if ($LASTEXITCODE -ne 0) { Dung $loi } }
function Co($t) { [bool](Get-Command $t -ErrorAction SilentlyContinue) }

Buoc '1/6 Kiểm tra công cụ có sẵn'
$thieu = @()
if (-not (Co git)) { $thieu += 'winget install -e --id Git.Git' }
if (-not (Co node) -or -not (Co npm)) { $thieu += 'winget install -e --id OpenJS.NodeJS.LTS' }
elseif ([int]((& node -p 'process.versions.node.split(String.fromCharCode(46))[0]')) -lt 20) { $thieu += 'winget install -e --id OpenJS.NodeJS.LTS   (Node đang quá cũ, cần 20 trở lên)' }
if (-not (Co ffmpeg) -or -not (Co ffprobe)) { $thieu += 'winget install -e --id Gyan.FFmpeg' }
$trinhDuyet = foreach ($g in $env:ProgramFiles, ${env:ProgramFiles(x86)}, $env:LOCALAPPDATA) { if ($g) { "$g\Google\Chrome\Application\chrome.exe", "$g\Microsoft\Edge\Application\msedge.exe" | Where-Object { Test-Path $_ } } }
if (-not $trinhDuyet) { $thieu += 'winget install -e --id Google.Chrome' }
$py = $null
$thuPy = @(@('py', '-3.12'), @('python'), @("$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"))
foreach ($t in $thuPy) {
  if ($py -or -not (Co $t[0])) { continue }
  $duoi = @($t | Select-Object -Skip 1)
  try { $r = & $t[0] @duoi -c "import sys,struct;print(sys.executable if sys.version_info[:2]==(3,12) and struct.calcsize('P')==8 else '')" 2>$null } catch { $r = $null }
  if ($LASTEXITCODE -eq 0 -and $r) { $py = "$r".Trim() }
}
if (-not $py) { $thieu += 'winget install -e --id Python.Python.3.12' }
if ($thieu) {
  Write-Host 'Máy còn thiếu. Mở PowerShell, chạy từng lệnh sau, rồi ĐÓNG cửa sổ này và chạy lại cai-dat.bat:' -ForegroundColor Yellow
  $thieu | ForEach-Object { Write-Host "  $_" }; exit 1
}
Write-Host "Đủ công cụ. Python: $py"

if (-not $ThuMuc) {
  $mac = Join-Path $env:USERPROFILE 'GenVideo'
  $ThuMuc = Read-Host "Cài vào thư mục nào? Cần khoảng 4 GB trống. Bấm Enter để dùng $mac"
  if (-not $ThuMuc) { $ThuMuc = $mac }
}
$ThuMuc = [IO.Path]::GetFullPath($ThuMuc)
New-Item -ItemType Directory -Force $ThuMuc | Out-Null
$trong = (New-Object IO.DriveInfo ([IO.Path]::GetPathRoot($ThuMuc))).AvailableFreeSpace / 1GB
if ($trong -lt 4) { Dung ("Ổ đĩa chỉ còn {0:N1} GB, cần ít nhất 4 GB." -f $trong) }
$engine = Join-Path $ThuMuc 'explainer-video'; $vieneu = Join-Path $ThuMuc 'vieneu'

Buoc '2/6 Bộ dựng hình Explainer Video'
if (-not (Test-Path "$engine\core\runtime\stage.js")) {
  if ((Test-Path $engine) -and (Get-ChildItem $engine -Force | Where-Object Name -ne '.git')) { Dung "$engine đã có nhưng không phải bộ dựng hình. Chọn thư mục khác." }
  New-Item -ItemType Directory -Force $engine | Out-Null
  $loi = 'Không tải được từ GitHub. Kiểm tra mạng rồi chạy lại.'
  Chay $loi git @('-C', $engine, 'init', '-q')
  Chay $loi git @('-C', $engine, 'fetch', '-q', '--depth', '1', $EngineRepo, $EngineCommit)
  Chay $loi git @('-C', $engine, '-c', 'advice.detachedHead=false', 'checkout', '-q', 'FETCH_HEAD')
}
if (-not (Test-Path "$engine\node_modules\three\package.json")) {
  Push-Location $engine; try { Chay 'npm không cài được thư viện.' npm.cmd @('ci', '--no-audit', '--no-fund', '--loglevel=error') } finally { Pop-Location }
}
Write-Host 'Xong.'

Buoc '3/6 Giọng đọc VieNeu (tải vài trăm MB)'
$vpy = "$vieneu\env\Scripts\python.exe"
$ok = $false; if (Test-Path $vpy) { & $vpy -c "import importlib.metadata as m,sys;sys.exit(m.version('vieneu')!='3.8.3')"; $ok = $LASTEXITCODE -eq 0 }
if (-not $ok) {
  Chay 'Không tạo được môi trường Python.' $py @('-m', 'venv', "$vieneu\env")
  Chay 'Không cài được VieNeu. Kiểm tra mạng rồi chạy lại.' $vpy @('-m', 'pip', 'install', '-q', '--disable-pip-version-check', '--only-binary', ':all:', '-r', (Join-Path $PSScriptRoot 'vieneu-requirements.txt'))
}
Write-Host 'Xong.'

Buoc '4/6 Mô hình giọng (khoảng 600 MB)'
$env:HF_HOME = "$vieneu\models"; $env:HF_HUB_DISABLE_SYMLINKS_WARNING = '1'; $env:HF_HUB_DISABLE_TELEMETRY = '1'
Chay 'Không tải được mô hình giọng. Kiểm tra mạng rồi chạy lại.' $vpy @((Join-Path $PSScriptRoot 'tai-mo-hinh.py'))

Buoc '5/6 Đặt skill vào Claude Code'
$dich = Join-Path $ThuMucSkill 'explainer-video'
New-Item -ItemType Directory -Force $ThuMucSkill | Out-Null
$cu = Get-Item $dich -Force -ErrorAction SilentlyContinue
if ($cu -and $cu.LinkType) { Write-Host "Gỡ liên kết cũ (thư mục $($cu.Target) vẫn còn nguyên)."; [IO.Directory]::Delete($dich, $false) }
elseif ($cu) { $luu = Join-Path $ThuMuc ('skill-cu-' + (Get-Date -Format 'yyyyMMddHHmmss')); Move-Item $dich $luu; Write-Host "Skill cùng tên đang có được cất vào $luu" }
Copy-Item (Join-Path $PSScriptRoot 'skill') $dich -Recurse
$g = { param($p) $p.Replace('\', '/') }
$c = Get-Content "$dich\config.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$c.engine = & $g $engine; $c.vieneu = & $g $vieneu; $c.python = & $g $vpy; $c.videos = & $g $ThuMuc; $c.ideas = & $g (Join-Path $ThuMuc 'y-tuong.md')
[IO.File]::WriteAllText("$dich\config.json", ($c | ConvertTo-Json -Depth 5), (New-Object Text.UTF8Encoding $false))
Write-Host "Đã đặt ở $dich"

Buoc '6/6 Kiểm tra'
Chay 'Còn thiếu thành phần, xem các dòng THIẾU ở trên.' $vpy @('-X', 'utf8', '-B', "$dich\scripts\check.py")
Chay 'VieNeu chưa đọc được.' $vpy @('-X', 'utf8', '-B', "$dich\scripts\voice.py", 'list')
Write-Host "`nCÀI XONG. Mở cuộc trò chuyện mới trong Claude Code rồi gõ /explainer-video" -ForegroundColor Green
Write-Host "Video sẽ nằm trong $ThuMuc. Đừng đổi tên hay di chuyển thư mục này."
