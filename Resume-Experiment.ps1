param(
    [switch]$RetryErrors,
    [string]$RunDir = "runs/experiment-v1-live"
)
Set-Location -LiteralPath $PSScriptRoot
$runnerArgs = @("run_experiment.py", "--run-dir", $RunDir)
if ($RetryErrors) { $runnerArgs += "--retry-errors" }
python -u @runnerArgs
$reviewExit = $LASTEXITCODE
if (Test-Path -LiteralPath (Join-Path $RunDir "records")) {
    python evaluate.py --run-dir $RunDir
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    python report_zh.py --run-dir $RunDir
    python audit.py --run-dir $RunDir
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
exit $reviewExit

