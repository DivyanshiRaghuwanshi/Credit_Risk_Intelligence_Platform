Param(
  [string]$Host = '127.0.0.1',
  [int]$Port = 8000
)
Set-Location "$PSScriptRoot\..\services\api"
python -m uvicorn app:app --host $Host --port $Port --reload
