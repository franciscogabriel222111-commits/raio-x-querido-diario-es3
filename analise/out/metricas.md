# Métricas de projeto (Etapa 4)

- Arquivos analisados: 518
- Classes: 492
- Métodos/funções: 337

## LCOM (Chidamber & Kemerer)

- media: 0.506
- mediana: 0.0
- max: 22
- classes_lcom_maior_0: 67
- percentual_lcom_maior_0: 13.6%
- classes_lcom_maior_1: 31

### 10 classes com maior LCOM

| Classe | Arquivo | Métodos | Atributos | LCOM | LCOM1 (P) | LCOM3 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| QueridoDiarioAPIClient | gazette/utils/api_client.py | 9 | 6 | 22 | 29 | -0.812 |
| SeAracajuSpider | gazette/spiders/se/se_aracaju.py | 7 | 8 | 15 | 18 | -0.917 |
| GazetteSpiderMiddleware | gazette/middlewares.py | 6 | 0 | 15 | 15 | 0.0 |
| QueridoDiarioFilesPipeline | gazette/pipelines.py | 7 | 7 | 13 | 17 | -0.905 |
| PeRecifeSpider_2020 | gazette/spiders/pe/pe_recife_2020.py | 6 | 8 | 11 | 13 | -0.95 |
| GazetteDownloaderMiddleware | gazette/middlewares.py | 5 | 0 | 10 | 10 | 0.0 |
| ScFlorianopolisSpider | gazette/spiders/sc/sc_florianopolis_2009.py | 5 | 5 | 10 | 10 | -1.0 |
| BaseAdiariosV2Spider | gazette/spiders/base/adiarios_v2.py | 6 | 8 | 9 | 12 | -0.95 |
| BaseAdiariosV1Spider | gazette/spiders/base/adiarios_v1.py | 5 | 7 | 8 | 9 | -0.964 |
| BaseDoemSpider | gazette/spiders/base/doem.py | 5 | 6 | 8 | 9 | -0.917 |

## CBO (Chidamber & Kemerer)

- media: 1.472
- mediana: 1.0
- max: 10
- classes_cbo_maior_5: 2
- classes_cbo_maior_10: 0

### 10 classes com maior CBO

| Classe | Arquivo | CBO | Classes acopladas |
| --- | --- | ---: | --- |
| Gazette | gazette/database/models.py | 10 | Boolean Column Date DateTime DeclarativeBase ForeignKey Integer String Text UniqueConstraint |
| SpiderCloseMonitorSuite | gazette/monitors.py | 7 | ComparisonBetweenSpiderExecutionsMonitor CustomSendDiscordMessage ErrorCountMonitor FinishReasonMonitor ItemValidationMonitor MonitorSuite RequestsItemsRatioMonitor |
| BaseDioenetSpider | gazette/spiders/base/dioenet.py | 5 | BaseGazetteSpider FormRequest Gazette NotConfigured Request |
| BaseDiofSpider | gazette/spiders/base/diof.py | 5 | BaseGazetteSpider Gazette JsonRequest NotConfigured Request |
| BaseMunicipioOnlineSpider | gazette/spiders/base/municipioonline.py | 5 | BaseGazetteSpider FormRequest Gazette NotConfigured Request |
| BaseSigpubSpider | gazette/spiders/base/sigpub.py | 5 | BaseGazetteSpider FormRequest Gazette NotConfigured Request |
| QueridoDiarioSpider | gazette/database/models.py | 5 | Boolean Column Date DeclarativeBase String |
| SeAracajuSpider | gazette/spiders/se/se_aracaju.py | 5 | BaseGazetteSpider FormRequest Gazette Request Selector |
| BaseAdiariosV1Spider | gazette/spiders/base/adiarios_v1.py | 4 | BaseGazetteSpider Gazette NotConfigured Request |
| BaseAdiariosV2Spider | gazette/spiders/base/adiarios_v2.py | 4 | BaseGazetteSpider Gazette NotConfigured Request |

## Complexidade ciclomática (McCabe)

- media: 2.484
- mediana: 2
- max: 10
- metodos_cc_maior_10: 0
- metodos_cc_maior_5: 15
- distribuicao: {'1': 107, '2-5': 215, '6-10': 15}

### Comparação com o radon

- metodos_comparados: 337
- media: 2.608
- max: 10
- metodos_cc_maior_10: 0
- iguais_ao_livro: 302
- radon_maior: 35
- radon_menor: 0

### 15 métodos com maior CC (definição clássica)

| Método | Classe | Arquivo | Linha | CC (livro) | CC com booleanos | CC (radon) |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| parse | SpBarueriSpider | gazette/spiders/sp/sp_barueri.py | 20 | 10 | 10 | 10 |
| parse | RjCampoDosGoytacazesSpider | gazette/spiders/rj/rj_campos_dos_goytacazes.py | 18 | 9 | 9 | 9 |
| __init__ | BaseGazetteSpider | gazette/spiders/base/__init__.py | 17 | 8 | 8 | 8 |
| parse_page_result | SeAracajuSpider | gazette/spiders/se/se_aracaju.py | 109 | 7 | 8 | 8 |
| parse | SpJundiaiSpider | gazette/spiders/sp/sp_jundiai.py | 23 | 7 | 7 | 7 |
| run | Command | gazette/commands/qd-list-enabled.py | 32 | 6 | 6 | 6 |
| process_item | ApiPipeline | gazette/pipelines.py | 88 | 6 | 6 | 6 |
| process_item | SQLDatabasePipeline | gazette/pipelines.py | 145 | 6 | 6 | 6 |
| parse | BaBarreirasSpider | gazette/spiders/ba/ba_barreiras.py | 30 | 6 | 6 | 6 |
| parse | BaFeiraDeSantanaSpider | gazette/spiders/ba/ba_feira_de_santana.py | 20 | 6 | 6 | 6 |
| parse | PbJoaoPessoaSpider | gazette/spiders/pb/pb_joao_pessoa.py | 18 | 6 | 6 | 6 |
| parse_editions_list | PrCuritibaSpider | gazette/spiders/pr/pr_curitiba.py | 71 | 6 | 6 | 6 |
| parse | RjBarraMansaSpider | gazette/spiders/rj/rj_barra_mansa.py | 26 | 6 | 7 | 7 |
| get_enabled_spiders |  | gazette/utils/database.py | 30 | 6 | 8 | 8 |
| get_month_value |  | gazette/utils/extraction.py | 117 | 6 | 9 | 9 |
