# Snapshot reproduzível

`pix_202011.json.gz` é a resposta real do BCB, serializada sem espaços e comprimida com gzip. Não é uma simulação nem uma seleção dos municípios mais movimentados: contém os 5.569 registros retornados pela consulta filtrada por 202011, sem `$top`.

- Coleta: 30/09/2026; instante UTC e parâmetros em `metadados.json`.
- 5.568 códigos municipais, 27 UFs e um registro sem localização.
- Fonte: API `Pix_DadosAbertos`, recurso `TransacoesPixPorMunicipio`.
- Cobertura nacional não certificada; quantidade retornada não comprova completude.
- Dados públicos agregados. Não contém identificadores individuais de pagadores.
- JSON original preservado semanticamente; gzip usa `mtime=0` para compressão reproduzível.

O arquivo é versionado por ser pequeno, estável e necessário à reprodução offline. Coletas de trabalho e Parquets derivados são ignorados pelo Git. O snapshot não é substituído ao executar uma coleta nova.

Validação do hash, a partir desta pasta: `sha256sum -c SHA256SUMS`.
