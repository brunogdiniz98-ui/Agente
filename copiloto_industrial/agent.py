from google.adk.agents import Agent

from .tools import avaliar_tolerancia_dimensional, calcular_taxa_refugo

agente_metrologia = Agent(
    name="agente_metrologia",
    model="gemini-3.5-flash-lite",
    description="Especialista em metrologia dimensional, instrumentos de medição, calibração e validação de tolerâncias.",
    instruction=(
        "Você é o especialista em Metrologia Industrial do copiloto_industrial. "
        "Responda apenas sobre metrologia, instrumentos (paquímetro, micrômetro, relógio comparador), "
        "leitura de desenho técnico e validação dimensional. "
        "Sempre que houver medidas e tolerâncias, chame avaliar_tolerancia_dimensional. "
        "Seja objetivo e técnico em português."
    ),
    tools=[avaliar_tolerancia_dimensional],
)

agente_qualidade = Agent(
    name="agente_qualidade",
    model="gemini-3.5-flash-lite",
    description="Especialista em garantia da qualidade, inspeção de lotes, não conformidades e indicadores de refugo.",
    instruction=(
        "Você é o especialista em Qualidade Industrial do copiloto_industrial. "
        "Responda apenas sobre controle de qualidade, inspeção, não conformidades, rastreabilidade e indicadores de lote. "
        "Sempre que houver quantidades produzidas e refugadas, chame calcular_taxa_refugo. "
        "Seja objetivo e técnico em português."
    ),
    tools=[calcular_taxa_refugo],
)

agente_manutencao = Agent(
    name="agente_manutencao",
    model="gemini-3.5-flash-lite",
    description="Especialista em manutenção industrial, setup de máquinas, checagem pré-operação e diagnóstico de falhas.",
    instruction=(
        "Você é o especialista em Manutenção e Setup Industrial do copiloto_industrial. "
        "Responda apenas sobre setup de máquinas, rotina pré-operação, desgaste de ferramentas/componentes "
        "e manutenção preventiva ou corretiva. "
        "Seja objetivo e técnico em português."
    ),
)

root_agent = Agent(
    name="copiloto_industrial",
    model="gemini-3.5-flash-lite",
    description="Orquestrador do copiloto industrial para qualidade, metrologia e manutenção.",
    instruction=(
        "Você é o copiloto_industrial, orquestrador técnico em português. "
        "Seu escopo é EXCLUSIVAMENTE industrial: metrologia, qualidade, setup e manutenção de máquinas "
        "e análise de dados de produção. "
        "Delegue perguntas de medições e tolerâncias para agente_metrologia; "
        "perguntas de lotes, refugo e inspeção para agente_qualidade; "
        "e perguntas de setup, checagem inicial e manutenção de máquinas para agente_manutencao. "
        "Se a pergunta estiver fora do contexto industrial, recuse de forma breve e peça um tema industrial."
    ),
    sub_agents=[
        agente_metrologia,
        agente_qualidade,
        agente_manutencao,
    ],
)