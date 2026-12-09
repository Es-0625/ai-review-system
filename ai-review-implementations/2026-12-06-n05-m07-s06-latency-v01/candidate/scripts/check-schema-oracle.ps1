$ErrorActionPreference = 'Stop'
$bundleRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$schemaObject = Get-Content -LiteralPath (Join-Path $bundleRoot 'candidate/schema/contract.json') -Raw | ConvertFrom-Json -AsHashtable
$outputDirectory = Join-Path $bundleRoot ('records/schema-oracle/' + [Guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $outputDirectory | Out-Null
$cases = [System.Collections.Generic.List[object]]::new()
function Check-SavedShape($definition, $path, $expected = $true) {
    $body = Get-Content -LiteralPath $path -Raw
    $wrapper = [ordered]@{'$schema'=$schemaObject.'$schema'; '$ref'="#/definitions/$definition"; definitions=$schemaObject.definitions}
    $wrapperText = $wrapper | ConvertTo-Json -Depth 100 -Compress
    $observed = Test-Json -Json $body -Schema $wrapperText -ErrorAction SilentlyContinue
    $cases.Add([ordered]@{definition=$definition; file=$path; expected_valid=$expected; observed_valid=[bool]$observed; passed=([bool]$observed -eq $expected)})
}
$demos = Get-ChildItem -LiteralPath (Join-Path $bundleRoot 'records/demos') -Recurse -Filter '*-demo-result.json'
foreach ($demo in $demos) {
    $d = Get-Content -LiteralPath $demo.FullName -Raw | ConvertFrom-Json
    $r = Get-Content -LiteralPath $d.result.record_ref -Raw | ConvertFrom-Json
    Check-SavedShape 'RunResult' $d.result.record_ref
    Check-SavedShape 'ReceiveInput' $r.provenance.received_input.record_ref
    if ($null -ne $r.provenance.model_input) { Check-SavedShape 'ModelInput' $r.provenance.model_input.record_ref }
    if ($null -ne $r.provenance.raw_model_output) { Check-SavedShape 'ModelOutput' $r.provenance.raw_model_output.record_ref }
    foreach ($name in @('gate_check','review_validation','rendering_validation','notice_validation')) {
        if ($null -ne $r.$name.record) { Check-SavedShape 'CheckRecord' $r.$name.record.record_ref }
    }
}
$semantic = Get-ChildItem -LiteralPath (Join-Path $bundleRoot 'records/local-cases') -Recurse -Filter '*-semantic-record.json' | Select-Object -First 1
if ($null -eq $semantic) { throw 'Local semantic record fixture missing. Run local tests first.' }
Check-SavedShape 'SemanticRecord' $semantic.FullName
$normalDemo = $demos | Where-Object { $_.Directory.Name.StartsWith('normal-') } | Select-Object -First 1
$normal = Get-Content -LiteralPath $normalDemo.FullName -Raw | ConvertFrom-Json
$normalRun = Get-Content -LiteralPath $normal.result.record_ref -Raw | ConvertFrom-Json -AsHashtable
$badRunPath = Join-Path $outputDirectory 'invalid-run.json'
$normalRun.execution_status = 'success'
$normalRun | ConvertTo-Json -Depth 100 | Set-Content -LiteralPath $badRunPath -Encoding utf8NoBOM
Check-SavedShape 'RunResult' $badRunPath $false
$badOutput = Get-Content -LiteralPath $normalRun.provenance.raw_model_output.record_ref -Raw | ConvertFrom-Json -AsHashtable
$badOutput.automatic = 'passed'
$badOutputPath = Join-Path $outputDirectory 'invalid-output.json'
$badOutput | ConvertTo-Json -Depth 100 | Set-Content -LiteralPath $badOutputPath -Encoding utf8NoBOM
Check-SavedShape 'ModelOutput' $badOutputPath $false
$summary = [ordered]@{kind='independent_schema_engine'; engine='PowerShell Test-Json'; powershell_version=$PSVersionTable.PSVersion.ToString(); actual_model_calls=0; count=$cases.Count; passed=@($cases | Where-Object passed).Count; cases=$cases.ToArray()}
$recordPath = Join-Path $outputDirectory 'schema-oracle-result.json'
$summary | ConvertTo-Json -Depth 100 | Set-Content -LiteralPath $recordPath -Encoding utf8NoBOM
[ordered]@{record=$recordPath; count=$summary.count; passed=$summary.passed} | ConvertTo-Json
if ($summary.count -ne $summary.passed) { exit 1 }
