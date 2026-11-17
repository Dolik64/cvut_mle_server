# AI cluster — nasazení LLM na FEL ČVUT

Poznámky a doplňující dokumentace k mému nasazení jazykového modelu na existujícím univerzitním GPU clusteru. Projekt propojuje **Slurm, Linux, Python, CUDA, vLLM, Hugging Face Hub, SSH a Open WebUI**.

**[Veřejná prezentace projektu](https://github.com/Dolik64/ai-cluster-showcase)** · [Shrnutí nasazení](docs/ai-cluster-summary.md) · [Doložené výsledky a otevřené body](docs/deployment-status.md) · [Můj profil](https://github.com/Dolik64)

## Moje práce

- Příprava prostředí a modelového úložiště na přiděleném výpočetním uzlu.
- Rezervace prostředků přes Slurm a konfigurace inference na více GPU.
- Nasazení Hermes-4-70B přes vLLM s API kompatibilním s OpenAI.
- Přístup z notebooku přes SSH tunel a kontrola odpovědi API.
- Instalace a příprava lokálního Open WebUI.
- Pozdější experiment se dvěma uzly a diagnostika problémů běhového prostředí.

Hardware, síť a správu clusteru zajišťuje univerzita. Jde o moje nastavení a experimenty na uživatelské úrovni, nikoli o stavbu fyzického clusteru nebo trénování vlastního modelu.

## Co je doloženo

Uložený výpis potvrzuje odpověď Hermes API na autentizovaný požadavek `/v1/models`. Historické logy z navazujícího chatu zaznamenávají generování. Instalace Open WebUI je doložena, úplný průchod chatem v prohlížeči však ne.

V pozdějším dvouuzlovém experimentu se dokončilo stažení stejné revize modelu na oba uzly. Zachycený start následně skončil chybějící knihovnou `libcudart.so.13`. Z těchto podkladů nelze potvrdit úspěšnou distribuovanou inferenci. Podrobnosti rozlišuje [přehled stavu](docs/deployment-status.md).

## Původní materiály

| Soubor | Obsah |
| --- | --- |
| [poznamky.txt](poznamky.txt) | Provozní poznámky, postupy rezervace a spuštění modelu. |
| [webui.txt](webui.txt) | Výpis odpovědi API a příprava klientského prostředí. |
| [testovani_hermes.txt](testovani_hermes.txt) | Uložený příklad odpovědi modelu; nejde o nezávislý benchmark. |
| [Screenshot_2026-10-27_14-26-05.png](Screenshot_2026-10-27_14-26-05.png) | Původní přiložený screenshot. |
| [practical_03.pdf](practical_03.pdf) | Původní studijní podklad. |

Toto README a soubory v `docs/` byly přidány **17. listopadu 2026** jako doplnění. Vycházejí z původních materiálů a relevantních výpisů z chatu „Spuštění AI Na Serverech“. Původní nahrané soubory ani jejich obsah se při doplnění nemění. Nové texty obsahují shrnutí, nikoli surový export chatu nebo interní přístupové údaje.
