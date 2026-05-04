from app.services.cost_service import calculate_cost, MODEL_PRICING, DEFAULT_PRICING


class TestCalculateCost:
    def test_known_model_gpt4o_mini(self) -> None:
        cost = calculate_cost("gpt-4o-mini", prompt_tokens=1000, completion_tokens=500)
        # input: 1000/1M * 0.15 = 0.00015
        # output: 500/1M * 0.60 = 0.0003
        expected = 0.00015 + 0.0003
        assert cost == round(expected, 8)

    def test_known_model_gpt5(self) -> None:
        cost = calculate_cost("gpt-5", prompt_tokens=10_000, completion_tokens=5_000)
        # input: 10000/1M * 1.25 = 0.0125
        # output: 5000/1M * 10.00 = 0.05
        expected = 0.0125 + 0.05
        assert cost == round(expected, 8)

    def test_known_model_o3(self) -> None:
        cost = calculate_cost("o3", prompt_tokens=2000, completion_tokens=1000)
        # input: 2000/1M * 2.00 = 0.004
        # output: 1000/1M * 8.00 = 0.008
        expected = 0.004 + 0.008
        assert cost == round(expected, 8)

    def test_unknown_model_uses_default(self) -> None:
        cost = calculate_cost("unknown-model", prompt_tokens=1_000_000, completion_tokens=1_000_000)
        expected = DEFAULT_PRICING.prompt_per_1m + DEFAULT_PRICING.completion_per_1m
        assert cost == round(expected, 8)

    def test_zero_tokens(self) -> None:
        cost = calculate_cost("gpt-4o", prompt_tokens=0, completion_tokens=0)
        assert cost == 0.0

    def test_only_prompt_tokens(self) -> None:
        cost = calculate_cost("gpt-4o", prompt_tokens=1_000_000, completion_tokens=0)
        assert cost == 2.5

    def test_only_completion_tokens(self) -> None:
        cost = calculate_cost("gpt-4o", prompt_tokens=0, completion_tokens=1_000_000)
        assert cost == 10.0

    def test_all_models_have_positive_pricing(self) -> None:
        for model, pricing in MODEL_PRICING.items():
            assert pricing.prompt_per_1m > 0, f"{model} has non-positive prompt pricing"
            assert pricing.completion_per_1m > 0, f"{model} has non-positive completion pricing"

    def test_expensive_model_o1_pro(self) -> None:
        cost = calculate_cost("o1-pro", prompt_tokens=1_000_000, completion_tokens=1_000_000)
        assert cost == round(150.0 + 600.0, 8)
