# Local Hyper-V controller only. The guest receives no user-supplied script.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$r = [Console]::In.ReadToEnd() | ConvertFrom-Json
if ($env:LAB_ENABLED -cne 'true' -or $env:EXECUTION_MODE -cne 'LAB' -or
    $env:ISO_AC11_TRANSPORT -cne 'HYPERV_DIRECT' -or
    $r.op -cnotin @('read','preview','apply','restore')) { throw 'Blocked' }
$b = $r.binding
$vm = Get-VM -Id ([guid]$b.vm_id)
if ($vm.Name -cne $r.vm_name -or $vm.State -ne 'Running' -or
    @($vm | Get-VMNetworkAdapter | Where-Object { $_.SwitchName }).Count) { throw 'Isolation' }
$snap = @($vm | Get-VMSnapshot | Where-Object {
    $_.Id -eq [guid]$b.checkpoint_id -and $_.VMId -eq $vm.Id -and $_.SnapshotType -eq 'Standard'
})
if ($snap.Count -ne 1 -or $snap[0].State -ne 'Running') { throw 'Checkpoint' }
$credential = Import-Clixml -LiteralPath $env:ISO_AC11_GUEST_CREDENTIAL
if ($credential -isnot [pscredential] -or $credential.UserName -ine "$($r.computer)\$($r.user)") { throw 'Credential' }
function Read-BoundGuest {
    Invoke-Command -VMId $vm.Id -Credential $credential -ArgumentList $r -ScriptBlock {
        param($request)
        $ErrorActionPreference = 'Stop'
        $id = [Security.Principal.WindowsIdentity]::GetCurrent()
        $b = $request.binding
        if ($env:COMPUTERNAME -ine $request.computer -or $env:USERNAME -ine $request.user -or
            $env:USERDOMAIN -ine $env:COMPUTERNAME -or $id.User.Value -ne $b.user_sid -or
            $id.Groups.Value -contains 'S-1-5-32-544' -or
            (Split-Path $env:USERPROFILE -Leaf) -ine $b.profile_id) { throw 'Identity' }
        $path = 'HKCU:\Control Panel\Desktop'
        $v = Get-ItemProperty -LiteralPath $path
        if ($v.ScreenSaveActive -ne '1' -or $v.ScreenSaverIsSecure -ne '1') { throw 'Baseline' }
        if ($request.op -in @('preview','apply')) {
            if ($request.target -ne 300 -or [int]$v.ScreenSaveTimeOut -ne $request.before -or
                $request.before -le 300 -or [DateTimeOffset]::UtcNow -ge [DateTimeOffset]::Parse($request.until)) { throw 'Drift' }
            Set-ItemProperty -LiteralPath $path -Name ScreenSaveTimeOut -Value '300' -WhatIf:($request.op -eq 'preview') -Confirm:$false
        }
        [pscustomobject]@{sid=$id.User.Value;profile=(Split-Path $env:USERPROFILE -Leaf);
            computer=$env:COMPUTERNAME; user=$env:USERNAME;seconds=[int]$v.ScreenSaveTimeOut}
    }
}
$result = Read-BoundGuest
if ($r.op -eq 'restore') {
    if ($result.seconds -ne 300 -or [DateTimeOffset]::UtcNow -ge [DateTimeOffset]::Parse($r.until)) { throw 'Recovery scope' }
    if ($vm.Id -ne $snap[0].VMId) { throw 'VM changed' }
    Restore-VMSnapshot -VMSnapshot $snap[0] -Confirm:$false
}
[pscustomobject]@{
    vm=[string]$vm.Id; checkpoint=[string]$snap[0].Id; op=$r.op; sid=$result.sid;profile=$result.profile;
    computer=$result.computer;user=$result.user;seconds=$result.seconds
} | ConvertTo-Json -Compress
