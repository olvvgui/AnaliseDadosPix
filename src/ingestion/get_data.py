import requests

def get_data():
    """Consulta a API de dados abertos do Pix configurada no .env."""

    url = (
      "https://olinda.bcb.gov.br/olinda/servico/Pix_DadosAbertos/versao/v1/odata/"
      "TransacoesPixPorMunicipio(DataBase=@DataBase)?"
      "@DataBase='202011'"
      "&%24top=500"
      "&%24format=json"
      "&%24select="
      "Municipio_Ibge,Municipio,Estado_Ibge,Estado,Sigla_Regiao,"
      "VL_PagadorPF,QT_PagadorPF,"
      "VL_RecebedorPF,QT_RecebedorPF,"
      "QT_PES_PagadorPF,QT_PES_RecebedorPF,"
      "VL_PagadorPJ,QT_PagadorPJ,"
      "VL_RecebedorPJ,QT_RecebedorPJ,"
      "QT_PES_PagadorPJ,QT_PES_RecebedorPJ")
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        print("Requisição à API executada com sucesso!")
        return response.json()
    except requests.RequestException as erro:
        print(f"Erro ao consumir a API: {erro}")
        return None
