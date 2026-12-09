$ErrorActionPreference = 'Stop'
$taskRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$samplesRoot = Join-Path $taskRoot 'records/schema-samples'
$index = Get-Content -LiteralPath (Join-Path $samplesRoot 'index.json') -Raw | ConvertFrom-Json
$schema = Get-Content -LiteralPath (Join-Path $taskRoot 'candidate/schema/contract.json') -Raw | ConvertFrom-Json -AsHashtable
$rows = [System.Collections.Generic.List[object]]::new()
foreach ($sample in $index.samples) {
    $wrapper = [ordered]@{'$schema'=$schema.'$schema'; '$ref'="#/definitions/$($sample.definition)"; definitions=$schema.definitions}
    $body = Get-Content -LiteralPath (Join-Path $samplesRoot $sample.file) -Raw
    $observed = Test-Json -Json $body -Schema ($wrapper | ConvertTo-Json -Depth 100 -Compress) -ErrorAction SilentlyContinue
    $rows.Add([ordered]@{id=$sample.id; definition=$sample.definition; expected=[bool]$sample.expected; observed=[bool]$observed; passed=([bool]$observed -eq [bool]$sample.expected)})
}
$result = [ordered]@{kind='independent_schema_check'; engine='PowerShell Test-Json'; checked_at=[DateTime]::UtcNow.ToString('o'); count=$rows.Count; passed=@($rows | Where-Object passed).Count; actual_model_calls=0; cases=$rows.ToArray(); scope='JSON shape only; not meaning accuracy'}
$record = Join-Path $taskRoot ('records/schema-check-' + [Guid]::NewGuid().ToString() + '.json')
$result | ConvertTo-Json -Depth 100 | Set-Content -LiteralPath $record -Encoding utf8NoBOM
[ordered]@{record=$record; count=$result.count; passed=$result.passed} | ConvertTo-Json
if ($result.count -ne $result.passed) { exit 1 }
