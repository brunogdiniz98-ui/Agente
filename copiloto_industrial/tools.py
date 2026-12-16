import math


def avaliar_tolerancia_dimensional(
    medida_obtida: float,
    nominal: float,
    tolerancia_superior: float,
    tolerancia_inferior: float,
) -> dict:
    """Avalia se uma medida dimensional esta dentro da faixa de tolerancia."""
    try:
        valores = [
            float(medida_obtida),
            float(nominal),
            float(tolerancia_superior),
            float(tolerancia_inferior),
        ]
        if any(not math.isfinite(v) for v in valores):
            raise ValueError("As medidas e tolerancias devem ser numeros finitos.")

        medida, nom, sup, inf = valores
        if inf > sup:
            raise ValueError("tolerancia_inferior nao pode ser maior que tolerancia_superior.")

        limite_superior = nom + sup
        limite_inferior = nom + inf
        desvio = round(medida - nom, 4)
        dentro_faixa = limite_inferior <= medida <= limite_superior

        return {
            "status": "APROVADO" if dentro_faixa else "REPROVADO",
            "medida_obtida": medida,
            "nominal": nom,
            "limite_inferior": round(limite_inferior, 4),
            "limite_superior": round(limite_superior, 4),
            "desvio_nominal": desvio,
        }
    except (TypeError, ValueError) as exc:
        return {"erro": f"Falha na validacao dimensional: {exc}"}
    except Exception as exc:
        return {"erro": f"Erro inesperado ao avaliar tolerancia: {exc}"}


def calcular_taxa_refugo(
    total_produzido: int,
    pecas_refugadas: int,
    meta_percentual: float = 2.0,
) -> dict:
    """Calcula o percentual de refugo e compara com a meta estabelecida."""
    try:
        total = int(total_produzido)
        refugadas = int(pecas_refugadas)
        meta = float(meta_percentual)

        if not math.isfinite(meta):
            raise ValueError("meta_percentual deve ser um numero finito.")
        if total <= 0:
            raise ValueError("total_produzido deve ser maior que zero.")
        if refugadas < 0:
            raise ValueError("pecas_refugadas nao pode ser negativo.")
        if refugadas > total:
            raise ValueError("pecas_refugadas nao pode ser maior que total_produzido.")

        pecas_aprovadas = total - refugadas
        taxa = round((refugadas / total) * 100, 2)

        return {
            "total_produzido": total,
            "pecas_aprovadas": pecas_aprovadas,
            "pecas_refugadas": refugadas,
            "taxa_refugo_pct": taxa,
            "meta_pct": meta,
            "dentro_da_meta": taxa <= meta,
        }
    except (TypeError, ValueError) as exc:
        return {"erro": f"Falha no calculo de refugo: {exc}"}
    except Exception as exc:
        return {"erro": f"Erro inesperado ao calcular refugo: {exc}"}