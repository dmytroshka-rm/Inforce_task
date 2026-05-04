from dataclasses import dataclass


@dataclass
class TokenPricing:
    prompt_per_1m: float
    completion_per_1m: float


MODEL_PRICING: dict[str, TokenPricing] = {
    # GPT-5.5 family
    "gpt-5.5": TokenPricing(prompt_per_1m=5.00, completion_per_1m=30.00),
    "gpt-5.5-pro": TokenPricing(prompt_per_1m=30.00, completion_per_1m=180.00),
    # GPT-5.4 family
    "gpt-5.4": TokenPricing(prompt_per_1m=2.50, completion_per_1m=15.00),
    "gpt-5.4-mini": TokenPricing(prompt_per_1m=0.75, completion_per_1m=4.50),
    "gpt-5.4-nano": TokenPricing(prompt_per_1m=0.20, completion_per_1m=1.25),
    "gpt-5.4-pro": TokenPricing(prompt_per_1m=30.00, completion_per_1m=180.00),
    # GPT-5.2 family
    "gpt-5.2": TokenPricing(prompt_per_1m=1.75, completion_per_1m=14.00),
    "gpt-5.2-pro": TokenPricing(prompt_per_1m=21.00, completion_per_1m=168.00),
    # GPT-5.1
    "gpt-5.1": TokenPricing(prompt_per_1m=1.25, completion_per_1m=10.00),
    # GPT-5 family
    "gpt-5": TokenPricing(prompt_per_1m=1.25, completion_per_1m=10.00),
    "gpt-5-mini": TokenPricing(prompt_per_1m=0.25, completion_per_1m=2.00),
    "gpt-5-nano": TokenPricing(prompt_per_1m=0.05, completion_per_1m=0.40),
    "gpt-5-pro": TokenPricing(prompt_per_1m=15.00, completion_per_1m=120.00),
    # o-series (reasoning)
    "o3-pro": TokenPricing(prompt_per_1m=20.00, completion_per_1m=80.00),
    "o3": TokenPricing(prompt_per_1m=2.00, completion_per_1m=8.00),
    "o3-mini": TokenPricing(prompt_per_1m=1.10, completion_per_1m=4.40),
    "o4-mini": TokenPricing(prompt_per_1m=1.10, completion_per_1m=4.40),
    "o1": TokenPricing(prompt_per_1m=15.00, completion_per_1m=60.00),
    "o1-pro": TokenPricing(prompt_per_1m=150.00, completion_per_1m=600.00),
    "o1-mini": TokenPricing(prompt_per_1m=1.10, completion_per_1m=4.40),
    # GPT-4.1 family
    "gpt-4.1": TokenPricing(prompt_per_1m=2.00, completion_per_1m=8.00),
    "gpt-4.1-mini": TokenPricing(prompt_per_1m=0.40, completion_per_1m=1.60),
    "gpt-4.1-nano": TokenPricing(prompt_per_1m=0.10, completion_per_1m=0.40),
    # GPT-4o family
    "gpt-4o": TokenPricing(prompt_per_1m=2.50, completion_per_1m=10.00),
    "gpt-4o-mini": TokenPricing(prompt_per_1m=0.15, completion_per_1m=0.60),
    # GPT-4 family
    "gpt-4-turbo": TokenPricing(prompt_per_1m=10.00, completion_per_1m=30.00),
    "gpt-4": TokenPricing(prompt_per_1m=30.00, completion_per_1m=60.00),
    # GPT-3.5
    "gpt-3.5-turbo": TokenPricing(prompt_per_1m=0.50, completion_per_1m=1.50),
}

DEFAULT_PRICING = TokenPricing(prompt_per_1m=2.50, completion_per_1m=10.00)


def calculate_cost(
    model: str,
    prompt_tokens: int,
    completion_tokens: int,
) -> float:
    pricing = MODEL_PRICING.get(model, DEFAULT_PRICING)
    prompt_cost = (prompt_tokens / 1_000_000) * pricing.prompt_per_1m
    completion_cost = (completion_tokens / 1_000_000) * pricing.completion_per_1m
    return round(prompt_cost + completion_cost, 8)
