# Shrnutí nasazení a architektury

[Zpět na README](../README.md) · [Výsledky a otevřené body](deployment-status.md)

## Cíl

Zprovoznit velký jazykový model na přidělených GPU univerzitního clusteru a používat jej z vlastního notebooku. Vzdálený výpočet poskytuje vLLM, notebook slouží jako klient a místo pro přípravu uživatelského rozhraní.

## Základní konfigurace Hermes

| Součást | Zdokumentované nastavení |
| --- | --- |
| Model | NousResearch/Hermes-4-70B. |
| Přidělení prostředků | Jeden uzel, 96 CPU, 16 GPU zařízení typu NVIDIA A16, exkluzivní rezervace na čtyři hodiny. |
| Server | vLLM; poznámky uvádějí modul 0.10.0 a CUDA 12.6. |
| Paralelizace | BF16, tensor parallelism 8 a pipeline parallelism 2 v rámci jednoho uzlu. |
| Úložiště | Model a cache v lokálním dočasném prostoru přiděleného uzlu. |
| Přístup | SSH tunel přes přihlašovací uzel, požadavky s autentizací. |
| Klient | Lokální API klient a příprava Open WebUI. |

Jde o přehled zaznamenaného postupu, nikoli o nově otestovaný instalační předpis. Uvedených 16 zařízení není tvrzení o 16 fyzických kartách. TP8 × PP2 zde označuje rozdělení práce uvnitř jednoho uzlu, nikoli důkaz fungujícího spojení dvou serverů.

Poznámky a výpisy vznikly v různých relacích: spouštěcí recept uvádí kontext 8 192 tokenů, zatímco uložená odpověď API hlásí 16 384. Nejde o jednu beze změny reprodukovanou konfiguraci.

## Tok požadavku

```mermaid
flowchart LR
    Laptop[Notebook a API klient] --> SSH[SSH tunel pres prihlasovaci uzel]
    SSH --> API[vLLM API na vypocetnim uzlu]
    API --> Model[Hermes na vice GPU]
    Slurm[Prideleni prostredku pres Slurm] --> API
```

Přihlašovací uzel slouží pro přístup a řízení úloh. Vlastní inference patří na přidělený výpočetní uzel. Open WebUI bylo připraveno jako klient; úplný průchod konverzací v prohlížeči není v prohlédnutých podkladech potvrzen.

## Práce s prostředím

Postup zahrnoval rezervaci prostředků, přípravu Python prostředí, stažení modelu, nastavení cache, spuštění API, vytvoření tunelu a kontrolu odpovědi ze vzdáleného modelu. Provozní poznámky dále řeší frontu úloh, připojení k existující alokaci, logy a ukončení úlohy.

Lokální dočasné úložiště nemusí přetrvat mezi rezervacemi. Interaktivní alokace závisí na relaci a při přerušení spojení může skončit. Převod dlouhých běhů na samostatnou dávkovou úlohu byl navržen jako další krok; dokončené zavedení takového postupu zde není doloženo.

## Pozdější práce se dvěma uzly

Chat „Spuštění AI Na Serverech“ obsahuje výpisy dokončeného stažení stejné revize modelu z rodiny Qwen na oba uzly. Následný pokus spustit vLLM selhal při importu kvůli chybějící `libcudart.so.13`. Doložena je příprava dvou uzlů a řešení kompatibility, nikoli úspěšně dokončené distribuované nasazení.

## Technické reference

- [Slurm — přehled systému](https://slurm.schedmd.com/overview.html)
- [Hermes-4-70B — model card](https://huggingface.co/NousResearch/Hermes-4-70B)
- [vLLM 0.10.0 — distributed serving](https://docs.vllm.ai/en/v0.10.0/serving/distributed_serving.html)
- [Open WebUI — připojení vLLM](https://docs.openwebui.com/getting-started/quick-start/connect-a-provider/starting-with-vllm/)

Reference vysvětlují použité technologie; samy nepotvrzují výsledek tohoto konkrétního nasazení. Shrnutí bylo připraveno s pomocí AI z existujících poznámek a navazujícího chatu, bez zveřejnění surových chatů.
