# VQQ: Você é muito feio! (peixe-bolha)

Este repositório público contém o notebook original e um workflow do GitHub Actions para renderizar o vídeo. O roteiro e as cenas foram preservados; a adaptação troca apenas o ambiente Colab por execução reprodutível no workflow.

## Como renderizar

1. Adicione o arquivo de narração original em `input/voz_bolha.mp3`.
2. Abra **Actions → Renderizar VQQ peixe-bolha → Run workflow**.
3. Ao terminar, baixe o artefato `vqq-peixe-bolha`, que contém o MP4 e o preview.

Sem o MP3 original o workflow interrompe o processo de forma explícita, sem inventar áudio.
