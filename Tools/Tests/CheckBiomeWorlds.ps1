param(
    [Parameter(Mandatory)] [string]$Tml,
    [int[]]$Sizes = @(1,2,3),
    [int]$Seed = 16371942
)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path "$PSScriptRoot/../..").Path
$source = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'My Games/Terraria/tModLoader/Mods/TheLastTestament.tmod'
$log = Join-Path $Tml 'tModLoader-Logs/server.log'
$base = Join-Path "$root/obj" ("BiomeCheck-" + [Guid]::NewGuid().ToString("N"))
foreach ($size in $Sizes) {
    if ($size -notin 1,2,3) { throw 'Expected 1, 2 or 3' }
    $world = "$base/$size"
    New-Item -ItemType Directory -Force "$world/Mods","$world/Worlds" | Out-Null
    Copy-Item -LiteralPath $source -Destination "$world/Mods/TheLastTestament.tmod"
    '["TheLastTestament"]' | Set-Content -Encoding ascii "$world/Mods/enabled.json"
    $port = Get-Random -Minimum 50001 -Maximum 61000
    $argsList = @('tModLoader.dll','-server','-nosteam','-noupnp','-ip','127.0.0.1','-port',$port,
        '-tmlsavedirectory', ('"'+$world+'"'), '-modpath', ('"'+$world+'/Mods"'),
        '-language',1,'-world',('"'+$world+'/Worlds/Check.wld"'),'-autocreate',$size,
        '-worldname','Check','-seed',$Seed)
    $proc = Start-Process -FilePath (Get-Command dotnet.exe).Source -WindowStyle Hidden -WorkingDirectory $Tml -ArgumentList $argsList -PassThru -RedirectStandardOutput "$world/stdout.log" -RedirectStandardError "$world/stderr.log"
    try {
        $limit = (Get-Date).AddMinutes(6)
        do {
            Start-Sleep -Seconds 2
            if ($proc.HasExited -or (Get-Date) -gt $limit) { throw "Server failed. See $world" }
        } until ((Test-Path "$world/Worlds/Check.twld") -and (Select-String -Quiet -Path $log -Pattern 'Server started'))
        $lines = @(Get-Content $log | Where-Object { $_ -match 'TLT (map|region|skipped|loaded)' } | ForEach-Object { $_ -replace '^.*TLT ','' })
        $lines | Set-Content -Encoding ascii "$world/regions.txt"
        $lines
        $count = @($lines | Where-Object {$_ -like 'region *'}).Count
        if (!$count -or "loaded $count region(s)." -notin $lines) { throw "Missing regions after reload: $world" }
        Write-Output $world
    } finally {
        if (!$proc.HasExited) { Stop-Process -InputObject $proc }
    }
}
