param([string]$Manifest, [string]$Voice)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Speech
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
    $synth.SelectVoice($Voice)
    $format = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(24000, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
    foreach ($page in (Get-Content -Raw -Encoding UTF8 -LiteralPath $Manifest | ConvertFrom-Json)) {
        $synth.SetOutputToWaveFile($page.path, $format)
        $synth.Speak($page.text)
        $synth.SetOutputToNull()
    }
} finally {
    $synth.Dispose()
}
