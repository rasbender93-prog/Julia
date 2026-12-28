"""Educational finance calculations; no brokerage connectivity or investment advice."""
from __future__ import annotations
import math

TOPICS = [
    {"id":"compound_interest","title":"Juros compostos","summary":"Capitalização de rendimentos e contribuições ao longo do tempo."},
    {"id":"inflation","title":"Inflação e poder de compra","summary":"Como a variação de preços altera o valor real do dinheiro."},
    {"id":"risk_return","title":"Risco e retorno","summary":"Relação entre incerteza, volatilidade, perdas possíveis e retorno esperado."},
    {"id":"diversification","title":"Diversificação","summary":"Por que concentrar recursos em um único ativo aumenta a exposição a riscos específicos."},
    {"id":"fees_taxes","title":"Custos, taxas e impostos","summary":"Como custos recorrentes reduzem resultados ao longo do tempo."},
    {"id":"financial_statements","title":"Demonstrações financeiras","summary":"Noções de balanço patrimonial, resultado e fluxo de caixa."},
    {"id":"scam_awareness","title":"Fraudes e promessas de retorno","summary":"Sinais de alerta: retorno garantido, urgência, opacidade e pressão para transferir dinheiro."},
]

def compound_scenario(
    initial_amount: float,
    monthly_contribution: float,
    annual_rate_pct: float,
    years: int,
    annual_fee_pct: float = 0.0,
    inflation_pct: float = 0.0,
) -> dict:
    """Calculate a hypothetical accumulation scenario using user-supplied assumptions."""
    values = (initial_amount, monthly_contribution, annual_rate_pct, annual_fee_pct, inflation_pct)
    if any(not math.isfinite(float(v)) for v in values):
        raise ValueError("Todos os valores devem ser números finitos.")
    if initial_amount < 0 or monthly_contribution < 0:
        raise ValueError("Capital inicial e contribuição mensal não podem ser negativos.")
    if not 1 <= years <= 80:
        raise ValueError("O período deve estar entre 1 e 80 anos.")
    if not -50 <= annual_rate_pct <= 100:
        raise ValueError("A taxa hipotética deve estar entre -50% e 100% ao ano.")
    if not 0 <= annual_fee_pct <= 10:
        raise ValueError("A taxa de custos deve estar entre 0% e 10% ao ano.")
    if not -10 <= inflation_pct <= 30:
        raise ValueError("A inflação hipotética deve estar entre -10% e 30% ao ano.")
    net_annual = (1 + annual_rate_pct / 100) * (1 - annual_fee_pct / 100) - 1
    if net_annual <= -1:
        monthly_rate = -1.0
    else:
        monthly_rate = (1 + net_annual) ** (1 / 12) - 1
    balance = float(initial_amount)
    months = years * 12
    for _ in range(months):
        balance *= (1 + monthly_rate)
        balance += monthly_contribution
    total_contributed = initial_amount + monthly_contribution * months
    inflation_factor = (1 + inflation_pct / 100) ** years
    real_value = balance / inflation_factor
    return {
        "scenario_type": "hypothetical_educational_calculation",
        "inputs": {
            "initial_amount": round(initial_amount, 2),
            "monthly_contribution": round(monthly_contribution, 2),
            "annual_rate_pct": annual_rate_pct,
            "years": years,
            "annual_fee_pct": annual_fee_pct,
            "inflation_pct": inflation_pct,
        },
        "results": {
            "nominal_future_value": round(balance, 2),
            "total_contributed": round(total_contributed, 2),
            "nominal_difference": round(balance - total_contributed, 2),
            "inflation_adjusted_value": round(real_value, 2),
            "net_annual_rate_after_fee_pct": round(net_annual * 100, 4),
        },
        "limitations": [
            "Cenário matemático, não previsão de mercado nem promessa de retorno.",
            "Taxas foram fornecidas pelo usuário e não representam recomendação.",
            "Não considera tributação, volatilidade, liquidez, mudanças de taxas ou eventos extraordinários.",
            "Não utiliza ativos reais, cotações, corretoras ou ordens de compra e venda.",
        ],
    }

def finance_status() -> dict:
    return {
        "mode": "financial_education_and_hypothetical_scenarios",
        "real_brokerage_connections": False,
        "live_orders": False,
        "personalized_buy_sell_recommendations": False,
        "market_data": "not_connected",
        "topics": TOPICS,
        "capabilities": [
            "educação financeira", "juros compostos", "inflação",
            "cenários hipotéticos", "risco e diversificação",
            "custos e impostos", "leitura de demonstrações financeiras",
            "educação sobre fraudes financeiras"
        ],
    }
