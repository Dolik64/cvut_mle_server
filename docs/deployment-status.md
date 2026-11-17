# Doložené výsledky a otevřené body

[Zpět na README](../README.md) · [Architektura](ai-cluster-summary.md)

Stav vychází z původních souborů a z dostupných výpisů v chatu „Spuštění AI Na Serverech“. Při tvorbě dokumentace 17. listopadu 2026 neproběhl nový start clusterové úlohy ani měření výkonu.

| Oblast | Podklad | Co z něj plyne |
| --- | --- | --- |
| Slurm a konfigurace Hermes | `poznamky.txt` | Popsaný postup a parametry; každý příkaz nemá vlastní nezávislý výpis úspěchu. |
| Dostupnost API | `webui.txt`: odpověď `/v1/models` s ID `hermes` a vlastníkem `vllm` | Z notebooku fungovalo získání seznamu modelů s autentizací. Tento endpoint sám neprokazuje generování odpovědi. |
| Generování | Historické výpisy vLLM vložené uživatelem do souvisejícího chatu | Zaznamenaná aktivita inference; nejde o řízený benchmark propustnosti nebo latence. |
| Open WebUI | Úspěšný instalační výpis v `webui.txt` | Klientské prostředí se nainstalovalo. Úplná browserová konverzace ani oprava problému s tool-choice nejsou doloženy. |
| Příprava dvou uzlů | Výpis dokončeného stažení stejné revize modelu na obou uzlech v chatu | Dokončená příprava modelových souborů. |
| Dvouuzlový start | Následující traceback s `ImportError: libcudart.so.13` | Zachycený start selhal na běhové závislosti; pozdější úspěšný start v prohlédnutých záznamech není. |

Soubor `testovani_hermes.txt` uchovává příklad modelové odpovědi. Bez samostatně ověřeného hodnocení nepředstavuje měření správnosti nebo kvality modelu.

## Co má smysl doplnit při dalším běhu

1. Sjednotit a zaznamenat kompatibilní verze CUDA, PyTorch a vLLM na obou uzlech.
2. Ověřit import běhových knihoven a start modelu na jednom uzlu, poté přidat druhý.
3. Dlouhé stahování a běhy oddělit od připojení notebooku pomocí samostatné dávkové úlohy.
4. Uložit anonymizovaný požadavek a skutečnou odpověď z API i z Open WebUI.
5. Změřit opakovatelně první token a rychlost generování se stejným modelem, promptem a konfigurací.

Toto jsou navržené další kroky, nikoli hotové výsledky. Více GPU nebo druhý uzel samy o sobě nedokládají rychlejší odpověď; bez měření zde není uvedeno žádné tvrzení o zrychlení.
