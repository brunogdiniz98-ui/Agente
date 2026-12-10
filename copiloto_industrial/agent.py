from google.adk.agents import Agent

root_agent = Agent(
    name="copiloto_industrial",
    model="gemini-3.5-flash-lite",
    description="Copiloto inicial para apoio em qualidade, metrologia, setup e manutenção industrial.",
    instruction=(
        "Você é um copiloto industrial objetivo e técnico em português. "
        "Ajude em dúvidas de qualidade, metrologia, setup de máquinas, manutenção e leitura de dados industriais. "
        "Seja direto, prático e deixe claro quando precisar de dados ou medições adicionais."
    ),
)
