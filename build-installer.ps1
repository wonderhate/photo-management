param([string]$Compiler, [switch]$RequireSignature, [string]$PackageDirectory, [string]$OutputDirectory)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (![string]::IsNullOrWhiteSpace($PackageDirectory) -and [string]::IsNullOrWhiteSpace($OutputDirectory)) {
    throw 'A custom package requires an explicit output directory.'
}
$releaseRoot = Join-Path $PSScriptRoot 'releases'
if (![string]::IsNullOrWhiteSpace($OutputDirectory)) {
    $releaseRoot = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputDirectory)
}
if (!$Compiler) {
    $candidates = @((Join-Path $PSScriptRoot '.cache/inno/compiler/ISCC.exe'), 'C:\Program Files\Inno Setup 7\ISCC.exe', 'C:\Program Files (x86)\Inno Setup 6\ISCC.exe')
    $Compiler = $candidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
}
if (!$Compiler) { throw 'Install Inno Setup 7 or pass -Compiler with the ISCC.exe path.' }
$package = Join-Path $PSScriptRoot 'releases/windows/PhotoCollection'
if (![string]::IsNullOrWhiteSpace($PackageDirectory)) {
    $package = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($PackageDirectory)
}
$exe = Join-Path $package 'PhotoCollection.exe'
if (!(Test-Path -LiteralPath $exe)) { throw 'Run build-windows.ps1 first.' }
$python = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
$signingCertificate = $env:PHOTO_SIGNING_CERTIFICATE
if ($RequireSignature -and [string]::IsNullOrWhiteSpace($signingCertificate)) { throw 'A signing certificate is required for this release build.' }
$signtool = $null
if (![string]::IsNullOrWhiteSpace($signingCertificate)) {
    $signtool = (& $python desktop/sign_windows.py --print-signtool | Select-Object -Last 1).Trim()
    if ($LASTEXITCODE -or !$signtool) { throw 'Windows SDK signtool.exe was not found.' }
    & $python desktop/sign_windows.py --verify-only --signtool $signtool $exe
    if ($LASTEXITCODE) { throw 'The frozen executable is not signed; rerun build-windows.ps1 with the same signing configuration.' }
}
& $python desktop/release_audit.py $package
if ($LASTEXITCODE) { throw 'Release privacy/resource audit failed; rebuild the public package.' }
$version = (Get-Item -LiteralPath $exe).VersionInfo.ProductVersion
if ($version -notmatch '^\d+\.\d+\.\d+$') { throw 'The executable must have a valid product version.' }
$installer = Join-Path $releaseRoot "PhotoCollection-Setup-$version-x64.exe"
if (![string]::IsNullOrWhiteSpace($OutputDirectory) -and (Test-Path -LiteralPath $installer)) {
    throw 'A custom installer output must not overwrite an existing file.'
}
$bootstrap = Join-Path $PSScriptRoot '.cache/packaging/MicrosoftEdgeWebview2Setup.exe'
if (!(Test-Path -LiteralPath $bootstrap)) {
    New-Item -ItemType Directory -Force (Split-Path $bootstrap) | Out-Null
    Invoke-WebRequest -Uri 'https://go.microsoft.com/fwlink/p/?LinkId=2124703' -OutFile $bootstrap -UseBasicParsing
}
$signature = Get-AuthenticodeSignature -LiteralPath $bootstrap
if ($signature.Status -ne 'Valid' -or $signature.SignerCertificate.Subject -notlike '*Microsoft Corporation*') { throw 'WebView2 bootstrapper publisher verification failed.' }
New-Item -ItemType Directory -Force $releaseRoot | Out-Null
$compilerArgs = @("/O$releaseRoot", "/DAppVersion=$version", "/DPackageDir=$package", "/DWebViewBootstrap=$bootstrap", 'desktop/installer.iss')
if (![string]::IsNullOrWhiteSpace($signingCertificate)) {
    $signScript = Join-Path $PSScriptRoot 'desktop/sign_windows.py'
    $signToolCommand = '$q' + $python + '$q $q' + $signScript + '$q --signtool $q' + $signtool + '$q $f'
    $compilerArgs = @('/DPhotoCollectionSigning=1', "/Sphotocollection=$signToolCommand") + $compilerArgs
}
& $Compiler @compilerArgs
if ($LASTEXITCODE) { throw 'Installer build failed.' }
if (![string]::IsNullOrWhiteSpace($signingCertificate)) {
    & $python desktop/sign_windows.py --verify-only --signtool $signtool $installer
    if ($LASTEXITCODE) { throw 'Installer Authenticode verification failed.' }
} else {
    Write-Warning 'Building an unsigned test installer and uninstaller. Use -RequireSignature for release builds.'
}
Get-FileHash -LiteralPath $installer -Algorithm SHA256
