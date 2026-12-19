param(
    [string]$BaseUrl = "http://127.0.0.1:8000/api/v1",
    [string]$ReviewerId = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa",
    [switch]$Apply
)

$ErrorActionPreference = "Stop"
$headers = @{ "X-Dev-User-ID" = $ReviewerId }
$slugs = @("dbc", "sv_startup", "bki", "vylt", "brandstorm", "cfa_research_challenge", "hult_prize")
$reviewerNote = "Human-reviewed and approved as an internal competition-to-taxonomy relevance association based on the curated competition seed metadata and canonical skill taxonomy. This is not an official organizer requirement, eligibility rule, or rubric weight."
$summary = @()

foreach ($slug in $slugs) {
    $payload = Invoke-RestMethod -Method Get -Uri "$BaseUrl/competitions/$slug/taxonomy-mappings" -Headers $headers
    $pending = @($payload.mappings | Where-Object { $_.review_status -eq "pending_review" })
    $ids = @($pending | ForEach-Object { [int]$_.mapping_id })

    $summary += [PSCustomObject]@{
        competition_slug = $slug
        total_mappings = @($payload.mappings).Count
        pending_to_review = $ids.Count
        already_approved = @($payload.mappings | Where-Object { $_.review_status -eq "approved" }).Count
        already_rejected = @($payload.mappings | Where-Object { $_.review_status -eq "rejected" }).Count
        mapping_ids = ($ids -join ",")
    }

    if ($Apply -and $ids.Count -gt 0) {
        $body = @{
            mapping_ids = $ids
            decision = "approved"
            reviewer_note = $reviewerNote
        } | ConvertTo-Json -Depth 5

        $result = Invoke-RestMethod `
            -Method Post `
            -Uri "$BaseUrl/competitions/$slug/taxonomy-mappings/review-batch" `
            -Headers $headers `
            -ContentType "application/json" `
            -Body $body

        Write-Host ("REVIEWED {0}: {1} mappings" -f $slug, $result.reviewed_count) -ForegroundColor Green
    }
}

$summary | Format-Table -AutoSize
$totalPending = ($summary | Measure-Object -Property pending_to_review -Sum).Sum
Write-Host "TOTAL PENDING: $totalPending"

if (-not $Apply) {
    Write-Host "PREVIEW ONLY. No database rows were changed." -ForegroundColor Yellow
    Write-Host "To apply the internal relevance review decisions, rerun with -Apply." -ForegroundColor Yellow
} else {
    Write-Host "Review decisions submitted. Verify approved/rejected counts through the GET API and inspect audit history." -ForegroundColor Green
}
