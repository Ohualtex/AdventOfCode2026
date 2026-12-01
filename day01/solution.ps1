param(
    [string]$InputPath = (Join-Path $PSScriptRoot "in.txt")
)

$lines = Get-Content -Path $InputPath | Where-Object { $_.Trim() -ne "" }
$sortedByCount = $lines | Group-Object -NoElement | Sort-Object -Property Count

function Get-ExtremeProduct {
    param(
        [object[]]$SortedGroups,
        [switch]$MostCommon
    )

    $selected = if ($MostCommon) {
        $SortedGroups | Select-Object -Last 3
    } else {
        $SortedGroups | Select-Object -First 3
    }

    [long]$product = 1
    foreach ($entry in $selected) {
        $product *= [long]$entry.Name
    }
    return $product
}

Write-Output "Part 1: $(Get-ExtremeProduct -SortedGroups $sortedByCount -MostCommon)"
Write-Output "Part 2: $(Get-ExtremeProduct -SortedGroups $sortedByCount)"
